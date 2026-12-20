#!/usr/bin/env bash
# Sync lib/vendor/anjson/anjson.anl from the standalone Antruly/anjson repo.
# Usage: scripts/vendor_anjson.sh [path-to-anjson-checkout]
set -euo pipefail
repo="${1:-$HOME/projects/anjson}"
src="$repo/src/anjson.anl"
if [ ! -f "$src" ]; then
  echo "vendor_anjson: missing $src (pass the anjson checkout path as the first argument)" >&2
  exit 1
fi
commit="$(git -C "$repo" rev-parse HEAD)"
root="$(cd "$(dirname "$0")/.." && pwd)"
dest="$root/lib/vendor/anjson/anjson.anl"
mkdir -p "$(dirname "$dest")"
tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT
{
  printf '; vendored from Antruly/anjson @ %s\n' "$commit"
  cat "$src"
} > "$tmp"
mv "$tmp" "$dest"
trap - EXIT
echo "vendor_anjson: synced $src @ $(git -C "$repo" rev-parse --short=12 HEAD) -> $dest"
