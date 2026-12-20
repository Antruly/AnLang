#!/usr/bin/env bash
# Sync lib/vendor/anhttp3/*.anl from the standalone Antruly/anhttp3 repo.
# Usage: scripts/vendor_anhttp3.sh [path-to-anhttp3-checkout]
# Files are taken from the checkout's HEAD commit so the vendored header
# always matches the bytes on disk; the script is idempotent.
set -euo pipefail
repo="${1:-$HOME/projects/anhttp3}"
root="$(cd "$(dirname "$0")/.." && pwd)"
dest="$root/lib/vendor/anhttp3"
if ! git -C "$repo" rev-parse --verify HEAD >/dev/null 2>&1; then
  echo "vendor_anhttp3: $repo is not a git checkout (pass the anhttp3 checkout path as the first argument)" >&2
  exit 1
fi
commit="$(git -C "$repo" rev-parse HEAD)"
mkdir -p "$dest"
files=()
while IFS= read -r f; do
  files+=("$f")
done < <(git -C "$repo" ls-tree -r --name-only HEAD -- src | grep '\.anl$' | sed 's#^src/##')
if [ "${#files[@]}" -eq 0 ]; then
  echo "vendor_anhttp3: no src/*.anl files at HEAD in $repo" >&2
  exit 1
fi
for name in "${files[@]}"; do
  tmp="$(mktemp)"
  trap 'rm -f "$tmp"' EXIT
  {
    printf '; vendored from Antruly/anhttp3 @ %s: src/%s\n' "$commit" "$name"
    git -C "$repo" cat-file blob "HEAD:src/$name"
  } > "$tmp"
  chmod 0644 "$tmp"
  mv "$tmp" "$dest/$name"
  chmod 0644 "$dest/$name"
  trap - EXIT
done
echo "vendor_anhttp3: synced ${#files[@]} files @ $(git -C "$repo" rev-parse --short=12 HEAD) -> $dest"
