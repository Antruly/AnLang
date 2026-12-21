#!/usr/bin/env python3
"""Generate lib/std/unicode_data.anl from Python's unicodedata module.

Source and version: Python standard library `unicodedata`
(`unicodedata.unidata_version`, currently 16.0.0 in the build environment)
plus the Unicode 16.0.0 UCD property files vendored in `scripts/ucd/`
(`GraphemeBreakProperty`, `WordBreakProperty`, `LineBreak`, `emoji-data`
Extended_Pictographic and `DerivedCoreProperties` Indic_Conjunct_Break).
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
  * Extended grapheme cluster properties (UAX #29) are derived from the
    vendored Unicode 16.0.0 UCD files and packed into one contiguous range
    table: `(start << 10) | (gcb << 6) | (incb << 4) | flags`, where gcb is
    the Grapheme_Cluster_Break class (0 Other, 1 CR, 2 LF, 3 Control,
    4 Extend, 5 ZWJ, 6 Regional_Indicator, 7 Prepend, 8 SpacingMark, 9 L,
    10 V, 11 T, 12 LV, 13 LVT), incb is Indic_Conjunct_Break (0 None,
    1 Linker, 2 Consonant, 3 Extend) and flag bit 0 is Extended_Pictographic.
  * Canonical normalization data is derived from Python `unicodedata`:
      - canonical decomposition table: sorted records of 18 hex digits
        `(source, d1, d2)` with `d2 == 0` for singleton decompositions;
        Hangul syllables are algorithmic and intentionally absent.
      - canonical combining class table: contiguous ranges of 8 hex digits
        `(start << 8) | ccc`.
      - canonical composition table: sorted `(a, b, composite)` triples of
        18 hex digits, excluding composition exclusions (verified with
        `unicodedata.normalize("NFC", a + b) == composite`).
  * Simple 1:1 case mappings use `str.upper()`, `str.lower()` and
    `str.casefold()` restricted to single-code-point results.  Multi-code-point
    full mappings (for example U+00DF -> "SS", U+0130 -> "i" + U+0307) and
    context/locale-dependent mappings are intentionally omitted from the
    simple tables.  Each simple table is sorted by source code point and
    encodes `(source << 24) | target` as 12 lowercase ASCII hex digits;
    binary search is O(log n) and never scans the table linearly.
  * Full Unicode case folding (UAX #44 / CaseFolding full status C+F) is also
    derived from `str.casefold()`: every source whose single-code-point fold is
    multi-code-point is stored in a sorted fixed-width helper table with three
    21-bit target slots (`type 2 or 3`); there are 104 entries in Unicode
    16.0.0 (for example U+00DF -> "ss", U+0130 -> "i" + U+0307).
  * Word_Break properties come from the vendored `WordBreakProperty` file plus
    `emoji-data` Extended_Pictographic and pack into contiguous ranges:
    `(start << 6) | (wb << 1) | ep` (word class 0..18, ep flag bit 0).
  * Line_Break properties come from the vendored `LineBreak` file plus
    `emoji-data` and Python general category / East_Asian_Width:
    `(start << 11) | (lb << 5) | flags` (line class 0..47; flag bit 0
    East_Asian_Width F/W/H, bit 1 Extended_Pictographic && Cn, bit 2 Pi,
    bit 3 Pf, bit 4 Mn/Mc).  Code points not listed default to XX except the
    explicit ranges in LineBreak.txt, which already include the default ID/PR
    assignments.

Run from anywhere:
  python3 scripts/gen_unicode_data.py
"""
from __future__ import annotations

import unicodedata
from pathlib import Path

UCD_VERSION = "16.0.0"
UCD_DIR = Path(__file__).resolve().parent / "ucd"

