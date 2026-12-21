#!/usr/bin/env bash
# Sync the vendored Antruly/anio source modules into lib/vendor/anio/ and
# regenerate the thin std.anio* adapters.
#
# Usage: scripts/vendor_anio.sh [--from PATH]
# Default source is $ANIO_SRC or /home/zwy/dev/anio. Files are read from the
# pinned commit (git HEAD unless ANIO_SHA overrides it) so the vendored headers
# always match the copied bytes. Every vendored file starts with
# `; vendored from Antruly/anio @ <sha>`; the adapters in lib/std/ are generated
# from the public (non-private) functions of the vendored modules. Both the
# vendored files and the adapters are deterministic, so repeated runs are
# no-ops.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
src="${ANIO_SRC:-/home/zwy/dev/anio}"

while [ "$#" -gt 0 ]; do
  case "$1" in
    --from)
      if [ "$#" -lt 2 ]; then
        echo "vendor_anio: --from requires a path" >&2
        exit 2
      fi
      src="$2"
      shift 2
      ;;
    --from=*)
      src="${1#--from=}"
      shift
      ;;
    -h|--help)
      echo "usage: $(basename "$0") [--from PATH]"
      exit 0
      ;;
    *)
      echo "vendor_anio: unexpected argument: $1" >&2
      echo "usage: $(basename "$0") [--from PATH]" >&2
      exit 2
      ;;
  esac
done

has_git=0
if git -C "$src" rev-parse --verify HEAD >/dev/null 2>&1; then
  has_git=1
fi

use_blob=0
if [ -n "${ANIO_SHA:-}" ]; then
  sha="$ANIO_SHA"
  if [ "$has_git" = 1 ] && git -C "$src" rev-parse --verify "$sha^{commit}" >/dev/null 2>&1; then
    rev="$sha"
    use_blob=1
  elif [ "$has_git" = 0 ]; then
    use_blob=0
  else
    echo "vendor_anio: cannot resolve ANIO_SHA=$sha in $src" >&2
    exit 1
  fi
elif [ "$has_git" = 1 ]; then
  rev="HEAD"
  sha="$(git -C "$src" rev-parse --short=7 HEAD)"
  use_blob=1
else
  echo "vendor_anio: $src is not a git checkout (pass --from PATH)" >&2
  exit 1
fi

modules=(
  anio.anl
  anio_tcp.anl
  anio_udp.anl
  anio_pipe.anl
  anio_op_tcp.anl
)

read_src_file() {
  local name="$1"
  if [ "$use_blob" = 1 ]; then
    git -C "$src" cat-file blob "$rev:src/$name"
  else
    cat "$src/src/$name"
  fi
}

for name in "${modules[@]}"; do
  if [ "$use_blob" = 1 ]; then
    if ! git -C "$src" cat-file -e "$rev:src/$name" 2>/dev/null; then
      echo "vendor_anio: missing $src/src/$name at $sha" >&2
      exit 1
    fi
  elif [ ! -f "$src/src/$name" ]; then
    echo "vendor_anio: missing $src/src/$name" >&2
    exit 1
  fi
done

tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT
mkdir -p "$tmpdir/generated"

for name in "${modules[@]}"; do
  {
    printf '; vendored from Antruly/anio @ %s\n' "$sha"
    read_src_file "$name"
  } > "$tmpdir/$name"
done

python3 - "$tmpdir" <<'PY'
"""Generate thin std.anio* forwarding adapters from vendored anio sources."""
import pathlib
import sys

TMP = pathlib.Path(sys.argv[1])
MODULES = [
    ("anio.anl", "std.anio", "v_anio_"),
    ("anio_tcp.anl", "std.anio_tcp", "v_anio_tcp_"),
    ("anio_udp.anl", "std.anio_udp", "v_anio_udp_"),
    ("anio_pipe.anl", "std.anio_pipe", "v_anio_pipe_"),
    ("anio_op_tcp.anl", "std.anio_op_tcp", "v_anio_op_tcp_"),
]


class StrTok:
    def __init__(self, raw):
        self.raw = raw


class SExprError(ValueError):
    pass


def parse_sexprs(text):
    i = 0
    n = len(text)

    def skip():
        nonlocal i
        while i < n:
            c = text[i]
            if c in " \t\r\n":
                i += 1
            elif c == ";":
                while i < n and text[i] not in "\r\n":
                    i += 1
            elif c == "#" and i + 1 < n and text[i + 1] == "|":
                i += 2
                depth = 1
                while i < n and depth:
                    if text.startswith("#|", i):
                        depth += 1
                        i += 2
                    elif text.startswith("|#", i):
                        depth -= 1
                        i += 2
                    else:
                        i += 1
                if depth:
                    raise SExprError("unterminated block comment")
            else:
                break

    def parse_node():
        nonlocal i
        skip()
        if i >= n:
            raise SExprError("unexpected end of input")
        c = text[i]
        if c == "(":
            i += 1
            items = []
            while True:
                skip()
                if i >= n:
                    raise SExprError("unterminated list")
                if text[i] == ")":
                    i += 1
                    return items
                items.append(parse_node())
        if c == ")":
            raise SExprError("unexpected )")
        if c == '"':
            start = i
            i += 1
            while i < n:
                ch = text[i]
                if ch == "\\":
                    i += 2
                elif ch == '"':
                    i += 1
                    return StrTok(text[start:i])
                else:
                    i += 1
            raise SExprError("unterminated string")
        start = i
        while i < n and text[i] not in " \t\r\n()":
            if text[i] == ";":
                break
            i += 1
        if i == start:
            raise SExprError(f"unexpected character {text[i]!r} at {i}")
        return text[start:i]

    out = []
    while True:
        skip()
        if i >= n:
            break
        out.append(parse_node())
    return out


