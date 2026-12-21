#!/usr/bin/env python3
"""Generate lib/std/unicode_data.anl from Python's unicodedata module.

Source and version: Python standard library `unicodedata`
(`unicodedata.unidata_version`, currently 16.0.0 in the build environment).
The generated file records the exact Unicode version in its header comment.
No C tables, external modules, or hand-written ranges are used.

Generation method:
  * Properties are derived for every scalar and surrogate code point
    0..0x10FFFF using Python's Unicode predicates:
      - category: `unicodedata.category(chr(cp))`
      - alphabetic: `chr(cp).isalpha()` (Unicode Alphabetic)
      - numeric: `chr(cp).isnumeric()` (Unicode Numeric)
      - upper/lower: `chr(cp).isupper()` / `chr(cp).islower()`
      - whitespace: the 25 code points of Unicode White_Space
  * Adjacent code points with identical (category, flags) are collapsed into
    a contiguous range table sorted by start code point.  Each record is
    8 lowercase ASCII hex digits packing `(start << 10) | (category << 5) |
    flags` so binary search only decodes fixed-width records.
  * Simple 1:1 case mappings use `str.upper()`, `str.lower()` and
    `str.casefold()` restricted to single-code-point results.  Multi-code-point
    full mappings (for example U+00DF -> "SS", U+0130 -> "i" + U+0307) and
    context/locale-dependent mappings are intentionally omitted, so those
    code points map to themselves.  Each table is sorted by source code point
    and encodes `(source << 24) | target` as 12 lowercase ASCII hex digits;
    binary search is O(log n) and never scans the table linearly.

Run from anywhere:
  python3 scripts/gen_unicode_data.py
"""
from __future__ import annotations

import unicodedata
from pathlib import Path

WHITESPACE = frozenset(
    {0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x20, 0x85, 0xA0, 0x1680}
    | set(range(0x2000, 0x200B))
    | {0x2028, 0x2029, 0x202F, 0x205F, 0x3000}
)
assert len(WHITESPACE) == 25

CATEGORIES = [
    "Cn", "Lu", "Ll", "Lt", "Lm", "Lo", "Mn", "Mc", "Me",
    "Nd", "Nl", "No", "Pc", "Pd", "Ps", "Pe", "Pi",
    "Pf", "Po", "Sm", "Sc", "Sk", "So", "Zs", "Zl",
    "Zp", "Cc", "Cf", "Cs", "Co",
]
CATEGORY_CODE = {name: index for index, name in enumerate(CATEGORIES)}

FLAG_ALPHA = 1
FLAG_NUMERIC = 2
FLAG_UPPER = 4
FLAG_LOWER = 8
FLAG_WHITESPACE = 16


def props(cp: int) -> tuple[int, int]:
    ch = chr(cp)
    cat = CATEGORY_CODE[unicodedata.category(ch)]
    flags = 0
    if ch.isalpha():
        flags |= FLAG_ALPHA
    if ch.isnumeric():
        flags |= FLAG_NUMERIC
    if ch.isupper():
        flags |= FLAG_UPPER
    if ch.islower():
        flags |= FLAG_LOWER
    if cp in WHITESPACE:
        flags |= FLAG_WHITESPACE
    return cat, flags


def build_property_table() -> str:
    records: list[str] = []
    start = 0
    last = props(0)
    for cp in range(1, 0x110000):
        cur = props(cp)
        if cur != last:
            assert cp > start
            records.append(encode_prop_record(start, last))
            start = cp
            last = cur
    records.append(encode_prop_record(start, last))
    assert start <= 0x10FFFF
    # Validate the partition is sorted and parseable with the expected schema.
    parsed = [decode_prop_record(r) for r in records]
    assert parsed[0][0] == 0
    for idx in range(1, len(parsed)):
        assert parsed[idx - 1][0] < parsed[idx][0]
    assert records and all(len(r) == 8 for r in records)
    return "".join(records)


def encode_prop_record(start: int, state: tuple[int, int]) -> str:
    cat, flags = state
    assert 0 <= start <= 0x10FFFF
    assert 0 <= cat < 32 and 0 <= flags < 32
    value = (start << 10) | (cat << 5) | flags
    return f"{value:08x}"


def decode_prop_record(record: str) -> tuple[int, int, int]:
    assert len(record) == 8
    value = int(record, 16)
    return value >> 10, (value >> 5) & 31, value & 31


def simple_mapping(fn) -> list[tuple[int, int]]:
    pairs: list[tuple[int, int]] = []
    for cp in range(0x110000):
        ch = chr(cp)
        mapped = fn(ch)
        if mapped == ch:
            continue
        if len(mapped) != 1:
            continue
        target = ord(mapped)
        assert 0 <= target <= 0x10FFFF
        assert target != cp
        pairs.append((cp, target))
    assert pairs == sorted(pairs)
    assert len({src for src, _ in pairs}) == len(pairs)
    return pairs


