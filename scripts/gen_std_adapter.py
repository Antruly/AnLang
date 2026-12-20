#!/usr/bin/env python3
"""Generate thin std adapters over the vendored protocol libraries.

Reads the vendored Antruly/anhttp1, Antruly/anhttp2, Antruly/anhttp3 and
Antruly/angrpc sources under lib/vendor/, extracts every top-level function
and type (excluding main.anl), and writes:
  lib/std/http1.anl  (module std.http1)
  lib/std/http2.anl  (module std.http2)
  lib/std/http3.anl  (module std.http3)
  lib/std/grpc.anl   (module std.grpc)

Adapter rules:
  * every vendor function is imported under an internal alias `v_<module>_<name>`
    and re-exported with the original name, signature, doc and effects;
  * every vendor struct/enum is re-declared with identical fields under the
    original public name;
  * struct parameters are converted adapter -> vendor and struct return values
    are converted vendor -> adapter at the call boundary (AnLang named types
    are nominal, so the adapter owns its public declarations).

The script is deterministic; re-run it after `scripts/vendor_anhttp*.sh`.
"""
from __future__ import annotations

import argparse
import pathlib
import sys
from dataclasses import dataclass, field


@dataclass
class StrTok:
    raw: str  # includes the surrounding double quotes


class SExprError(ValueError):
    pass


def parse_sexprs(text: str):
    """Parse one or more S-expressions, skipping ; and nested #| |# comments."""
    i = 0
    n = len(text)

    def skip():
        nonlocal i
        while i < n:
            c = text[i]
            if c in ' \t\r\n':
                i += 1
            elif c == ';':
                while i < n and text[i] not in '\r\n':
                    i += 1
            elif c == '#' and i + 1 < n and text[i + 1] == '|':
                i += 2
                depth = 1
                while i < n and depth:
                    if text.startswith('#|', i):
                        depth += 1
                        i += 2
                    elif text.startswith('|#', i):
                        depth -= 1
                        i += 2
                    else:
                        i += 1
                if depth:
                    raise SExprError('unterminated block comment')
            else:
                break

    def parse_node():
        nonlocal i
        skip()
        if i >= n:
            raise SExprError('unexpected end of input')
        c = text[i]
        if c == '(':
            i += 1
            items = []
            while True:
                skip()
                if i >= n:
                    raise SExprError('unterminated list')
                if text[i] == ')':
                    i += 1
                    return items
                items.append(parse_node())
        if c == ')':
            raise SExprError('unexpected )')
        if c == '"':
            start = i
            i += 1
            while i < n:
                ch = text[i]
                if ch == '\\':
                    i += 2
                elif ch == '"':
                    i += 1
                    return StrTok(text[start:i])
                else:
                    i += 1
            raise SExprError('unterminated string')
        start = i
        while i < n and text[i] not in ' \t\r\n()':
            if text[i] == ';':
                break
            i += 1
        if i == start:
            raise SExprError(f'unexpected character {text[i]!r} at {i}')
        return text[start:i]

    out = []
    while True:
        skip()
        if i >= n:
            break
        out.append(parse_node())
    return out


def head_is(node, name: str) -> bool:
    return isinstance(node, list) and node and node[0] == name


def render(node) -> str:
    if isinstance(node, StrTok):
        return node.raw
    if isinstance(node, list):
        return '(' + ' '.join(render(x) for x in node) + ')'
    return node


def type_text(node) -> str:
    return render(node)


@dataclass
class Param:
    name: str
    type: str


@dataclass
class FnDef:
    module: str
    name: str
    params: list[Param]
    ret: str
    effects: list[str]
    doc: StrTok | None = None
    inline: bool = False


@dataclass
class TypeDef:
    module: str
    name: str
    kind: str  # struct / enum / opaque
    form: list
    fields: list[tuple[str, str]] = field(default_factory=list)


@dataclass
class ModuleDef:
    src_file: str
    vendor_module: str
    file_stem: str
    functions: list[FnDef] = field(default_factory=list)
    types: list[TypeDef] = field(default_factory=list)