GCB_CLASSES = {
    "Other": 0,
    "CR": 1,
    "LF": 2,
    "Control": 3,
    "Extend": 4,
    "ZWJ": 5,
    "Regional_Indicator": 6,
    "Prepend": 7,
    "SpacingMark": 8,
    "L": 9,
    "V": 10,
    "T": 11,
    "LV": 12,
    "LVT": 13,
}
INCB_CLASSES = {
    "None": 0,
    "Linker": 1,
    "Consonant": 2,
    "Extend": 3,
}
WORD_BREAK_CLASSES = {
    "Other": 0,
    "CR": 1,
    "LF": 2,
    "Newline": 3,
    "Extend": 4,
    "ZWJ": 5,
    "Regional_Indicator": 6,
    "Format": 7,
    "Katakana": 8,
    "Hebrew_Letter": 9,
    "ALetter": 10,
    "Single_Quote": 11,
    "Double_Quote": 12,
    "MidNumLet": 13,
    "MidLetter": 14,
    "MidNum": 15,
    "Numeric": 16,
    "ExtendNumLet": 17,
    "WSegSpace": 18,
}
LINE_BREAK_CLASSES = {
    "BK": 0, "CM": 1, "CR": 2, "GL": 3, "LF": 4, "NL": 5, "SP": 6,
    "WJ": 7, "ZW": 8, "ZWJ": 9,
    "AI": 10, "AK": 11, "AL": 12, "AP": 13, "AS": 14, "B2": 15,
    "BA": 16, "BB": 17, "CB": 18, "CJ": 19, "CL": 20, "CP": 21,
    "EB": 22, "EM": 23, "EX": 24, "H2": 25, "H3": 26, "HL": 27,
    "HY": 28, "ID": 29, "IN": 30, "IS": 31, "JL": 32, "JT": 33,
    "JV": 34, "NS": 35, "NU": 36, "OP": 37, "PO": 38, "PR": 39,
    "QU": 40, "RI": 41, "SA": 42, "SG": 43, "SY": 44, "VF": 45,
    "VI": 46, "XX": 47,
}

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


def parse_ucd_ranges(path: Path, predicate=None) -> list[tuple[int, int, list[str]]]:
    entries: list[tuple[int, int, list[str]]] = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            parts = [part.strip() for part in line.split(";")]
            if len(parts) < 2:
                continue
            if predicate is not None and not predicate(parts):
                continue
            rng = parts[0]
            if ".." in rng:
                lo_s, hi_s = rng.split("..")
                lo, hi = int(lo_s, 16), int(hi_s, 16)
            else:
                lo = hi = int(rng, 16)
            assert 0 <= lo <= hi <= 0x10FFFF
            entries.append((lo, hi, parts[1:]))
    return entries


def build_grapheme_table() -> tuple[str, int]:
    gcb = bytearray(0x110000)
    incb = bytearray(0x110000)
    ep = bytearray(0x110000)

    for lo, hi, rest in parse_ucd_ranges(UCD_DIR / f"GraphemeBreakProperty-{UCD_VERSION}.txt"):
        value = GCB_CLASSES[rest[0]]
        gcb[lo:hi + 1] = bytes([value]) * (hi - lo + 1)

    for lo, hi, rest in parse_ucd_ranges(
        UCD_DIR / f"emoji-data-{UCD_VERSION}.txt",
        lambda parts: len(parts) > 1 and parts[1] == "Extended_Pictographic",
    ):
        ep[lo:hi + 1] = b"\x01" * (hi - lo + 1)

    for lo, hi, rest in parse_ucd_ranges(
        UCD_DIR / f"DerivedCoreProperties-InCB-{UCD_VERSION}.txt",
        lambda parts: len(parts) > 2 and parts[1] == "InCB",
    ):
        value = INCB_CLASSES[rest[1]]
        incb[lo:hi + 1] = bytes([value]) * (hi - lo + 1)

    # Spot-check representative code points from every property family.
    assert gcb[0x000D] == GCB_CLASSES["CR"]
    assert gcb[0x000A] == GCB_CLASSES["LF"]
    assert gcb[0x0000] == GCB_CLASSES["Control"]
    assert gcb[0x0308] == GCB_CLASSES["Extend"]
    assert gcb[0x200D] == GCB_CLASSES["ZWJ"]
    assert gcb[0x1F1E6] == GCB_CLASSES["Regional_Indicator"]
    assert gcb[0x0600] == GCB_CLASSES["Prepend"]
    assert gcb[0x0903] == GCB_CLASSES["SpacingMark"]
    assert gcb[0x1100] == GCB_CLASSES["L"]
    assert gcb[0x1161] == GCB_CLASSES["V"]
    assert gcb[0x11A8] == GCB_CLASSES["T"]
    assert gcb[0xAC00] == GCB_CLASSES["LV"]
    assert gcb[0xAC01] == GCB_CLASSES["LVT"]
    assert ep[0x00A9] and ep[0x1F600] and not ep[0x0041]
    assert incb[0x0915] == INCB_CLASSES["Consonant"]
    assert incb[0x094D] == INCB_CLASSES["Linker"]
    assert incb[0x1F3FB] == INCB_CLASSES["Extend"]

    def state(cp: int) -> int:
        return (gcb[cp] << 6) | (incb[cp] << 4) | ep[cp]

    records: list[str] = []
    start = 0
    last = state(0)
    for cp in range(1, 0x110000):
        cur = state(cp)
        if cur != last:
            records.append(f"{(start << 10) | last:08x}")
            start = cp
            last = cur
    records.append(f"{(start << 10) | last:08x}")
    parsed = [(int(r, 16) >> 10, int(r, 16) & 1023) for r in records]
    assert parsed[0][0] == 0
    assert all(len(r) == 8 for r in records)
    assert all(parsed[i - 1][0] < parsed[i][0] for i in range(1, len(parsed)))
    assert parsed[0][1] == (GCB_CLASSES["Control"] << 6)
    return "".join(records), len(records)