def encode_case_table(pairs: list[tuple[int, int]]) -> str:
    parts = []
    for src, dst in pairs:
        assert 0 <= src <= 0x10FFFF and 0 <= dst <= 0x10FFFF
        parts.append(f"{src:06x}{dst:06x}")
    table = "".join(parts)
    assert len(table) % 12 == 0
    for idx in range(0, len(table), 12):
        src = int(table[idx:idx + 6], 16)
        dst = int(table[idx + 6:idx + 12], 16)
        assert src != dst
        if idx:
            prev = int(table[idx - 12:idx - 6], 16)
            assert prev < src
    return table


def template(version: str, props_tbl: str, upper_tbl: str,
             lower_tbl: str, fold_tbl: str) -> str:
    return f'''(anl 1
  (module std.unicode_data)

  ; Generated by scripts/gen_unicode_data.py. Do not edit by hand.
  ; Source: Python unicodedata {version} (Unicode {version}).
  ; Property table: sorted contiguous ranges, 8 ASCII hex chars per record:
  ;   (start << 10) | (category << 5) | flags
  ; Category codes: 0 Cn, 1 Lu, 2 Ll, 3 Lt, 4 Lm, 5 Lo, 6 Mn, 7 Mc,
  ;   8 Me, 9 Nd, 10 Nl, 11 No, 12 Pc, 13 Pd, 14 Ps, 15 Pe, 16 Pi,
  ;   17 Pf, 18 Po, 19 Sm, 20 Sc, 21 Sk, 22 So, 23 Zs, 24 Zl, 25 Zp,
  ;   26 Cc, 27 Cf, 28 Cs, 29 Co.
  ; Property flags: 1 alphabetic, 2 numeric, 4 uppercase, 8 lowercase,
  ;   16 White_Space.
  ; Case tables: sorted (source, target) pairs, 12 ASCII hex chars per
  ;   record, simple 1:1 mappings only (identity when absent).

  (fn props_table
    (private)
    (doc "generated sorted property range table string")
    (params) (ret string) (effects)
    (return "{props_tbl}"))

  (fn upper_table
    (private)
    (doc "generated sorted simple uppercase mapping table string")
    (params) (ret string) (effects)
    (return "{upper_tbl}"))

  (fn lower_table
    (private)
    (doc "generated sorted simple lowercase mapping table string")
    (params) (ret string) (effects)
    (return "{lower_tbl}"))

  (fn fold_table
    (private)
    (doc "generated sorted simple 1:1 case-folding mapping table string")
    (params) (ret string) (effects)
    (return "{fold_tbl}"))

  (fn hex_nibble
    (private) (inline)
    (doc "decode one ASCII hex digit into 0..15")
    (params (c u8)) (ret u32) (effects)
    (let x (cast wrap u32 c))
    (return (add (band x (const u32 15))
                 (mul (shr x (const u32 6)) (const u32 9)))))

  (fn hex6
    (private) (inline)
    (doc "decode six ASCII hex digits at off as u32")
    (params (t string) (off u64)) (ret u32) (effects)
    (let a (call hex_nibble (str.byte_at t off)))
    (let b (call hex_nibble (str.byte_at t (add off (const u64 1)))))
    (let c (call hex_nibble (str.byte_at t (add off (const u64 2)))))
    (let d (call hex_nibble (str.byte_at t (add off (const u64 3)))))
    (let e (call hex_nibble (str.byte_at t (add off (const u64 4)))))
    (let f (call hex_nibble (str.byte_at t (add off (const u64 5)))))
    (return (add (shl a (const u32 20))
              (add (shl b (const u32 16))
                (add (shl c (const u32 12))
                  (add (shl d (const u32 8))
                    (add (shl e (const u32 4)) f)))))))

  (fn hex8
    (private) (inline)
    (doc "decode eight ASCII hex digits at off as u32")
    (params (t string) (off u64)) (ret u32) (effects)
    (let a (call hex_nibble (str.byte_at t off)))
    (let b (call hex_nibble (str.byte_at t (add off (const u64 1)))))
    (let c (call hex_nibble (str.byte_at t (add off (const u64 2)))))
    (let d (call hex_nibble (str.byte_at t (add off (const u64 3)))))
    (let e (call hex_nibble (str.byte_at t (add off (const u64 4)))))
    (let f (call hex_nibble (str.byte_at t (add off (const u64 5)))))
    (let g (call hex_nibble (str.byte_at t (add off (const u64 6)))))
    (let h (call hex_nibble (str.byte_at t (add off (const u64 7)))))
    (return (add (shl a (const u32 28))
              (add (shl b (const u32 24))
                (add (shl c (const u32 20))
                  (add (shl d (const u32 16))
                    (add (shl e (const u32 12))
                      (add (shl f (const u32 8))
                        (add (shl g (const u32 4)) h)))))))))

  (fn property_record
    (doc "packed (category << 5) | property flags for cp; 0 (Cn) outside Unicode range")
    (params (cp u32)) (ret u32) (effects)
    (if (gt cp (const u32 1114111)) (do (return (const u32 0))) (do))
    (let t (call props_table))
    (let lo (const u64 0))
    (let hi (shr (str.len t) (const u64 3)))
    (let mid (const u64 0))
    (let off (const u64 0))
    (let rec (const u32 0))
    (while (lt lo hi) (do
      (set mid (shr (add lo hi) (const u64 1)))
      (set off (shl mid (const u64 3)))
      (set rec (call hex8 t off))
      (if (le (shr rec (const u32 10)) cp)
        (do (set lo (add mid (const u64 1))))
        (do (set hi mid)))))
    (set off (shl (sub lo (const u64 1)) (const u64 3)))
    (return (band (call hex8 t off) (const u32 1023))))

  (fn lookup_case
    (private)
    (doc "binary search sorted 12-hex-char simple case mapping table")
    (params (t string) (cp u32)) (ret u32) (effects)
    (let lo (const u64 0))
    (let hi (match (div (str.len t) (const u64 12))
               (ok v) v
               (err) (const u64 0)))
    (let mid (const u64 0))
    (let off (const u64 0))
    (let key (const u32 0))
    (while (lt lo hi) (do
      (set mid (shr (add lo hi) (const u64 1)))
      (set off (mul mid (const u64 12)))
      (set key (call hex6 t off))
      (if (lt key cp)
        (do (set lo (add mid (const u64 1))))
        (do
          (if (gt key cp)
            (do (set hi mid))
            (do (return (call hex6 t (add off (const u64 6))))))))
      ))
    (return cp))

  (fn category_code
    (doc "Unicode general category code 0..29 for cp (0 Cn for unassigned/out of range)")
    (params (cp u32)) (ret u32) (effects)
    (return (shr (call property_record cp) (const u32 5))))

  (fn is_alphabetic
    (doc "Unicode Alphabetic property for cp")
    (params (cp u32)) (ret bool) (effects)
    (return (ne (band (call property_record cp) (const u32 1)) (const u32 0))))

  (fn is_numeric
    (doc "Unicode Numeric property for cp")
    (params (cp u32)) (ret bool) (effects)
    (return (ne (band (call property_record cp) (const u32 2)) (const u32 0))))

  (fn is_upper
    (doc "Unicode Uppercase property for cp")
    (params (cp u32)) (ret bool) (effects)
    (return (ne (band (call property_record cp) (const u32 4)) (const u32 0))))

  (fn is_lower
    (doc "Unicode Lowercase property for cp")
    (params (cp u32)) (ret bool) (effects)
    (return (ne (band (call property_record cp) (const u32 8)) (const u32 0))))

  (fn is_whitespace
    (doc "Unicode White_Space property for cp")
    (params (cp u32)) (ret bool) (effects)
    (return (ne (band (call property_record cp) (const u32 16)) (const u32 0))))

  (fn upper_cp
    (doc "simple Unicode uppercase mapping for cp (identity when unmapped)")
    (params (cp u32)) (ret u32) (effects)
    (return (call lookup_case (call upper_table) cp)))

  (fn lower_cp
    (doc "simple Unicode lowercase mapping for cp (identity when unmapped)")
    (params (cp u32)) (ret u32) (effects)
    (return (call lookup_case (call lower_table) cp)))

  (fn fold_cp
    (doc "simple 1:1 Unicode case-fold mapping for cp (identity when unmapped)")
    (params (cp u32)) (ret u32) (effects)
    (return (call lookup_case (call fold_table) cp)))
)
'''