def parse_module(path: pathlib.Path, stem: str) -> ModuleDef:
    text = path.read_bytes().decode('latin-1')
    roots = parse_sexprs(text)
    if len(roots) != 1 or not isinstance(roots[0], list) or roots[0][:2] != ['anl', '1']:
        raise SExprError(f'{path}: expected a single (anl 1 ...) form')
    root = roots[0]
    mod_name = None
    for item in root[2:]:
        if head_is(item, 'module') and len(item) == 2:
            mod_name = item[1]
    if not mod_name:
        raise SExprError(f'{path}: missing module declaration')
    mod = ModuleDef(src_file=path.name, vendor_module=mod_name, file_stem=stem)
    for item in root[2:]:
        if head_is(item, 'fn'):
            mod.functions.append(parse_fn(mod_name, item))
        elif head_is(item, 'type'):
            mod.types.append(parse_type(mod_name, item))
    return mod


def parse_fn(mod_name: str, form: list) -> FnDef:
    if len(form) < 5 or not isinstance(form[1], str):
        raise SExprError(f'{mod_name}: malformed fn form')
    name = form[1]
    idx = 2
    doc = None
    inline = False
    while idx < len(form) and isinstance(form[idx], list):
        head = form[idx][0] if form[idx] else None
        if head == 'inline':
            inline = True
            idx += 1
        elif head == 'doc':
            if len(form[idx]) != 2 or not isinstance(form[idx][1], StrTok):
                raise SExprError(f'{mod_name}.{name}: malformed doc')
            doc = form[idx][1]
            idx += 1
        elif head in ('private', 'pub'):
            idx += 1
        elif head == 'params':
            break
        else:
            break
    if idx >= len(form) or not head_is(form[idx], 'params'):
        raise SExprError(f'{mod_name}.{name}: missing params')
    params = []
    for p in form[idx][1:]:
        if not isinstance(p, list) or len(p) != 2 or not isinstance(p[0], str):
            raise SExprError(f'{mod_name}.{name}: malformed param {p!r}')
        params.append(Param(p[0], type_text(p[1])))
    idx += 1
    if idx + 1 >= len(form) or not head_is(form[idx], 'ret') or len(form[idx]) != 2:
        raise SExprError(f'{mod_name}.{name}: missing ret')
    ret = type_text(form[idx][1])
    idx += 1
    if idx >= len(form) or not head_is(form[idx], 'effects'):
        raise SExprError(f'{mod_name}.{name}: missing effects')
    effects = [e for e in form[idx][1:] if isinstance(e, str)]
    return FnDef(module=mod_name, name=name, params=params, ret=ret,
                 effects=effects, doc=doc, inline=inline)


def parse_type(mod_name: str, form: list) -> TypeDef:
    if len(form) < 3 or not isinstance(form[1], str) or not isinstance(form[2], str):
        raise SExprError(f'{mod_name}: malformed type form')
    kind, name = form[1], form[2]
    fields = []
    if kind == 'struct':
        for part in form[3:]:
            if head_is(part, 'field') and len(part) == 3:
                fields.append((part[1], type_text(part[2])))
    return TypeDef(module=mod_name, name=name, kind=kind, form=form, fields=fields)


def collect_functions(mods: list[ModuleDef]):
    out = []
    for m in mods:
        out.extend(m.functions)
    return out


def collect_types(mods: list[ModuleDef]) -> dict[str, TypeDef]:
    out = {}
    for m in mods:
        for t in m.types:
            if t.name in out:
                raise SExprError(f'duplicate type {t.name} in {out[t.name].module} and {t.module}')
            out[t.name] = t
    return out


def emit_type(t: TypeDef, out: list[str]):
    if t.kind == 'struct':
        out.append(f'  (type struct {t.name}')
        if t.fields:
            for fname, ftype in t.fields:
                out.append(f'    (field {fname} {ftype})')
            out[-1] = out[-1] + ')'
        else:
            out[-1] = out[-1] + ')'
    elif t.kind == 'enum':
        out.append(f'  (type enum {t.name}')
        for part in t.form[3:]:
            out.append(f'    {render(part)}')
        if len(t.form) > 3:
            out[-1] = out[-1] + ')'
        else:
            out[-1] = out[-1] + ')'
    else:
        out.append('  ' + render(t.form))
    out.append('')


