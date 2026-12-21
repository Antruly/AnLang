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
[![Standard library](https://img.shields.io/badge/stdlib-47%20modules-1f6feb?style=flat-square)](#standard-library-highlights)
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
standard library** (`lib/std/*.anl`, 47 modules). The compiler implementation —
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

The 47 modules in `lib/std/` are safe abstraction layers: no raw pointers,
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

## Current status

Pre-1.0 and under active development. The compiler toolchain builds and tests on
Linux x86_64, the standard library has 47 modules with provider conformance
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