def canonical_decomposition(cp: int) -> list[int] | None:
    decomp = unicodedata.decomposition(chr(cp))
    if not decomp or decomp.startswith("<"):
        return None
    return [int(part, 16) for part in decomp.split()]


def build_decomp_table() -> tuple[str, int]:
    entries: list[tuple[int, int, int]] = []
    for cp in range(0x110000):
        if 0xAC00 <= cp <= 0xD7A3:
            continue  # Hangul syllables decompose algorithmically
        parts = canonical_decomposition(cp)
        if parts is None:
            continue
        assert len(parts) in (1, 2), (hex(cp), parts)
        d1 = parts[0]
        d2 = parts[1] if len(parts) == 2 else 0
        assert d1 != 0
        entries.append((cp, d1, d2))
    assert entries == sorted(entries)
    assert len({cp for cp, _, _ in entries}) == len(entries)
    table = "".join(f"{cp:06x}{d1:06x}{d2:06x}" for cp, d1, d2 in entries)
    assert len(table) % 18 == 0
    for idx in range(0, len(table), 18):
        src = int(table[idx:idx + 6], 16)
        d1 = int(table[idx + 6:idx + 12], 16)
        d2 = int(table[idx + 12:idx + 18], 16)
        assert d1 != 0
        if idx:
            prev = int(table[idx - 18:idx - 12], 16)
            assert prev < src
    return table, len(entries)


def build_ccc_table() -> tuple[str, int]:
    records: list[str] = []
    start = 0
    last = unicodedata.combining(chr(0))
    for cp in range(1, 0x110000):
        cur = unicodedata.combining(chr(cp))
        assert 0 <= cur < 256
        if cur != last:
            records.append(f"{(start << 8) | last:08x}")
            start = cp
            last = cur
    records.append(f"{(start << 8) | last:08x}")
    parsed = [(int(r, 16) >> 8, int(r, 16) & 255) for r in records]
    assert parsed[0][0] == 0 and parsed[0][1] == 0
    assert all(len(r) == 8 for r in records)
    assert all(parsed[i - 1][0] < parsed[i][0] for i in range(1, len(parsed)))
    return "".join(records), len(records)


def build_composition_table() -> tuple[str, int]:
    entries: list[tuple[int, int, int]] = []
    for cp in range(0x110000):
        parts = canonical_decomposition(cp)
        if parts is None or len(parts) != 2:
            continue
        a, b = parts
        if unicodedata.normalize("NFC", chr(a) + chr(b)) == chr(cp):
            entries.append((a, b, cp))
    entries.sort()
    assert entries
    assert all(
        (entries[i - 1][0], entries[i - 1][1]) < (entries[i][0], entries[i][1])
        for i in range(1, len(entries))
    )
    table = "".join(f"{a:06x}{b:06x}{cp:06x}" for a, b, cp in entries)
    assert len(table) % 18 == 0
    for idx in range(0, len(table), 18):
        a = int(table[idx:idx + 6], 16)
        b = int(table[idx + 6:idx + 12], 16)
        cp = int(table[idx + 12:idx + 18], 16)
        assert unicodedata.normalize("NFC", chr(a) + chr(b)) == chr(cp)
    return table, len(entries)