def unique_local(base: str, taken: set[str]) -> str:
    name = base
    while name in taken:
        name += '_'
    taken.add(name)
    return name


def emit_adapter(std_module: str, proto: str, spec_title: str, mods: list[ModuleDef],
                 out_path: pathlib.Path) -> tuple[int, int]:
    types = collect_types(mods)
    type_names = set(types)
    functions = collect_functions(mods)

    seen = set()
    for fn in functions:
        if fn.name in seen:
            raise SExprError(f'duplicate exported name {fn.name} ({proto})')
        if fn.name in type_names:
            raise SExprError(f'function/type name collision {fn.name} ({proto})')
        seen.add(fn.name)

    # Validate struct params/returns refer to known named types when they aren't
    # primitive/builtin type names.
    primitive = {'unit', 'bool', 'string', 'u8', 'u16', 'u32', 'u64', 'i8', 'i16',
                 'i32', 'i64', 'f32', 'f64', 'u8x16', 'u8x32'}
    for fn in functions:
        for p in fn.params:
            if p.type not in primitive and p.type not in type_names:
                raise SExprError(f'{fn.module}.{fn.name}: unknown param type {p.type}')
        if fn.ret not in primitive and fn.ret not in type_names:
            raise SExprError(f'{fn.module}.{fn.name}: unknown ret type {fn.ret}')

    # Which vendor types must be imported so wrappers can construct vendor
    # values for struct params (conversion adapter -> vendor).
    needed_types: set[str] = set()
    for fn in functions:
        for p in fn.params:
            if p.type in type_names:
                needed_types.add(p.type)

    out: list[str] = []
    out.append('(anl 1')
    out.append(f'  (module {std_module})')
    out.append('')
    out.append(f'  ; Thin adapter: the implementation is vendored from Antruly/{proto}')
    out.append(f'  ; (lib/vendor/{proto}/, synced by scripts/vendor_{proto}.sh).')
    out.append('  ; Generated by scripts/gen_std_adapter.py; do not edit by hand.')
    out.append('  ; Public names, signatures, docs and effects match the vendor modules.')
    out.append('  ; Structs are re-declared here because AnLang named types are nominal;')
    out.append('  ; wrappers convert struct arguments/results at the vendor boundary.')
    out.append('')

    # Public type declarations.
    for m in mods:
        if not m.types:
            continue
        for t in m.types:
            emit_type(t, out)

    # Imports with internal aliases.
    for m in mods:
        entries = []
        for fn in m.functions:
            entries.append((fn.name, f'v_{m.file_stem}_{fn.name}'))
        for t in m.types:
            if t.name in needed_types:
                entries.append((t.name, f'v_{m.file_stem}_{t.name}'))
        if not entries:
            continue
        out.append(f'  (import "../vendor/{proto}/{m.src_file}"')
        out.append('    (only')
        for orig, alias in entries:
            out.append(f'      ({orig} {alias})')
        out.append('    ))')
        out.append('')

    # Forwarding functions.
    for fn in functions:
        m = next(mm for mm in mods if fn.module == mm.vendor_module)
        alias = f'v_{m.file_stem}_{fn.name}'
        taken = {p.name for p in fn.params}
        arg_names = []
        conv_lines = []
        for p in fn.params:
            if p.type in type_names:
                local = unique_local(f'v_{p.name}', taken)
                tdef = types[p.type]
                tm = next(mm for mm in mods if mm.vendor_module == tdef.module)
                vendor_alias = f'v_{tm.file_stem}_{p.type}'
                conv_lines.append(f'    (let {local} (make {vendor_alias}')
                for fname, _ in tdef.fields:
                    conv_lines.append(f'      (field {fname} (get {p.name} {fname}))')
                conv_lines[-1] += '))'
                arg_names.append(local)
            else:
                arg_names.append(p.name)

        params_txt = ' '.join(
            f'({p.name} {p.type})' for p in fn.params)
        effects_txt = ' '.join(fn.effects)
        call = f'(call {alias}' + ''.join(f' {a}' for a in arg_names) + ')'

        out.append(f'  (fn {fn.name}')
        if fn.doc is not None:
            out.append(f'    (doc {fn.doc.raw})')
        out.append(f'    (params{" " + params_txt if params_txt else ""}) (ret {fn.ret}) (effects{" " + effects_txt if effects_txt else ""})')
        out.extend(conv_lines)
        if fn.ret in type_names:
            rname = unique_local('v_res', taken)
            tdef = types[fn.ret]
            out.append(f'    (let {rname} {call})')
            out.append(f'    (return (make {fn.ret}')
            for fname, _ in tdef.fields:
                out.append(f'      (field {fname} (get {rname} {fname}))')
            out[-1] += ')))'
        elif fn.ret == 'unit':
            out.append(f'    {call}')
            out.append('    (return (const unit)))')
        else:
            out.append(f'    (return {call}))')
        out.append('')

    out.append(')')
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # Write latin-1 so raw bytes inside string literals (for example the
    # static tables in anhttp3/src/tables.anl) round-trip unchanged from the
    # latin-1-decoded source text.  Pure-ASCII adapters are byte-identical.
    out_path.write_text('\n'.join(out) + '\n', encoding='latin-1')
    return len(functions), len(types)


