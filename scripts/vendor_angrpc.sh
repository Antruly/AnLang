#!/usr/bin/env bash
# Sync lib/vendor/angrpc/*.anl from the standalone Antruly/angrpc repo.
# Usage: scripts/vendor_angrpc.sh [path-to-angrpc-checkout]
# Files are taken from the checkout's HEAD commit so the vendored header
# always matches the bytes on disk; the script is idempotent.
set -euo pipefail
repo="${1:-$HOME/projects/angrpc}"
root="$(cd "$(dirname "$0")/.." && pwd)"
dest="$root/lib/vendor/angrpc"
if ! git -C "$repo" rev-parse --verify HEAD >/dev/null 2>&1; then
  echo "vendor_angrpc: $repo is not a git checkout (pass the angrpc checkout path as the first argument)" >&2
  exit 1
fi
commit="$(git -C "$repo" rev-parse HEAD)"
mkdir -p "$dest"
files=()
while IFS= read -r f; do
  files+=("$f")
done < <(git -C "$repo" ls-tree -r --name-only HEAD -- src | grep '\.anl$' | sed 's#^src/##')
if [ "${#files[@]}" -eq 0 ]; then
  echo "vendor_angrpc: no src/*.anl files at HEAD in $repo" >&2
  exit 1
fi
for name in "${files[@]}"; do
  tmp="$(mktemp)"
  trap 'rm -f "$tmp"' EXIT
  {
    printf '; vendored from Antruly/angrpc @ %s: src/%s\n' "$commit" "$name"
    git -C "$repo" cat-file blob "HEAD:src/$name"
  } > "$tmp"
  chmod 0644 "$tmp"
  mv "$tmp" "$dest/$name"
  chmod 0644 "$dest/$name"
  trap - EXIT
done
# angrpc/src/grpc_frame.anl imports "zlib.anl" and angrpc/src/pb.anl /
# grpc_status.anl import "utf8.anl" relative to their source directory
# (resolved via ANLANG_INCLUDE_PATH in the standalone repo). Forward them to
# std.zlib / std.utf8 so std.grpc resolves without extra include paths.
cat > "$dest/zlib.anl" <<'SHIM'
(anl 1
  (module angrpc.zlib)

  ; Compatibility shim for angrpc/src/grpc_frame.anl, which imports "zlib.anl"
  ; relative to its source directory (resolved via ANLANG_INCLUDE_PATH in the
  ; standalone angrpc repository). Inside lib/vendor/angrpc this forwards to
  ; std.zlib so std.grpc resolves without extra include paths.

  (import "../../std/zlib.anl"
    (only
      (gzip_compress_or std_gzip_compress_or)
      (gzip_decompress_or std_gzip_decompress_or)
      (compress_or std_compress_or)
      (decompress_or std_decompress_or)))

  (fn gzip_compress_or
    (params (data string) (level i64) (fallback string)) (ret string) (effects alloc)
    (return (call std_gzip_compress_or data level fallback)))

  (fn gzip_decompress_or
    (params (data string) (max_out u64) (fallback string)) (ret string) (effects alloc)
    (return (call std_gzip_decompress_or data max_out fallback)))

  (fn compress_or
    (params (data string) (level i64) (fallback string)) (ret string) (effects alloc)
    (return (call std_compress_or data level fallback)))

  (fn decompress_or
    (params (data string) (max_out u64) (fallback string)) (ret string) (effects alloc)
    (return (call std_decompress_or data max_out fallback)))
)
SHIM
chmod 0644 "$dest/zlib.anl"
cat > "$dest/utf8.anl" <<'SHIM'
(anl 1
  (module angrpc.utf8)

  ; Compatibility shim for angrpc/src/pb.anl and grpc_status.anl, which import
  ; "utf8.anl" relative to their source directory (resolved via
  ; ANLANG_INCLUDE_PATH in the standalone angrpc repository). Inside
  ; lib/vendor/angrpc this forwards to std.utf8 so std.grpc resolves without
  ; extra include paths.

  (import "../../std/utf8.anl" (only (valid std_valid)))

  (fn valid
    (params (s string)) (ret bool) (effects)
    (return (call std_valid s)))
)
SHIM
chmod 0644 "$dest/utf8.anl"
echo "vendor_angrpc: synced ${#files[@]} files @ $(git -C "$repo" rev-parse --short=12 HEAD) -> $dest"