def build_word_table() -> tuple[str, int]:
    wb = bytearray(0x110000)
    ep = bytearray(0x110000)
    for lo, hi, rest in parse_ucd_ranges(UCD_DIR / f"WordBreakProperty-{UCD_VERSION}.txt"):
        value = WORD_BREAK_CLASSES[rest[0]]
        wb[lo:hi + 1] = bytes([value]) * (hi - lo + 1)
    for lo, hi, rest in parse_ucd_ranges(
        UCD_DIR / f"emoji-data-{UCD_VERSION}.txt",
        lambda parts: len(parts) > 1 and parts[1] == "Extended_Pictographic",
    ):
        ep[lo:hi + 1] = b"\x01" * (hi - lo + 1)
    # Spot-check representative code points from every Word_Break family.
    assert wb[0x000D] == WORD_BREAK_CLASSES["CR"]
    assert wb[0x000A] == WORD_BREAK_CLASSES["LF"]
    assert wb[0x000B] == WORD_BREAK_CLASSES["Newline"]
    assert wb[0x0308] == WORD_BREAK_CLASSES["Extend"]
    assert wb[0x200D] == WORD_BREAK_CLASSES["ZWJ"]
    assert wb[0x1F1E6] == WORD_BREAK_CLASSES["Regional_Indicator"]
    assert wb[0x00AD] == WORD_BREAK_CLASSES["Format"]
    assert wb[0x3031] == WORD_BREAK_CLASSES["Katakana"]
    assert wb[0x05D0] == WORD_BREAK_CLASSES["Hebrew_Letter"]
    assert wb[0x0041] == WORD_BREAK_CLASSES["ALetter"]
    assert wb[0x0027] == WORD_BREAK_CLASSES["Single_Quote"]
    assert wb[0x0022] == WORD_BREAK_CLASSES["Double_Quote"]
    assert wb[0x002E] == WORD_BREAK_CLASSES["MidNumLet"]
    assert wb[0x003A] == WORD_BREAK_CLASSES["MidLetter"]
    assert wb[0x002C] == WORD_BREAK_CLASSES["MidNum"]
    assert wb[0x0030] == WORD_BREAK_CLASSES["Numeric"]
    assert wb[0x005F] == WORD_BREAK_CLASSES["ExtendNumLet"]
    assert wb[0x0020] == WORD_BREAK_CLASSES["WSegSpace"]
    assert ep[0x231A] and ep[0x1F600] and not ep[0x0041]

    def state(cp: int) -> int:
        return (wb[cp] << 1) | ep[cp]

    records: list[str] = []
    start = 0
    last = state(0)
    for cp in range(1, 0x110000):
        cur = state(cp)
        if cur != last:
            records.append(f"{(start << 6) | last:08x}")
            start = cp
            last = cur
    records.append(f"{(start << 6) | last:08x}")
    parsed = [(int(r, 16) >> 6, int(r, 16) & 63) for r in records]
    assert parsed[0][0] == 0
    assert all(len(r) == 8 for r in records)
    assert all(parsed[i - 1][0] < parsed[i][0] for i in range(1, len(parsed)))
    assert parsed[0][1] == (WORD_BREAK_CLASSES["Other"] << 1)
    return "".join(records), len(records)