def emit_markdown(proto: str, spec_title: str, mods: list[ModuleDef]) -> str:
    """Render a compact Markdown summary of all exports for docs/STDLIB.md."""
    lines = []
    nfn = sum(len(m.functions) for m in mods)
    nty = sum(len(m.types) for m in mods)
    lines.append(f'- 覆盖 `{proto}` 全部非 `main` 模块：{nfn} 个函数、{nty} 个类型（由 `scripts/gen_std_adapter.py` 生成适配层）。')
    lines.append('')
    for m in mods:
        lines.append(f'### 模块 `{m.src_file}`')
        lines.append('')
        if m.types:
            lines.append('- 类型：' + '、'.join(f'`{t.name}`' for t in m.types))
        for fn in m.functions:
            ps = ', '.join(f'{p.name}: {p.type}' for p in fn.params)
            eff = ' '.join(fn.effects) if fn.effects else '无'
            doc = ''
            if fn.doc is not None:
                raw = fn.doc.raw
                text = raw[1:-1] if len(raw) >= 2 else raw
                text = text.replace('|', '\\|').replace('\n', ' ')
                doc = f' — {text}'
            lines.append(f'- `{fn.name}({ps}) -> {fn.ret}`（effects: {eff}）{doc}')
        lines.append('')
    return '\n'.join(lines)


