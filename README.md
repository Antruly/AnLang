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

| Library | Stdlib integration | Functional completeness (passed/total + evidence) | Representative performance (current vs reference → ratio) | Target line & status | Gaps / notes | In development |
| --- | --- | --- | --- | --- | --- | --- |
| [anjson](https://github.com/Antruly/anjson) | Integrated `std.json` (vendored) | 318/318 cases (Pass)<br>Functional completeness (JSONTestSuite): JSONTestSuite 318/318; yyjson compat 487 checks; native parity 113; C API 283 checks; DOM pointer 48/48; all 12 capability classes present: parse/query/serialize/writer/mutable/DOM pointer/JSON Patch/Merge/streaming/INSITU/pool/C API/yyjson compat. | twitter parse: 0.587 × latency ratio (anjson/yyjson) vs 1 × latency ratio (anjson/yyjson) → 1.70×<br>vega_flights parse: 0.993 × latency ratio (anjson/yyjson) vs 1 × latency ratio (anjson/yyjson) → 1.01×<br>vega_flights query: 0.011 × latency ratio (anjson/yyjson) vs 1 × latency ratio (anjson/yyjson) → 90.90×<br>canada compact write: 1.857 × latency ratio (anjson/yyjson) vs 1 × latency ratio (anjson/yyjson) → 0.54× | Functional/spec tests passed: 318/318 cases — Over target (JSONTestSuite 318/318; plus 487 yyjson compat, 113 native parity, 283 C API, 48 DOM pointer.)<br>Read/query corpora with all four checks at target: 10/12 corpora — Partial (10/12 real-world corpora pass all four checks ≤0.769; no item is >1.0×.)<br>INSITU corpora passing all five checks: 1/12 corpora — Below target (Only 1/12 INSITU corpora pass all five checks; parse above 1.0× includes twitter 1.24, citm 1.05, canada 1.01, cli 1.18; canada/geojson regressed vs §18.)<br>pool corpora passing all five checks: 0/12 corpora — Below target (pool 0/12; parse above 1.0× includes geojson 1.41, twitter 1.20, cli 1.12, vega_flights 1.13, gemoji 1.03.) | writer/mutable not fully at target (canada compact write 0.54×, mutable build 0.71×, etc.); INSITU only 1/12 corpora pass all five checks, pool 0/12; read/query 10/12 corpora pass all four checks; vega_flights parse 1.01× is below the anjson target. | Yes (animated on website)<br>Optimizing (opt7 / writer-mutable-opt5 running; real-opt6 completed) |
| [anhttp1](https://github.com/Antruly/anhttp1) | Integrated `std.http1` (vendored) | 7117/7117 checks (Pass)<br>Functional completeness (llhttp_diff): llhttp_diff 7117 agree / 0 unexpected; direct_api 1140 checks; C API 117/117; C smoke 89/89; vectors/split/stream pass. | minimal_get: 72.1 ns vs 113.4 ns → 1.57×<br>browser_req: 330.9 ns vs 1069.9 ns → 3.23×<br>big_100_headers: 1722.2 ns vs 7108 ns → 4.13× | llhttp_diff agreement: 7117/7117 checks — Over target (7117 agree / 0 unexpected; direct_api 1140 checks, C API 117/117, C smoke 89/89.)<br>≥1.0× lanes (minimum): 12/12 lanes — Over target (All 12 lanes have median and minimum ≥1.0×, range 1.14–4.13×.)<br>≥2.0× lanes (stretch): 3/12 lanes — Partial (3/12 medians ≥2.0×; the rest are above minimum but below stretch.) | Stretch line (≥2.0×) reached by only 3/12; post_cl 1.95×, minimal_get 1.57×, body_1m 1.18×, etc. are below 2.0×, though every lane is ≥1.0×. | No (pending merge & acceptance)<br>Pending merge & acceptance |
| [anhttp2](https://github.com/Antruly/anhttp2) | Integrated `std.http2` (vendored) | 146/146 tests (Pass)<br>Functional completeness (h2spec h2c): h2spec h2c 146/146; frame 2464/2464, 0 unexpected; HPACK 1717/1717; C API 14611 + 9216 checks; fuzz/split pass. | hpack_decode_browser: 2433.9 ns vs 5859.6 ns → 2.41×<br>hpack_encode_browser: 82.7 ns vs 760.3 ns → 9.20×<br>data_16k: 148.5 ns vs 608.6 ns → 4.10× | h2spec h2c specification tests: 146/146 tests — Over target (146/146; plus frame 2464/2464, HPACK 1717/1717, C API 14611 + 9216 checks.)<br>≥2.0× vs nghttp2 (stretch): 9/9 lanes — Over target (9/9 lanes ≥2.22×, none <1.0×; peak RSS 10632 KiB vs nghttp2 1696 KiB.)<br>≥2.0× vs hidi (stretch): 7/9 lanes — Partial (7/9 lanes ≥2.0×; none <1.0×; peak RSS vs hidi 3748 KiB.) | 7/9 lanes ≥2.0× vs hidi; peak RSS 10632 KiB vs nghttp2 1696 KiB / hidi 3748 KiB (memory is higher). | No (pending merge & acceptance)<br>Pending merge & acceptance |
| [anhttp3](https://github.com/Antruly/anhttp3) | Integrated `std.http3` (vendored) | 13/13 tests (Pass)<br>Functional completeness (h3-e2e): QPAK/frame/conn/ctest/qtest/lifecycle all PASS; h3-e2e 13/13; C API 2121/885/492 + 52 checks; 6 early h3spec failures were caused by the anquic transport and reached 86/0 after the anquic fix. | qpack_decode_browser: 886.2 ns vs 2160 ns → 2.44×<br>qpack_encode_100: 3174.3 ns vs 15319.1 ns → 4.83×<br>huffman_decode: 7929.1 ns vs 18511 ns → 2.33× | h3-e2e end-to-end tests: 13/13 tests — Over target (h3-e2e 13/13; QPAK/frame/conn/ctest/qtest/lifecycle all PASS; C API 2121/885/492 + 52 checks.)<br>≥2.2× stretch target (comparable lanes): 16/16 lanes — Over target (All 16/16 comparable lanes ≥2.2× (range about 2.33–5.53×); RSS 18168 KiB vs nghttp3 18192 KiB.) | No known item below the minimum target; 6 early h3spec failures were traced to the anquic transport and reached 86/0 after the anquic fix. | No (pending merge & acceptance)<br>Pending merge & acceptance |
| [anquic](https://github.com/Antruly/anquic) | Independent repository (not exported by `std.*`) | 86/86 tests (Partial)<br>Functional completeness (h3spec / protocol tests): h3spec 86/0 over 3+8 consecutive rounds after the fix; feature 168/168; C API 600/600; fuzz 2500; session_diff/split/diff all pass; no real external curl/ngtcp2 network interop. | pkt_parse_1rtt: 3.11 × wall ratio vs 1 × wall ratio → 3.11×<br>pkt_build_1rtt: 3.56 × wall ratio vs 1 × wall ratio → 3.56×<br>initial_handshake: 1.52 × wall ratio vs 1 × wall ratio → 1.52×<br>session_throughput: 1.56 × wall ratio vs 1 × wall ratio → 1.56× | h3spec consecutive rounds: 86/86 tests — Over target (86/0 across 3+8 consecutive rounds after the fix; feature 168/168; C API 600/600; fuzz 2500.)<br>≥1.0× workloads (minimum): 8/8 workloads — Over target (8/8 ≥1.0×; RSS 9748 KiB vs ngtcp2 9952 KiB.)<br>≥2.0× workloads (stretch): 6/8 workloads — Partial (6/8 ≥2.0×; initial_handshake 1.52× and session_throughput 1.56× are floored by OpenSSL GCM.) | Independent repository, not yet in std.*; only 6/8 ≥2.0×, initial_handshake 1.52× and session_throughput 1.56× are floored by OpenSSL GCM; no real external curl/ngtcp2 network interop tested. | No (pending merge & acceptance)<br>Pending merge & acceptance (independent repository, not yet in std.*) |
| [anwebsocket](https://github.com/Antruly/anwebsocket) | Independent repository (not exported by `std.*`) | 177/177 cases (Pass)<br>Functional completeness (Autobahn): Autobahn 177/0; autobahn_matrix 216/216 (opt4 evidence, not re-run in opt5); C smoke 145; capi 953/0; conn_extra 105/0; e2e 16/0. | mask_unmask_1k: 60.95 ns vs 857.03 ns → 14.06×<br>conn_echo_1k: 205.69 ns vs 426.26 ns → 2.07×<br>conn_ping: 91.67 ns vs 224.84 ns → 2.45×<br>permessage_deflate_4k: 0.97 × vs reference vs 1 × vs reference → 0.97× | Autobahn protocol tests: 177/177 cases — Over target (Autobahn 177/0; autobahn_matrix 216/216 (opt4 evidence, not re-run in opt5); capi 953/0; e2e 16/0.)<br>≥1.0× lanes (minimum): 16/17 lanes — Partial (Strict comparable lanes: 16/17 ≥1.0×; permessage_deflate_4k 0.97× is below target.)<br>≥2.0× lanes (stretch): 10/17 lanes — Partial (10/17 ≥2.0×; conn_close 1.48× (prev round 2.48× variance), conn_fragment_64k 1.90×, stream_send_64k 1.14×, etc. below stretch.) | Independent repository, not yet in std.*; permessage_deflate_4k 0.97× is below strict ≥1.0× (the lane's documented target is ≥0.9×, but it is still slower than reference); only 10/17 ≥2.0×; autobahn_matrix 216/216 carries opt4 evidence, not re-run in opt5. | No (pending merge & acceptance)<br>Pending merge & acceptance (independent repository, not yet in std.*) |
| [angrpc](https://github.com/Antruly/angrpc) | Integrated `std.grpc` (vendored) | 5225/5225 cases (Pass)<br>Functional completeness (protobuf): protobuf 5225 cases 0 mismatch; grpc_test 962/0; C API 491+108, capi-full 227+90; h2 e2e 643/0 + curl 36/0. | framing_decode_checked: 1.32 ns vs 1.13 ns → 1.17×<br>capi_sum_encode_batch: 3.75 ns vs 3.49 ns → 2.33×<br>large64k encode (C ABI): 1642.38 ns vs C++ reference → 0.9975×<br>large1m encode (C ABI): 35944.47 ns vs C++ reference → 0.9654× | protobuf cases passed: 5225/5225 cases — Over target (5225/5225, 0 mismatch; grpc_test 962/0; h2 e2e 643/0 + curl 36/0.)<br>Fair framing ≥1.0×: 1/1 checks — Over target (1/1, 1.17×; trivial unchecked reference 0.38× is a floor proof.)<br>Large-frame C ABI ≥1.0×: 0/4 lanes — Below target (0/4: large64k encode 0.9975×, decode 0.9965×, large1m encode 0.9654×, decode 0.9993×; memcpy copy-floor evidence exists, but it is still below the strict standard.) | Large-frame C ABI 0/4 ≥1.0×: large64k encode 0.9975×, large64k decode 0.9965×, large1m encode 0.9654×, large1m decode 0.9993×, with memcpy copy-floor evidence; capi_sum_encode exact 0.9992×; the trivial unchecked reference 0.38× is a floor proof. | No (pending merge & acceptance)<br>Pending merge & acceptance (large-frame C ABI below target) |
| [anio](https://github.com/Antruly/anio) | Integrated `std.anio*` (vendored) | 12/12 modules (Partial)<br>Linux core modules (gates not closed): Supports loop/timer/io_uring/tcp/udp/pipe/signal/file/TLS/DNS/SIMD/async; issues #7/#8/#10/#11 not closed; Windows/macOS stub/unverified. | timer one-shot: 2.74 × vs best reference vs 1 × vs best reference → 2.74×<br>file throughput (12 cells): 0.16–0.45 vs 1 × throughput range → 0.45×<br>DNS burst: 31220 req/s vs 128066 req/s → 0.244×<br>DNS warm-cache: 2010000 req/s vs 10730000 req/s → 0.19× | Benchmark cells passed: 17/32 cells — Partial (Phase 1 gate FAIL: 17/32 benchmark cells pass.)<br>Timer cells passed: 3/3 cells — Over target (All 3 timer cells pass (one-shot 2.74×, cancel 2.10×, repeat ~1.01×).)<br>TCP cells passed: 7/8 cells — Partial (7/8 pass; one 64B cell 0.815× throughput / 1.11× p99, flagged as variance exception.)<br>file cells ≥1.0×: 0/12 cells — Below target (0/12; throughput 0.16–0.45×, p99 4–11×, 1MiB RSS 85–90 MiB, gap 34–58 MiB over the 48 MiB budget.)<br>DNS burst ≥1.0×: 0/1 workload — Below target (0/1; 31,220/s vs libuv 128,066/s = 0.244×.)<br>DNS warm-cache ≥1.0×: 0/1 workload — Below target (0/1; 2.01M/s vs Asio 10.73M/s = 0.19×.)<br>io_uring geomean ≥1.0×: 0.848/1 × — Below target (Geomean 0.848× (opt-in exception).) | Phase 1 gate FAIL; file 12/12 cells below target (throughput 0.16–0.45×, p99 4–11×, 1MiB RSS 85–90 MiB, gap 34–58 MiB over the 48 MiB budget); DNS burst 0.244×; DNS warm-cache 0.19×; io_uring geomean 0.848×; issues #7/#8/#10/#11 not closed; Windows/macOS stub/unverified. | Yes (animated on website)<br>Optimizing (anio-dns-burst / anio-file-opt running) |

Full details: [docs/STDLIB_BENCHMARKS.md](docs/STDLIB_BENCHMARKS.md); interactive progress board and cross-language comparison: website [`#progress`](https://antruly.github.io/AnLang/#progress).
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
