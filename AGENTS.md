# AGENTS.md

Guidance for AI agents working in this repository. Humans should read
[CONTRIBUTING.md](CONTRIBUTING.md) and [docs/STDLIB_DESIGN.md](docs/STDLIB_DESIGN.md).

## What this repository is

This repository holds the AnLang language design documents and the standard
library (`lib/std/*.anl`). The compiler toolchain lives in
[Antruly/AnLangCode](https://github.com/Antruly/AnLangCode) and consumes this
repository as its `anlang` submodule.

`lib/std/json.anl` is a thin adapter over `lib/vendor/anjson/anjson.anl`, the
vendored copy of the standalone [Antruly/anjson](https://github.com/Antruly/anjson)
implementation (`src/anjson.anl`). Sync the vendored file with
`scripts/vendor_anjson.sh` instead of editing it by hand; the adapter keeps the
original `std.json` exported names, signatures and effects.

`lib/std/http1.anl`, `lib/std/http2.anl`, `lib/std/http3.anl` and
`lib/std/grpc.anl` are thin adapters over the vendored copies of the standalone
Antruly/anhttp1, Antruly/anhttp2, Antruly/anhttp3 and Antruly/angrpc repositories
under `lib/vendor/anhttp1/`, `lib/vendor/anhttp2/`, `lib/vendor/anhttp3/` and
`lib/vendor/angrpc/`. Sync them with `scripts/vendor_anhttp1.sh`,
`scripts/vendor_anhttp2.sh`, `scripts/vendor_anhttp3.sh` and
`scripts/vendor_angrpc.sh`, then regenerate the adapters with
`scripts/gen_std_adapter.py`; do not edit the adapters by hand.

## Rules

- Standard-library functions are safe AnLang: no raw pointers, bounded inputs,
  explicit result/fallback semantics, replaceable providers.
- A new module or function must be added together with tests, a
  `docs/STDLIB.md` entry (and design doc when the contract changes), and a
  passing `make sync-test` in AnLangCode.
- Validate changes by building AnLangCode against this repository's `lib/std`.
- Never claim a validation ran if it did not. Paste commands and observed
  results; say `not verified` when a check was skipped.
- Conventional commit subjects; no assistant or tool names in commits, PRs, or
  docs; agents do not tick PR **Author readiness** declarations or push to `main`
  without the maintainer's explicit instruction.
- Language-level syntax, validator, and Core IR proposals need a design
  discussion before implementation.