def head_is(node, name):
    return isinstance(node, list) and node and node[0] == name


def render(node):
    if isinstance(node, StrTok):
        return node.raw
    if isinstance(node, list):
        return "(" + " ".join(render(x) for x in node) + ")"
    return node


def parse_public_fns(path):
    roots = parse_sexprs(path.read_text(encoding="latin-1"))
    if len(roots) != 1 or not isinstance(roots[0], list) or roots[0][:2] != ["anl", "1"]:
        raise SExprError(f"{path}: expected a single (anl 1 ...) form")
    root = roots[0]
    if not any(head_is(item, "module") and len(item) == 2 for item in root[2:]):
        raise SExprError(f"{path}: missing module declaration")
    fns = []
    for item in root[2:]:
        if not head_is(item, "fn"):
            continue
        if len(item) < 5 or not isinstance(item[1], str):
            raise SExprError(f"{path}: malformed fn form")
        name = item[1]
        idx = 2
        doc = None
        private = False
        while idx < len(item) and isinstance(item[idx], list):
            head = item[idx][0] if item[idx] else None
            if head == "private":
                private = True
                idx += 1
            elif head in ("pub", "inline"):
                idx += 1
            elif head == "doc":
                if len(item[idx]) != 2 or not isinstance(item[idx][1], StrTok):
                    raise SExprError(f"{path}: {name}: malformed doc")
                doc = render(item[idx])
                idx += 1
            else:
                break
        if idx >= len(item) or not head_is(item[idx], "params"):
            raise SExprError(f"{path}: {name}: missing params")
        param_names = []
        param_forms = []
        for p in item[idx][1:]:
            if not isinstance(p, list) or len(p) != 2 or not isinstance(p[0], str):
                raise SExprError(f"{path}: {name}: malformed param {p!r}")
            param_names.append(p[0])
            param_forms.append(render(p))
        idx += 1
        if idx + 1 >= len(item) or not head_is(item[idx], "ret") or len(item[idx]) != 2:
            raise SExprError(f"{path}: {name}: missing ret")
        ret = render(item[idx][1])
        idx += 1
        if idx >= len(item) or not head_is(item[idx], "effects"):
            raise SExprError(f"{path}: {name}: missing effects")
        effects = " ".join(e for e in item[idx][1:] if isinstance(e, str))
        if not private:
            fns.append({
                "name": name,
                "doc": doc,
                "param_names": param_names,
                "params": " ".join(param_forms),
                "ret": ret,
                "effects": effects,
            })
    seen = set()
    for fn in fns:
        if fn["name"] in seen:
            raise SExprError(f"{path}: duplicate public function {fn['name']}")
        seen.add(fn["name"])
    return fns


def emit_adapter(src_file, std_module, prefix, fns):
    lines = []
    lines.append("(anl 1")
    lines.append(f"  (module {std_module})")
    lines.append("")
    lines.append("  ; Thin adapter: the implementation is vendored from Antruly/anio")
    lines.append(f"  ; (lib/vendor/anio/{src_file}, synced by scripts/vendor_anio.sh).")
    lines.append("  ; Generated by scripts/vendor_anio.sh; do not edit by hand.")
    lines.append("  ; Public names, signatures, docs and effects match the vendor module.")
    lines.append("  ; No engine logic lives in the standard library.")
    lines.append("")
    lines.append(f'  (import "../vendor/anio/{src_file}"')
    lines.append("    (only")
    for fn in fns:
        lines.append(f"      ({fn['name']} {prefix}{fn['name']})")
    lines.append("    ))")
    lines.append("")
    for fn in fns:
        lines.append(f"  (fn {fn['name']}")
        if fn["doc"] is not None:
            lines.append(f"    {fn['doc']}")
        ps = fn["params"]
        ef = fn["effects"]
        lines.append(
            f"    (params{' ' + ps if ps else ''}) (ret {fn['ret']}) (effects{' ' + ef if ef else ''})"
        )
        call = f"(call {prefix}{fn['name']}" + "".join(
            f" {p}" for p in fn["param_names"]
        ) + ")"
        if fn["ret"] == "unit":
            lines.append(f"    {call}")
            lines.append("    (return (const unit)))")
        else:
            lines.append(f"    (return {call}))")
        lines.append("")
    lines.append(")")
    return "\n".join(lines) + "\n"


for src_file, std_module, prefix in MODULES:
    fns = parse_public_fns(TMP / src_file)
    out_name = std_module.split(".", 1)[1] + ".anl"
    text = emit_adapter(src_file, std_module, prefix, fns)
    (TMP / "generated" / out_name).write_text(text, encoding="latin-1")
PY

write_if_changed() {
  local tmp="$1" dest="$2"
  if [ -f "$dest" ] && cmp -s "$tmp" "$dest"; then
    rm -f "$tmp"
    return 0
  fi
  mkdir -p "$(dirname "$dest")"
  chmod 0644 "$tmp"
  mv "$tmp" "$dest"
}

for name in "${modules[@]}"; do
  write_if_changed "$tmpdir/$name" "$root/lib/vendor/anio/$name"
done

adapters=(
  anio.anl
  anio_tcp.anl
  anio_udp.anl
  anio_pipe.anl
  anio_op_tcp.anl
)
for name in "${adapters[@]}"; do
  write_if_changed "$tmpdir/generated/$name" "$root/lib/std/$name"
done
trap - EXIT
rm -rf "$tmpdir"

echo "vendor_anio: synced ${#modules[@]} modules @ $sha -> lib/vendor/anio/, regenerated ${#adapters[@]} adapters in lib/std/"
