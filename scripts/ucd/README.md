# Vendored Unicode 16.0.0 data

These files are unmodified excerpts from the Unicode Character Database
16.0.0, used by `scripts/gen_unicode_data.py` to generate the property, case,
grapheme, word, line and normalization tables in `lib/std/unicode_data.anl`
and by `tests/unicode_grapheme_smoke.py` and
`tests/unicode_wordbreak_smoke.py` as independent references.

- `GraphemeBreakProperty-16.0.0.txt`:
  https://www.unicode.org/Public/16.0.0/ucd/auxiliary/GraphemeBreakProperty.txt
- `GraphemeBreakTest-16.0.0.txt`:
  https://www.unicode.org/Public/16.0.0/ucd/auxiliary/GraphemeBreakTest.txt
- `WordBreakProperty-16.0.0.txt`:
  https://www.unicode.org/Public/16.0.0/ucd/auxiliary/WordBreakProperty.txt
- `WordBreakTest-16.0.0.txt`:
  https://www.unicode.org/Public/16.0.0/ucd/auxiliary/WordBreakTest.txt
- `LineBreak-16.0.0.txt`:
  https://www.unicode.org/Public/16.0.0/ucd/LineBreak.txt
- `LineBreakTest-16.0.0.txt`:
  https://www.unicode.org/Public/16.0.0/ucd/auxiliary/LineBreakTest.txt
- `CaseFolding-16.0.0.txt`:
  https://www.unicode.org/Public/16.0.0/ucd/CaseFolding.txt
- `emoji-data-16.0.0.txt`:
  https://www.unicode.org/Public/16.0.0/ucd/emoji/emoji-data.txt
- `DerivedCoreProperties-InCB-16.0.0.txt`: extracted from
  https://www.unicode.org/Public/16.0.0/ucd/DerivedCoreProperties.txt,
  retaining only the `Indic_Conjunct_Break` lines.

Unicode data files are licensed under the Unicode License v3
(https://www.unicode.org/license.txt). The generator asserts that Python's
`unicodedata.unidata_version` matches these files.
