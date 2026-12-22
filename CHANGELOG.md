# Changelog

All notable changes to AnLang language design and the standard library are
documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project follows
semantic versioning; while pre-1.0, releases increment the minor version.
Entries are generated from conventional commit subjects.

## [Unreleased]

## [0.2.0] - 2026-12-23

### Changed

- AnLang CI stdlib job now also runs `make sanitize` (ASan + UBSan) after the
  functional and stdlib tests so sanitizer coverage is available once the
  workflow change is picked up on main; the AnLang sparse docs links in
  `docs/STDLIB.md` resolve in both the standalone repository and the compiler
  checkout.
- Vendored additional official Unicode 16.0.0 reference data
  (`UnicodeData-16.0.0.txt`, `EastAsianWidth-16.0.0.txt`,
  `CompositionExclusions-16.0.0.txt`) under `scripts/ucd/` so compiler
  Unicode normalization/case/line-break tests derive UCD 16.0.0 expectations
  without depending on the host Python `unicodedata` version. Fixed
  `docs/STDLIB.md` links to compiler-only documents (`RAW_MEMORY.md`,
  `CONFORMANCE.md`, `ASYNC_ANIO_MIGRATION.md`, `WINDOWS.md`) to use absolute
  AnLangCode GitHub URLs so the AnLang docs link check resolves in both
  repositories.
- `docs/STDLIB.md` now records that the stage 4 generic/blanket trait impl
  slice is implemented in the compiler (`make traits-generic-test`); standard
  library modules remain explicitly monomorphized and unchanged.

- Added a canonical `VERSION` file (`0.1.0`) so the standard-library version is
  machine-checkable and kept in sync with the compiler version and this
  changelog by the release-readiness gate.

- Re-synced `lib/vendor/anio/` from Antruly/anio `ecb4328` to `245d051`
  (`245d051d9cfdcda94a82030f5b97c9eafc9cfee7`) with all five source modules
  (`anio.anl`, `anio_tcp.anl`, `anio_udp.anl`, `anio_pipe.anl`,
  `anio_op_tcp.anl`) and regenerated the adapters; `std.anio` now exposes
  the op model (`op_*`, `completion_*`, `clear_completions`, `err_timeout`).
- Re-synced `lib/vendor/anhttp1/` to Antruly/anhttp1 `bf7e02891e86` (Step 2
  7/7); exported API is unchanged, so `lib/std/http1.anl` was not regenerated.
- `scripts/gen_std_adapter.py` preserves raw bytes in vendor string literals by
  writing adapters as latin-1 and can emit `--markdown` summaries for any
  selected library.
- `std.json` implementation moved to the vendored copy of the standalone
  [Antruly/anjson](https://github.com/Antruly/anjson) repository at
  `lib/vendor/anjson/anjson.anl` (synced by `scripts/vendor_anjson.sh`);
  `lib/std/json.anl` is now a thin forwarding adapter that preserves all exported
  names, signatures and effects.

### Added

- `std.anio_tcp`, `std.anio_udp`, `std.anio_pipe` and `std.anio_op_tcp`
  thin adapters plus an expanded `std.anio` adapter over the vendored
  [Antruly/anio](https://github.com/Antruly/anio) snapshot (`lib/vendor/anio/`,
  all five source modules at `245d051`). `scripts/vendor_anio.sh` syncs the
  five modules with per-file commit headers and deterministically regenerates
  the five adapters from the public vendor functions; tests:
  `anio-adapter-test` and `anio-revendor-test`.
- `std.http1` and `std.http2` standard-library modules as thin adapters over the
  vendored [Antruly/anhttp1](https://github.com/Antruly/anhttp1)
  (`lib/vendor/anhttp1/`, `5d8accb12bf9`) and
  [Antruly/anhttp2](https://github.com/Antruly/anhttp2)
  (`lib/vendor/anhttp2/`, `1859dd0536f7`) implementations. Sync with
  `scripts/vendor_anhttp1.sh` / `scripts/vendor_anhttp2.sh`; regenerate the
  adapters with `scripts/gen_std_adapter.py` (re-exports all non-`main`
  functions/types with original names, signatures and effects).
- `std.http3` and `std.grpc` standard-library modules as thin adapters over the
  vendored [Antruly/anhttp3](https://github.com/Antruly/anhttp3)
  (`lib/vendor/anhttp3/`, `86c0cf9057ad`; 372 functions / 13 types) and
  [Antruly/angrpc](https://github.com/Antruly/angrpc)
  (`lib/vendor/angrpc/`, `b0c1a3108a7e`; 473 functions / 14 types)
  implementations. Sync with `scripts/vendor_anhttp3.sh` and
  `scripts/vendor_angrpc.sh`; regenerate with `scripts/gen_std_adapter.py`
  (`--lib` selects libraries, `--markdown` emits the API summary). The angrpc
  vendored tree keeps `zlib.anl` / `utf8.anl` compatibility shims forwarding to
  `std.zlib` / `std.utf8`, mirroring `anhttp1/bit.anl`.
- Standard-library module count is now 44.
- Official static website in `website/` published to GitHub Pages (`https://antruly.github.io/AnLang/`), with 3D code carousel, AI-led neural field animation, bilingual toggle and same-conditions benchmark charts.

## [0.1.0] - 2026-12-20

Initial public source release of the language design and standard library.

### Added

- Language design documents: naming, source format, Core IR text and overview,
  memory and ownership, backends/providers, AI tooling, standard-library design.
- 31 standard-library modules under `lib/std/`: core (`io`, `fmt`, `string`,
  `strbuf`, `array`, `vec`, `math`, `bit`, `testing`), systems (`fs`, `path`,
  `process`, `args`, `env`, `time`, `random`, `errno`), data (`json`, `map`,
  `set`, `hash`, `codec`, `utf8`), security (`crypto`, `tls`), networking and
  concurrency (`net`, `async`, `coro`), provider selection (`backend`), and
  compression helpers.
- Example programs covering `hello`, `stdlib` coverage and `advanced` scenarios.
- Replaceable provider selection through `ANLANG_<PROVIDER>_BACKEND` and
  `.anlang/backends.conf`.