def build_line_table() -> tuple[str, int]:
    lb = bytearray([LINE_BREAK_CLASSES["XX"]]) * 0x110000
    ep = bytearray(0x110000)
    for lo, hi, rest in parse_ucd_ranges(UCD_DIR / f"LineBreak-{UCD_VERSION}.txt"):
        value = LINE_BREAK_CLASSES[rest[0]]
        lb[lo:hi + 1] = bytes([value]) * (hi - lo + 1)
    for lo, hi, rest in parse_ucd_ranges(
        UCD_DIR / f"emoji-data-{UCD_VERSION}.txt",
        lambda parts: len(parts) > 1 and parts[1] == "Extended_Pictographic",
    ):
        ep[lo:hi + 1] = b"\x01" * (hi - lo + 1)
    assert lb[0x000A] == LINE_BREAK_CLASSES["LF"]
    assert lb[0x000D] == LINE_BREAK_CLASSES["CR"]
    assert lb[0x0020] == LINE_BREAK_CLASSES["SP"]
    assert lb[0x0041] == LINE_BREAK_CLASSES["AL"]
    assert lb[0x3000] == LINE_BREAK_CLASSES["BA"]
    assert lb[0x4E00] == LINE_BREAK_CLASSES["ID"]
    assert lb[0x0308] == LINE_BREAK_CLASSES["CM"]
    assert lb[0x200D] == LINE_BREAK_CLASSES["ZWJ"]
    assert lb[0x0E31] == LINE_BREAK_CLASSES["SA"]  # Thai MAI HAN-AKAT (Mn)
    assert lb[0x102B] == LINE_BREAK_CLASSES["SA"]  # Myanmar VOWEL SIGN TALL AA (Mc)
    assert lb[0x0E01] == LINE_BREAK_CLASSES["SA"]  # Thai character KO KAI (Lo)
    assert lb[0x1F600] == LINE_BREAK_CLASSES["ID"]

    def state(cp: int) -> int:
        ch = chr(cp)
        cat = unicodedata.category(ch)
        flags = 0
        if unicodedata.east_asian_width(ch) in ("F", "W", "H"):
            flags |= 1
        if ep[cp] and cat == "Cn":
            flags |= 2
        if cat == "Pi":
            flags |= 4
        if cat == "Pf":
            flags |= 8
        if cat in ("Mn", "Mc"):
            flags |= 16
        return (lb[cp] << 5) | flags

    assert state(0x4E00) & 1 and not (state(0x0041) & 1)
    assert state(0x00AB) & 4 and state(0x00BB) & 8
    assert state(0x093E) & 16
    assert state(0x1F600) & 2 == 0  # assigned emoji, not Cn
    records: list[str] = []
    start = 0
    last = state(0)
    for cp in range(1, 0x110000):
        cur = state(cp)
        if cur != last:
            records.append(f"{(start << 11) | last:08x}")
            start = cp
            last = cur
    records.append(f"{(start << 11) | last:08x}")
    parsed = [(int(r, 16) >> 11, int(r, 16) & 2047) for r in records]
    assert parsed[0][0] == 0
    assert all(len(r) == 8 for r in records)
    assert all(parsed[i - 1][0] < parsed[i][0] for i in range(1, len(parsed)))
    # Ensure record packing never overflows 32-bit fixed width.
    assert all(int(r, 16) < (1 << 32) for r in records)
    return "".join(records), len(records)


def build_fold_full_table() -> tuple[str, int]:
    entries: list[tuple[int, int, int, int]] = []
    for cp in range(0x110000):
        mapped = chr(cp).casefold()
        if len(mapped) == 1:
            continue
        assert len(mapped) in (2, 3), (hex(cp), mapped)
        cps = [ord(c) for c in mapped]
        while len(cps) < 3:
            cps.append(0)
        assert cps[0] != 0
        entries.append((cp, cps[0], cps[1], cps[2]))
    assert len(entries) == 104, len(entries)
    assert [e[0] for e in entries] == sorted(e[0] for e in entries)
    by_cp = {e[0]: e[1:] for e in entries}
    assert by_cp[0x00DF] == (0x0073, 0x0073, 0)
    assert by_cp[0x0130] == (0x0069, 0x0307, 0)
    assert by_cp[0x1E9E] == (0x0073, 0x0073, 0)
    assert by_cp[0xFB03] == (0x0066, 0x0066, 0x0069)
    assert by_cp[0x0390] == (0x03B9, 0x0308, 0x0301)
    table = "".join(f"{cp:06x}{d1:06x}{d2:06x}{d3:06x}" for cp, d1, d2, d3 in entries)
    assert len(table) == len(entries) * 24
    for idx in range(0, len(table), 24):
        src = int(table[idx:idx + 6], 16)
        if idx:
            prev = int(table[idx - 24:idx - 18], 16)
            assert prev < src
    return table, len(entries)


