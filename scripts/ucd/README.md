# Vendored Unicode 16.0.0 grapheme data

These files are unmodified excerpts from the Unicode Character Database
16.0.0, used by `scripts/gen_unicode_data.py` to generate the grapheme and
normalization tables in `lib/std/unicode_data.anl` and by
`tests/unicode_grapheme_smoke.py` as an independent reference.

- `GraphemeBreakProperty-16.0.0.txt`:
  https://www.unicode.org/Public/16.0.0/ucd/auxiliary/GraphemeBreakProperty.txt
- `GraphemeBreakTest-16.0.0.txt`:
  https://www.unicode.org/Public/16.0.0/ucd/auxiliary/GraphemeBreakTest.txt
- `emoji-data-16.0.0.txt`:
  https://www.unicode.org/Public/16.0.0/ucd/emoji/emoji-data.txt
- `DerivedCoreProperties-InCB-16.0.0.txt`: extracted from
  https://www.unicode.org/Public/16.0.0/ucd/DerivedCoreProperties.txt,
  retaining only the `Indic_Conjunct_Break` lines.

Unicode data files are licensed under the Unicode License v3
(https://www.unicode.org/license.txt). The generator asserts that Python's
`unicodedata.unidata_version` matches these files.