LIBS = {
    'http1': {
        'proto': 'anhttp1',
        'module': 'std.http1',
        'title': 'HTTP/1.1',
        'stems': ['model', 'scan', 'parse', 'chunked', 'stream', 'sha256', 'api'],
        'intro': (
            '基于 vendored 自 [Antruly/anhttp1](https://github.com/Antruly/anhttp1) 的实现'
            '（`lib/vendor/anhttp1/`，由 `scripts/vendor_anhttp1.sh` 同步；薄适配层 '
            '`lib/std/http1.anl` 由 `scripts/gen_std_adapter.py` 生成）。导出函数/类型/常量保持 '
            'vendor 模块原名、签名与 effects；`parse_result`、`parse_options`、`chunked_result` '
            '等结构体在适配层重声明并在调用边界转换。'),
    },
    'http2': {
        'proto': 'anhttp2',
        'module': 'std.http2',
        'title': 'HTTP/2',
        'stems': ['model', 'tables', 'huffman', 'hpack', 'frame', 'http', 'conn', 'util'],
        'intro': (
            '基于 vendored 自 [Antruly/anhttp2](https://github.com/Antruly/anhttp2) 的实现'
            '（`lib/vendor/anhttp2/`，由 `scripts/vendor_anhttp2.sh` 同步；薄适配层 '
            '`lib/std/http2.anl` 由 `scripts/gen_std_adapter.py` 生成）。导出函数/类型/常量保持 '
            'vendor 模块原名、签名与 effects；`frame_view`、`hpack_result`、`feed_result` '
            '等结构体在适配层重声明并在调用边界转换。'),
    },
    'http3': {
        'proto': 'anhttp3',
        'module': 'std.http3',
        'title': 'HTTP/3',
        'stems': ['api', 'conn', 'frame', 'http', 'huffman', 'model', 'qpack_common',
                  'qpack_dec', 'qpack_enc', 'stream', 'tables', 'util'],
        'intro': (
            '基于 vendored 自 [Antruly/anhttp3](https://github.com/Antruly/anhttp3) 的实现'
            '（`lib/vendor/anhttp3/`，由 `scripts/vendor_anhttp3.sh` 同步；薄适配层 '
            '`lib/std/http3.anl` 由 `scripts/gen_std_adapter.py` 生成）。导出函数/类型/常量保持 '
            'vendor 模块原名、签名与 effects；`conn_config`、`h3_frame`、`qpack_result`、'
            '`h3_recv_result` 等结构体在适配层重声明并在调用边界转换。'),
    },
    'grpc': {
        'proto': 'angrpc',
        'module': 'std.grpc',
        'title': 'gRPC',
        'stems': ['api', 'float_bits', 'grpc_call', 'grpc_frame', 'grpc_headers', 'grpc_meta',
                  'grpc_status', 'hex', 'model', 'pb', 'schema', 'wire'],
        'intro': (
            '基于 vendored 自 [Antruly/angrpc](https://github.com/Antruly/angrpc) 的实现'
            '（`lib/vendor/angrpc/`，由 `scripts/vendor_angrpc.sh` 同步；薄适配层 '
            '`lib/std/grpc.anl` 由 `scripts/gen_std_adapter.py` 生成）。导出函数/类型/常量保持 '
            'vendor 模块原名、签名与 effects；`grpc_status_result`、`pb_decode_result`、'
            '`pb_field_info`、`grpc_meta_entry` 等结构体在适配层重声明并在调用边界转换。'
            'gRPC 压缩转发到 `std.zlib`，UTF-8 校验转发到 `std.utf8`（`lib/vendor/angrpc/` '
            '中的兼容 shim）。'),
    },
}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', default=str(pathlib.Path(__file__).resolve().parents[1]),
                    help='AnLang repository root (default: parent of scripts/)')
    ap.add_argument('--lib', action='append', choices=list(LIBS), dest='libs',
                    help='restrict to one library (repeatable; default: all)')
    ap.add_argument('--markdown', action='store_true',
                    help='print Markdown API summary instead of writing adapters')
    args = ap.parse_args()
    root = pathlib.Path(args.root)
    selected = args.libs or list(LIBS)

    loaded = {}
    for key in selected:
        spec = LIBS[key]
        mods = []
        for stem in spec['stems']:
            path = root / 'lib' / 'vendor' / spec['proto'] / f'{stem}.anl'
            if not path.exists():
                raise SystemExit(f'missing vendored source: {path}')
            mods.append(parse_module(path, stem))
        loaded[key] = mods

    if args.markdown:
        for key in selected:
            spec = LIBS[key]
            print(f"## `{spec['module']}`（{spec['title']}）")
            print()
            print(spec['intro'])
            print()
            print(emit_markdown(spec['proto'], spec['title'], loaded[key]))
        return

    parts = []
    for key in selected:
        spec = LIBS[key]
        nfn, nty = emit_adapter(spec['module'], spec['proto'], spec['title'],
                                loaded[key], root / 'lib' / 'std' / f'{key}.anl')
        parts.append(f"{spec['module']} {nfn} functions, {nty} types")
    print('gen_std_adapter: ' + '; '.join(parts))


if __name__ == '__main__':
    main()