def template(version: str, props_tbl: str, upper_tbl: str,
             lower_tbl: str, fold_tbl: str, grapheme_tbl: str,
             decomp_tbl: str, ccc_tbl: str, compose_tbl: str,
             word_tbl: str, line_tbl: str, fold_full_tbl: str) -> str:
    return f'''(anl 1
  (module std.unicode_data)

  ; Generated by scripts/gen_unicode_data.py. Do not edit by hand.
  ; Source: Python unicodedata {version} (Unicode {version}) and vendored
  ;   Unicode {version} UCD grapheme/word/line data under scripts/ucd/.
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
  ; Grapheme table: sorted contiguous ranges, 8 ASCII hex chars per record:
  ;   (start << 10) | (gcb << 6) | (incb << 4) | flags
  ; Grapheme_Cluster_Break codes: 0 Other, 1 CR, 2 LF, 3 Control, 4 Extend,
  ;   5 ZWJ, 6 Regional_Indicator, 7 Prepend, 8 SpacingMark, 9 L, 10 V,
  ;   11 T, 12 LV, 13 LVT.
  ; Indic_Conjunct_Break codes: 0 None, 1 Linker, 2 Consonant, 3 Extend.
  ; Grapheme flags: 1 Extended_Pictographic.
  ; Canonical decomposition table: sorted 18-hex-char records
  ;   (source, d1, d2); d2 == 0 for singleton decompositions; Hangul
  ;   syllables are algorithmic and absent.
  ; Combining class table: sorted contiguous ranges, 8 hex chars per record:
  ;   (start << 8) | ccc.
  ; Composition table: sorted 18-hex-char triples (a, b, composite).
  ; Full case-folding table: sorted 24-hex-char records
  ;   (source, d1, d2, d3), d2/d3 == 0 when shorter; only multi-codepoint
  ;   full folds (CaseFolding status C+F beyond simple 1:1) are stored.
  ; Word table: sorted contiguous ranges, 8 ASCII hex chars per record:
  ;   (start << 6) | (wb << 1) | ep
  ; Word_Break codes: 0 Other, 1 CR, 2 LF, 3 Newline, 4 Extend, 5 ZWJ,
  ;   6 Regional_Indicator, 7 Format, 8 Katakana, 9 Hebrew_Letter,
  ;   10 ALetter, 11 Single_Quote, 12 Double_Quote, 13 MidNumLet,
  ;   14 MidLetter, 15 MidNum, 16 Numeric, 17 ExtendNumLet, 18 WSegSpace.
  ; Word flags: bit 0 Extended_Pictographic.
  ; Line table: sorted contiguous ranges, 8 ASCII hex chars per record:
  ;   (start << 11) | (lb << 5) | flags
  ; Line_Break codes: 0 BK, 1 CM, 2 CR, 3 GL, 4 LF, 5 NL, 6 SP, 7 WJ,
  ;   8 ZW, 9 ZWJ, 10 AI, 11 AK, 12 AL, 13 AP, 14 AS, 15 B2, 16 BA,
  ;   17 BB, 18 CB, 19 CJ, 20 CL, 21 CP, 22 EB, 23 EM, 24 EX, 25 H2,
  ;   26 H3, 27 HL, 28 HY, 29 ID, 30 IN, 31 IS, 32 JL, 33 JT, 34 JV,
  ;   35 NS, 36 NU, 37 OP, 38 PO, 39 PR, 40 QU, 41 RI, 42 SA, 43 SG,
  ;   44 SY, 45 VF, 46 VI, 47 XX.
  ; Line flags: 1 East_Asian_Width F/W/H, 2 Extended_Pictographic && Cn,
  ;   4 General_Category Pi, 8 Pf, 16 Mn/Mc.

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

  (fn grapheme_table
    (private)
    (doc "generated sorted grapheme break property range table string")
    (params) (ret string) (effects)
    (return "{grapheme_tbl}"))

  (fn fold_full_table
    (private)
    (doc "generated sorted multi-codepoint full case-folding table string")
    (params) (ret string) (effects)
    (return "{fold_full_tbl}"))

  (fn word_table
    (private)
    (doc "generated sorted word break property range table string")
    (params) (ret string) (effects)
    (return "{word_tbl}"))

  (fn line_table
    (private)
    (doc "generated sorted line break property range table string")
    (params) (ret string) (effects)
    (return "{line_tbl}"))

  (fn decomp_table
    (private)
    (doc "generated sorted canonical decomposition table string")
    (params) (ret string) (effects)
    (return "{decomp_tbl}"))

  (fn ccc_table
    (private)
    (doc "generated sorted canonical combining class range table string")
    (params) (ret string) (effects)
    (return "{ccc_tbl}"))

  (fn compose_table
    (private)
    (doc "generated sorted canonical composition table string")
    (params) (ret string) (effects)
    (return "{compose_tbl}"))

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

  (fn range_lookup_u32
    (private)
    (doc "binary search sorted 8-hex range table (start << shift) | payload")
    (params (t string) (cp u32) (shift u32) (mask u32)) (ret u32) (effects)
    (let lo (const u64 0))
    (let hi (shr (str.len t) (const u64 3)))
    (let mid (const u64 0))
    (let off (const u64 0))
    (let rec (const u32 0))
    (while (lt lo hi) (do
      (set mid (shr (add lo hi) (const u64 1)))
      (set off (shl mid (const u64 3)))
      (set rec (call hex8 t off))
      (if (le (shr rec shift) cp)
        (do (set lo (add mid (const u64 1))))
        (do (set hi mid)))))
    (set off (shl (sub lo (const u64 1)) (const u64 3)))
    (return (band (call hex8 t off) mask)))

  (fn property_record
    (doc "packed (category << 5) | property flags for cp; 0 (Cn) outside Unicode range")
    (params (cp u32)) (ret u32) (effects)
    (if (gt cp (const u32 1114111)) (do (return (const u32 0))) (do))
    (return (call range_lookup_u32 (call props_table) cp (const u32 10) (const u32 1023))))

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

  (fn fold_full_packed
    (doc "packed multi-codepoint full case-fold for cp: d1 | (d2 << 21) | (d3 << 42), 0 when only simple 1:1 folding applies; out of range returns 0")
    (params (cp u32)) (ret u64) (effects)
    (if (gt cp (const u32 1114111)) (do (return (const u64 0))) (do))
    (let t (call fold_full_table))
    (let total (match (div (str.len t) (const u64 24))
                 (ok v) v
                 (err) (const u64 0)))
    (let lo (const u64 0))
    (let hi total)
    (let mid (const u64 0))
    (let off (const u64 0))
    (let key (const u32 0))
    (let d1 (const u32 0))
    (let d2 (const u32 0))
    (let d3 (const u32 0))
    (while (lt lo hi) (do
      (set mid (shr (add lo hi) (const u64 1)))
      (set off (mul mid (const u64 24)))
      (set key (call hex6 t off))
      (if (lt key cp)
        (do (set lo (add mid (const u64 1))))
        (do
          (if (gt key cp)
            (do (set hi mid))
            (do
              (set d1 (call hex6 t (add off (const u64 6))))
              (set d2 (call hex6 t (add off (const u64 12))))
              (set d3 (call hex6 t (add off (const u64 18))))
              (return (bor (cast wrap u64 d1)
                        (bor (shl (cast wrap u64 d2) (const u64 21))
                             (shl (cast wrap u64 d3) (const u64 42)))))))))))
    (return (const u64 0)))

  (fn word_props
    (doc "packed word break properties for cp: (wb << 1) | flags (bit 0 Extended_Pictographic); out of range returns 0")
    (params (cp u32)) (ret u32) (effects)
    (if (gt cp (const u32 1114111)) (do (return (const u32 0))) (do))
    (return (call range_lookup_u32 (call word_table) cp (const u32 6) (const u32 63))))

  (fn line_props
    (doc "packed line break properties for cp: (lb << 5) | flags (1 East_Asian_Width F/W/H, 2 Extended_Pictographic && Cn, 4 Pi, 8 Pf, 16 Mn/Mc); out of range returns XX (47 << 5)")
    (params (cp u32)) (ret u32) (effects)
    (if (gt cp (const u32 1114111)) (do (return (const u32 {LINE_BREAK_CLASSES["XX"] << 5}))) (do))
    (return (call range_lookup_u32 (call line_table) cp (const u32 11) (const u32 2047))))

  (fn grapheme_props
    (doc "packed grapheme properties for cp: (gcb << 6) | (incb << 4) | flags (bit 0 Extended_Pictographic); out of range returns 0")
    (params (cp u32)) (ret u32) (effects)
    (if (gt cp (const u32 1114111)) (do (return (const u32 0))) (do))
    (return (call range_lookup_u32 (call grapheme_table) cp (const u32 10) (const u32 1023))))

  (fn decomp_packed
    (doc "packed canonical decomposition for cp: d1 | (d2 << 21), 0 when none; singleton has d2 == 0; Hangul is algorithmic and absent")
    (params (cp u32)) (ret u64) (effects)
    (if (gt cp (const u32 1114111)) (do (return (const u64 0))) (do))
    (let t (call decomp_table))
    (let total (match (div (str.len t) (const u64 18))
                 (ok v) v
                 (err) (const u64 0)))
    (let lo (const u64 0))
    (let hi total)
    (let mid (const u64 0))
    (let off (const u64 0))
    (let key (const u32 0))
    (let d1 (const u32 0))
    (let d2 (const u32 0))
    (while (lt lo hi) (do
      (set mid (shr (add lo hi) (const u64 1)))
      (set off (mul mid (const u64 18)))
      (set key (call hex6 t off))
      (if (lt key cp)
        (do (set lo (add mid (const u64 1))))
        (do
          (if (gt key cp)
            (do (set hi mid))
            (do
              (set d1 (call hex6 t (add off (const u64 6))))
              (set d2 (call hex6 t (add off (const u64 12))))
              (return (bor (cast wrap u64 d1)
                           (shl (cast wrap u64 d2) (const u64 21))))))))))
    (return (const u64 0)))

  (fn combining_class
    (doc "canonical combining class 0..255 for cp (0 for starters/out of range)")
    (params (cp u32)) (ret u32) (effects)
    (if (gt cp (const u32 1114111)) (do (return (const u32 0))) (do))
    (return (call range_lookup_u32 (call ccc_table) cp (const u32 8) (const u32 255))))

  (fn compose_pair
    (doc "canonical composition of pair (a, b) from table, or 0 when none; Hangul is algorithmic and absent")
    (params (a u32) (b u32)) (ret u32) (effects)
    (let t (call compose_table))
    (let total (match (div (str.len t) (const u64 18))
                 (ok v) v
                 (err) (const u64 0)))
    (let lo (const u64 0))
    (let hi total)
    (let mid (const u64 0))
    (let off (const u64 0))
    (let ka (const u32 0))
    (let kb (const u32 0))
    (while (lt lo hi) (do
      (set mid (shr (add lo hi) (const u64 1)))
      (set off (mul mid (const u64 18)))
      (set ka (call hex6 t off))
      (set kb (call hex6 t (add off (const u64 6))))
      (if (or (lt ka a) (and (eq ka a) (lt kb b)))
        (do (set lo (add mid (const u64 1))))
        (do
          (if (or (gt ka a) (and (eq ka a) (gt kb b)))
            (do (set hi mid))
            (do (return (call hex6 t (add off (const u64 12))))))))))
    (return (const u32 0)))
)
'''


