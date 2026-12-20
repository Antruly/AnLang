# Third-party notices

The contents of this repository (language design documents, examples and the
standard library under `lib/std/`) are licensed under the [MIT License](LICENSE).
Nothing here relicenses third-party components.

## Vendored components

| Component | Location | Licence | Author | Source |
| --- | --- | --- | --- | --- |
| anjson (JSON DOM/validator/writer) | `lib/vendor/anjson/anjson.anl` | MIT | Antruly | [Antruly/anjson](https://github.com/Antruly/anjson) |
| anhttp1 (HTTP/1.1 parser and chunked decoder) | `lib/vendor/anhttp1/` | MIT | Antruly | [Antruly/anhttp1](https://github.com/Antruly/anhttp1) |
| anhttp2 (HTTP/2 frames, HPACK and connection) | `lib/vendor/anhttp2/` | MIT | Antruly | [Antruly/anhttp2](https://github.com/Antruly/anhttp2) |

anjson is maintained as a standalone repository. The standard library vendors
`src/anjson.anl` (with a file-header commit marker) and re-exports it through
`lib/std/json.anl` as the `std.json` module. Sync the vendored copy with
`scripts/vendor_anjson.sh`. Other standard-library modules are written in
AnLang and call runtime providers implemented in
[Antruly/AnLangCode](https://github.com/Antruly/AnLangCode).

`std.http1` and `std.http2` are thin adapters over the vendored copies of
`Antruly/anhttp1/src/*.anl` and `Antruly/anhttp2/src/*.anl` (with per-file
commit markers; `lib/vendor/anhttp1/bit.anl` forwards to `std.bit` for the
upstream `sha256.anl` import). Sync them with `scripts/vendor_anhttp1.sh` and
`scripts/vendor_anhttp2.sh`; regenerate the adapters with
`scripts/gen_std_adapter.py`.

## System libraries used through the runtime

These are not distributed by this repository. Provider adapters in AnLangCode
link or load the system copy on the machine that builds or runs a program, and
their licences attach to your binary and your distribution:

| Library | Used by (through AnLangCode runtime) | Typical licence |
| --- | --- | --- |
| zlib | `std.zlib`, JSON compression helpers | zlib licence |
| OpenSSL (libcrypto / libssl) | optional `crypto` / `tls` provider via `dlopen` | Apache-2.0 |
| mbedTLS | optional built-in crypto provider primitives (vendored in AnLangCode) | Dual Apache-2.0 OR GPL-2.0-or-later |
| libc, libm, libdl | every native build | glibc / musl / BSD |

See AnLangCode's
[THIRD_PARTY_NOTICES.md](https://github.com/Antruly/AnLangCode/blob/main/THIRD_PARTY_NOTICES.md)
for the authoritative inventory of vendored components and tooling.

## External toolchains

The compiler invokes `clang`/LLVM, GNU Make and Python 3 for builds, tests and
tooling. Those tools remain under their respective licences.
