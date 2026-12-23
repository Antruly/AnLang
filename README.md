<div align="center">

<p>
  <img src="docs/assets/anlang-logo.svg" alt="AnLang" width="88">
</p>

**English** · [简体中文](README.zh-CN.md) · [Website](https://antruly.github.io/AnLang/) · [Compiler](https://antruly.github.io/AnLangCode/) · [Standard library](lib/std)

# AnLang: Agent-Native Language

### A systems language designed for AI agents to write, verify and maintain — with explicit types, effects and memory safety.

**Same systems-level performance as C, compile speed ahead of C++/Rust, safe wrappers over C libraries, and a standard library built to be replaced.**

[![MIT license](https://img.shields.io/badge/license-MIT-f4c430?style=flat-square)](LICENSE)
[![Website](https://img.shields.io/badge/website-live-22d3ee?style=flat-square)](https://antruly.github.io/AnLang/)
[![CI](https://github.com/Antruly/AnLang/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Antruly/AnLang/actions/workflows/ci.yml)
[![Standard library](https://img.shields.io/badge/stdlib-69%20modules-1f6feb?style=flat-square)](#standard-library-highlights)
[![Backend](https://img.shields.io/badge/backend-LLVM%20via%20clang-5c4ee5?style=flat-square)](https://github.com/Antruly/AnLangCode)
[![Status](https://img.shields.io/badge/status-pre--1.0%20%C2%B7%20in%20development-orange?style=flat-square)](#current-status)

[Overview](#overview) · [Naming and layout](#naming-and-layout) · [Standard library](#standard-library-highlights) · [Language documentation](#language-documentation) · [Current status](#current-status) · [Contributing](#contributing)

</div>

> [!IMPORTANT]
> AnLang's language design and standard library are developed in
> [Antruly/AnLang](https://github.com/Antruly/AnLang); the compiler, validator,
> LLVM backend, debugger and editor integration live in
> [Antruly/AnLangCode](https://github.com/Antruly/AnLangCode), which consumes
> this repository as its `anlang` submodule. A similar repository name or a
> copied README does not establish that a download is official.

![AnLang banner](docs/assets/banner.svg)

---

**AnLang (Agent-Native Language)** is a systems language designed for
agent-native programs. Tool calls, permissions, memory, collaboration,
deterministic execution and replayable execution are intended to be language
concepts rather than external framework add-ons, while the implemented core
today is a small, uniform S-expression language with explicit types, effects,
ownership and an `unsafe` boundary that compiles through LLVM.

This repository contains the **language design, specification documents and the
standard library** (`lib/std/*.anl`, 69 modules). The compiler implementation —
`anlangc`, the validator, reference interpreter, LLVM backend, runtime providers,
MCP server and VS Code extension — lives in
[AnLangCode](https://github.com/Antruly/AnLangCode).

## Overview

Why AnLang exists:

- **AI-first syntax.** One canonical S-expression form for every construct, with
  every type, effect and `unsafe` marker written out. There is no ambiguity to
  guess at, and a change of a few thousand lines costs an agent little more than
  reading the types.
- **Systems-level properties.** Static ownership/borrow/region and effect
  validation, no GC in native builds, LLVM-compiled binaries, and FFI to C
  libraries through explicit `unsafe` wrappers.
- **Safe wrappers over C.** The standard library wraps zlib, OpenSSL/mbedTLS
  crypto, TLS, JSON, regex, networking, async and coroutines as safe AnLang
  modules with explicit results, bounded inputs and no raw pointers.
- **Replaceable providers.** Modules select a backend through
  `ANLANG_<PROVIDER>_BACKEND` or `.anlang/backends.conf`, so a module can be
  reimplemented in AnLang without changing its callers.
- **Honest scope.** The language is pre-1.0 and under active development; the
  compiler repository keeps a "Gaps vs other languages" section rather than
  claiming ecosystem maturity it does not have.

## Naming and layout

- Language: **AnLang**
- Compiler toolchain: **AnLangCode**
- CLI: **`anlangc`**
- Source extension: **`.anl`**
- Interface files: `.anh`, object files `.anlo`, IR `.anlir`, static libs `.anla`,
  packages `.anlpkg`
- Project manifest: `anlang.toml`, lockfile: `anlang.lock`

See [docs/NAMING.md](docs/NAMING.md) for the full naming and extension
specification.

## Standard library highlights

The 69 modules in `lib/std/` are safe abstraction layers: no raw pointers,
explicit result/fallback semantics, bounded inputs and replaceable underlying
providers.

- **Core:** `io`, `fmt`, `string`, `strbuf`, `array`, `vec`, `math`, `bit`, `testing`
- **Systems:** `fs`, `path`, `process`, `args`, `env`, `time`, `random`, `errno`
- **Data:** `json` (pure AnLang SIMD DOM + validator, vendored from
  [Antruly/anjson](https://github.com/Antruly/anjson) and re-exported by a thin adapter), `map`,
  `set`, `hash`, `codec`, `utf8` (strict UTF-8/UTF-16/UTF-32, case/property helpers,
  full case folding, UAX #29 extended grapheme clusters and word boundaries,
  UAX #14 default line breaking, Unicode 16.0.0 NFC/NFD normalization),
  `unicode_data`
- **Security:** `crypto` (OpenSSL/mbedTLS providers, SHA/HMAC/AES-GCM/PBKDF2/random),
  `tls`
- **Network and concurrency:** `net` (TCP/UDP/DNS), `async` (epoll/timerfd),
  `anio` (async event loop, op model, TCP/UDP/pipe helpers and op-TCP
  submission, vendored from [Antruly/anio](https://github.com/Antruly/anio)
  behind thin adapters `std.anio`/`std.anio_tcp`/`std.anio_udp`/
  `std.anio_pipe`/`std.anio_op_tcp`),
  `coro` (self-implemented stackless coroutines)
- **Protocols:** `http1` (HTTP/1.1 message-head parser and chunked decoder,
  vendored from [Antruly/anhttp1](https://github.com/Antruly/anhttp1) behind a
  thin adapter), `http2` (HTTP/2 frames, HPACK and connection state machine,
  vendored from [Antruly/anhttp2](https://github.com/Antruly/anhttp2) behind a
  thin adapter), `http3` (HTTP/3 frames, QPACK, Huffman and connection state
  machine, vendored from [Antruly/anhttp3](https://github.com/Antruly/anhttp3)
  behind a thin adapter), `grpc` (gRPC frames/status/metadata/headers and
  protobuf wire/schema/message codec, vendored from
  [Antruly/angrpc](https://github.com/Antruly/angrpc) behind a thin adapter)
- **Providers:** `backend` selection via `ANLANG_<PROVIDER>_BACKEND` and
  `.anlang/backends.conf`

The full API listing is in [docs/STDLIB.md](docs/STDLIB.md); design policy is in
[docs/STDLIB_DESIGN.md](docs/STDLIB_DESIGN.md) and
[docs/BACKENDS.md](docs/BACKENDS.md).

```anl
(anl 1
 (module anlang_demo.main)
 (import "util.anl" (only add_two))
 (fn main
  (params) (ret u32) (effects io)
  (println "Hello from AnLang!")
  (let answer (call add_two (const u32 40)))
  (println answer)
  (return (const u32 0))))
```

## Language documentation

- [docs/STDLIB.md](docs/STDLIB.md) — standard library API
- [docs/STDLIB_DESIGN.md](docs/STDLIB_DESIGN.md) — standard library design policy
- [docs/BACKENDS.md](docs/BACKENDS.md) — provider/backend architecture
- [docs/MEMORY.md](docs/MEMORY.md) — memory and ownership
- [docs/ANL_FORMAT.md](docs/ANL_FORMAT.md) — source format
- [docs/CORE_IR.md](docs/CORE_IR.md), [docs/CORE_TEXT.md](docs/CORE_TEXT.md) — Core IR
- [docs/NAMING.md](docs/NAMING.md) — naming and file extensions
- [docs/AI_TOOLING.md](docs/AI_TOOLING.md) — AI tooling

Compiler, backend, debugging, FFI and benchmark documentation lives in
[AnLangCode/docs](https://github.com/Antruly/AnLangCode/tree/main/docs):

- [Compiler pipeline](https://github.com/Antruly/AnLangCode/blob/main/docs/COMPILER.md)
- [Validator](https://github.com/Antruly/AnLangCode/blob/main/docs/VALIDATOR.md)
- [LLVM backend](https://github.com/Antruly/AnLangCode/blob/main/docs/LLVM_BACKEND.md)
- [C FFI](https://github.com/Antruly/AnLangCode/blob/main/docs/C_FFI.md)
- [Debugging](https://github.com/Antruly/AnLangCode/blob/main/docs/DEBUGGING.md)
- [Benchmarks](https://github.com/Antruly/AnLangCode/blob/main/docs/BENCHMARKS.md)

## Using the standard library

The standard library is consumed by the compiler as the `anlang` submodule:

```sh
git clone --recurse-submodules https://github.com/Antruly/AnLangCode.git
cd AnLangCode
make
./build/anlangc check anlang/examples/hello/hello.anl
./build/anlangc run anlang/examples/hello/hello.anl
```

## Standard library feature & performance status

<!-- STDLIB_BENCH_START -->
Data source: `website/data/stdlib-benchmarks.json` (updated 2026-12-23). Data comes from each library's latest branch/task reports (as of 2026-12-23), not a final unified acceptance run on main; a unified re-run after merging to main has not been completed.

Definitions: For protocol/runtime libraries, speedup = reference time ÷ current time; >1.0 means the current library is faster. Minimum target ≥1.0×, stretch target ≥2.0×. anjson uses the latency ratio anjson/yyjson (lower is better) with target ≤0.769, equivalent to ≥1.30× speedup over yyjson; the page converts it to speedup while keeping the latency-ratio definition in notes. Feature coverage is not ecosystem maturity or a performance ranking.

`anio` and `anjson` are in development (animated on the website `#progress` section); the other 6 libraries await merge and acceptance. `anquic` and `anwebsocket` are independent repositories, not yet exported by `std.*`.

| Library | Stdlib integration | Functional tests | Representative performance (current vs reference → ratio) | Target status | Summary | In development |
| --- | --- | --- | --- | --- | --- | --- |
| [anjson](https://github.com/Antruly/anjson) | Integrated `std.json` (vendored) | 318/318 cases · Pass ✓ | twitter parse: 0.587 vs 1 × ratio → 1.70×<br>canada compact write: 1.857 vs 1 × ratio → 0.54× | read/query 10/12 ◐; INSITU 1/12 ✗; pool 0/12 ✗ | Pure AnLang JSON parser/query/serializer, vendored and exported through the std.json adapter. Feature-complete; most read/query corpora meet target, while writer/mutable and INSITU/pool still have gaps and are being optimized. | Yes |
| [anhttp1](https://github.com/Antruly/anhttp1) | Integrated `std.http1` (vendored) | 7117/7117 checks · Pass ✓ | minimal_get: 72.1 ns vs 113.4 ns → 1.57×<br>browser_req: 330.9 ns vs 1069.9 ns → 3.23× | ≥1.0× lanes (minimum) 12/12 ✓; ≥2.0× lanes (stretch) 3/12 ◐ | HTTP/1.1 parser and chunked decoder, exposed through std.http1. Feature-complete; all 12 lanes meet the reference and 3/12 reach the stretch line. | No (pending merge & acceptance) |
| [anhttp2](https://github.com/Antruly/anhttp2) | Integrated `std.http2` (vendored) | 146/146 tests · Pass ✓ | hpack_decode_browser: 2433.9 ns vs 5859.6 ns → 2.41×<br>data_16k: 148.5 ns vs 608.6 ns → 4.10× | ≥2.0× vs nghttp2 (stretch) 9/9 ✓; ≥2.0× vs hidi (stretch) 7/9 ◐ | HTTP/2 frames, HPACK and connection state machine, exposed through std.http2. Feature-complete; 9/9 lanes ≥2.22× vs nghttp2 and 7/9 ≥2.0× vs hidi, but peak RSS is notably higher than references. | No (pending merge & acceptance) |
| [anhttp3](https://github.com/Antruly/anhttp3) | Integrated `std.http3` (vendored) | 13/13 tests · Pass ✓ | qpack_decode_browser: 886.2 ns vs 2160 ns → 2.44×<br>huffman_decode: 7929.1 ns vs 18511 ns → 2.33× | ≥2.2× stretch target (comparable lanes) 16/16 ✓ | HTTP/3 frames, QPACK, Huffman and connection state machine, exposed through std.http3. Feature-complete; all 16 comparable lanes ≥2.2×, with RSS on par with nghttp3. | No (pending merge & acceptance) |
| [anquic](https://github.com/Antruly/anquic) | Independent repository (not exported by `std.*`) | 86/86 tests · Partial ◐ | pkt_parse_1rtt: 3.11 vs 1 × wall → 3.11×<br>initial_handshake: 1.52 vs 1 × wall → 1.52× | ≥1.0× workloads (minimum) 8/8 ✓; ≥2.0× workloads (stretch) 6/8 ◐ | QUIC transport library, currently an independent repository not yet exported by std.*. Fairly complete: 8/8 workloads ≥1.0×, 6/8 ≥2.0×; real external curl/ngtcp2 network interop has not been tested. | No (pending merge & acceptance) |
| [anwebsocket](https://github.com/Antruly/anwebsocket) | Independent repository (not exported by `std.*`) | 177/177 cases · Pass ✓ | mask_unmask_1k: 60.95 ns vs 857.03 ns → 14.06×<br>permessage_deflate_4k: 0.97 vs 1 → 0.97× | ≥1.0× lanes (minimum) 16/17 ◐; ≥2.0× lanes (stretch) 10/17 ◐ | WebSocket library, currently an independent repository not yet exported by std.*. Feature-complete (Autobahn 177/0); in opt5, strict comparable lanes show 16/17 ≥1.0× and 10/17 ≥2.0×, with pmd 0.97× explicitly below reference. | No (pending merge & acceptance) |
| [angrpc](https://github.com/Antruly/angrpc) | Integrated `std.grpc` (vendored) | 5225/5225 cases · Pass ✓ | framing_decode_checked: 1.32 ns vs 1.13 ns → 1.17×<br>large1m encode (C ABI): 35944.47 ns vs C++ reference → 0.9654× | Fair framing ≥1.0× 1/1 ✓; Large-frame C ABI ≥1.0× 0/4 ✗ | gRPC framing/status/metadata/headers and protobuf wire/schema/message codec, exposed through std.grpc. Functional tests all pass, but large-frame C ABI is 0/4 ≥1.0× (0.965–0.999×, with memcpy copy-floor evidence), a known gap. | No (pending merge & acceptance) |
| [anio](https://github.com/Antruly/anio) | Integrated `std.anio*` (vendored) | 12/12 modules · Partial ◐ | timer one-shot: 2.74 vs 1 → 2.74×<br>DNS warm-cache: 2010000 req/s vs 10730000 req/s → 0.19× | bench cells 17/32 ◐; timer 3/3 ✓; TCP 7/8 ◐; file ≥1.0× 0/12 ✗; DNS burst ≥1.0× 0/1 ✗; DNS warm-cache ≥1.0× 0/1 ✗; io_uring ≥1.0× 0.848/1 ✗ | Async IO library, exposed through std.anio*. Linux core modules exist, but functional/performance gates are not closed: Phase 1 gate FAIL (17/32 benchmark cells), file/DNS are notably slower, work in progress. | Yes |

Status symbols: ✓ met/over target · ◐ partial · ✗ below target. Full details: [docs/STDLIB_BENCHMARKS.md](docs/STDLIB_BENCHMARKS.md); interactive progress board and cross-language comparison: website [`#progress`](https://antruly.github.io/AnLang/#progress).
<!-- STDLIB_BENCH_END -->

## Current status

Pre-1.0 and under active development. The compiler toolchain builds and tests on
Linux x86_64, the standard library has 69 modules with provider conformance
tests, and the VS Code debugger supports line/function breakpoints, variables,
watch and memory view. The standard library is still being completed and
language-level agent primitives (typed tools/capabilities, permission policies,
memory, collaboration, deterministic replay) remain on the roadmap in
[Issue #18](https://github.com/Antruly/AnLang/issues/18).

CI validates this repository in two lanes: documentation/layout checks, and the
full standard-library tree compiled and tested against the current
[AnLangCode](https://github.com/Antruly/AnLangCode) compiler (`make test`,
`make sync-test`, `make provider-test`, `make mcp-test`).

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) for scope,
development setup, conventional commits, validation expectations and the
human-owner readiness model, and [GOVERNANCE.md](GOVERNANCE.md) for how decisions
are made. Security reports go through the private process in
[SECURITY.md](SECURITY.md), not a public issue.

## License

[MIT](LICENSE) © 2026 Antruly. See
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for system libraries used
through the runtime.
