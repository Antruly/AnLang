#!/usr/bin/env bash
# Sync lib/vendor/anhttp1/*.anl from the standalone Antruly/anhttp1 repo.
# Usage: scripts/vendor_anhttp1.sh [path-to-anhttp1-checkout]
# Files are taken from the checkout's HEAD commit so the vendored header
# always matches the bytes on disk; the script is idempotent.
set -euo pipefail
repo="${1:-$HOME/projects/anhttp1}"
root="$(cd "$(dirname "$0")/.." && pwd)"
dest="$root/lib/vendor/anhttp1"
if ! git -C "$repo" rev-parse --verify HEAD >/dev/null 2>&1; then
  echo "vendor_anhttp1: $repo is not a git checkout (pass the anhttp1 checkout path as the first argument)" >&2
  exit 1
fi
commit="$(git -C "$repo" rev-parse HEAD)"
mkdir -p "$dest"
files=()
while IFS= read -r f; do
  files+=("$f")
done < <(git -C "$repo" ls-tree -r --name-only HEAD -- src | grep '\.anl$' | sed 's#^src/##')
if [ "${#files[@]}" -eq 0 ]; then
  echo "vendor_anhttp1: no src/*.anl files at HEAD in $repo" >&2
  exit 1
fi
for name in "${files[@]}"; do
  tmp="$(mktemp)"
  trap 'rm -f "$tmp"' EXIT
  {
    printf '; vendored from Antruly/anhttp1 @ %s: src/%s\n' "$commit" "$name"
    git -C "$repo" cat-file blob "HEAD:src/$name"
  } > "$tmp"
  chmod 0644 "$tmp"
  mv "$tmp" "$dest/$name"
  chmod 0644 "$dest/$name"
  trap - EXIT
done
# anhttp1/src/sha256.anl imports "bit.anl" relative to its source directory
# (resolved via ANLANG_INCLUDE_PATH in the standalone repo). Forward it to
# std.bit so std.http1 resolves without extra include paths.
cat > "$dest/bit.anl" <<'SHIM'
(anl 1
  (module anhttp1.bit)

  ; Compatibility shim for anhttp1/src/sha256.anl, which imports "bit.anl"
  ; relative to its source directory (resolved via ANLANG_INCLUDE_PATH in the
  ; standalone anhttp1 repository). Inside lib/vendor/anhttp1 this forwards to
  ; std.bit so std.http1 resolves without extra include paths.

  (import "../../std/bit.anl" (only (rotr_u32 std_rotr_u32)))

  (fn rotr_u32
    (params (x u32) (n u32)) (ret u32) (effects)
    (return (call std_rotr_u32 x n)))
)
SHIM
chmod 0644 "$dest/bit.anl"
echo "vendor_anhttp1: synced ${#files[@]} files @ $(git -C "$repo" rev-parse --short=12 HEAD) -> $dest"