def main() -> None:
    version = unicodedata.unidata_version
    props_tbl = build_property_table()
    upper = simple_mapping(str.upper)
    lower = simple_mapping(str.lower)
    fold = simple_mapping(str.casefold)
    # Cross-check expected simple-mapping behavior before emitting.
    upper_map = dict(upper)
    lower_map = dict(lower)
    fold_map = dict(fold)
    assert upper_map.get(0x61) == 0x41
    assert 0xDF not in upper_map  # ß -> SS is multi-code-point
    assert 0x130 not in lower_map  # İ -> i + U+0307 is multi-code-point
    assert lower_map.get(0x1E9E) == 0xDF
    assert fold_map.get(0x3C2) == 0x3C3
    assert upper_map.get(0x10428) == 0x10400
    assert lower_map.get(0x10400) == 0x10428

    out = Path(__file__).resolve().parents[1] / "lib" / "std" / "unicode_data.anl"
    out.write_text(
        template(version, props_tbl, encode_case_table(upper),
                 encode_case_table(lower), encode_case_table(fold)),
        encoding="utf-8",
    )
    print(
        f"wrote {out} (Unicode {version}, "
        f"{len(props_tbl) // 8} property ranges, "
        f"{len(upper)} upper, {len(lower)} lower, {len(fold)} fold pairs)"
    )


if __name__ == "__main__":
    main()