def main() -> None:
    version = unicodedata.unidata_version
    if version != UCD_VERSION:
        raise SystemExit(
            f"Python unicodedata is Unicode {version}, but vendored UCD files "
            f"are Unicode {UCD_VERSION}; update scripts/ucd/ together with Python"
        )
    props_tbl = build_property_table()
    upper = simple_mapping(str.upper)
    lower = simple_mapping(str.lower)
    fold = simple_mapping(str.casefold)
    grapheme_tbl, grapheme_ranges = build_grapheme_table()
    decomp_tbl, decomp_count = build_decomp_table()
    ccc_tbl, ccc_ranges = build_ccc_table()
    compose_tbl, compose_count = build_composition_table()
    word_tbl, word_ranges = build_word_table()
    line_tbl, line_ranges = build_line_table()
    fold_full_tbl, fold_full_count = build_fold_full_table()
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
    assert len(decomp_tbl) == decomp_count * 18
    assert len(compose_tbl) == compose_count * 18
    assert len(fold_full_tbl) == fold_full_count * 24

    out = Path(__file__).resolve().parents[1] / "lib" / "std" / "unicode_data.anl"
    out.write_text(
        template(version, props_tbl, encode_case_table(upper),
                 encode_case_table(lower), encode_case_table(fold),
                 grapheme_tbl, decomp_tbl, ccc_tbl, compose_tbl,
                 word_tbl, line_tbl, fold_full_tbl),
        encoding="utf-8",
    )
    print(
        f"wrote {out} (Unicode {version}, "
        f"{len(props_tbl) // 8} property ranges, "
        f"{len(upper)} upper, {len(lower)} lower, {len(fold)} fold pairs, "
        f"{grapheme_ranges} grapheme ranges, "
        f"{decomp_count} canonical decompositions, "
        f"{ccc_ranges} ccc ranges, {compose_count} compositions, "
        f"{fold_full_count} full fold entries, "
        f"{word_ranges} word ranges, {line_ranges} line ranges)"
    )


if __name__ == "__main__":
    main()
