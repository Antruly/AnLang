# AnLang

**AnLang (Agent-Native Language)** is a systems language designed for agent-native programs:
tool calls, permissions, memory, collaboration, deterministic execution, and replayable execution
are first-class language concepts rather than external framework add-ons.

This repository contains the **language design, specification documents and standard library**
(`lib/std/*.anl`). The compiler implementation lives in
[AnLangCode](https://github.com/Antruly/AnLangCode).

[中文文档](README.zh-CN.md)

## Naming and layout

- Language: **AnLang**
- Compiler: **AnLangCode**
- CLI: **`anlangc`**
- Source extension: **`.anl`**
- Interface files: `.anh`, object files `.anlo`, IR `.anlir`, static libs `.anla`, packages `.anlpkg`
- Project manifest: `anlang.toml`, lockfile: `anlang.lock`

See [docs/NAMING.md](docs/NAMING.md) for the full naming and extension specification, and
[docs/STDLIB.md](docs/STDLIB.md) for the 31-module standard library.

## Standard library highlights

- Core: `io`, `fmt`, `string`, `strbuf`, `array`, `vec`, `math`, `bit`, `testing`
- Systems: `fs`, `path`, `process`, `args`, `env`, `time`, `random`, `errno`
- Data: `json` (yyjson-backed safe runtime + pure AnLang validator), `map`, `set`, `hash`, `codec`, `utf8`
- Security: `crypto` (OpenSSL/mbedTLS providers, SHA/HMAC/AES-GCM/PBKDF2/random), `tls`
- Network and concurrency: `net` (TCP/UDP/DNS), `async` (epoll/timerfd), `coro` (self-implemented stackless coroutines)
- Replaceable providers: `backend` selection via `ANLANG_<PROVIDER>_BACKEND` and `.anlang/backends.conf`

The standard library modules are safe abstraction layers: no raw pointers, explicit result/fallback
semantics, bounded inputs, and replaceable underlying providers.

## Language documentation

- [Standard library API](docs/STDLIB.md)
- [Standard library design policy](docs/STDLIB_DESIGN.md)
- [Provider/backend architecture](docs/BACKENDS.md)
- [Memory and ownership](docs/MEMORY.md)
- [Source format](docs/ANL_FORMAT.md)
- [Core IR text](docs/CORE_TEXT.md)
- [Core IR overview](docs/CORE_IR.md)
- [AI tooling](docs/AI_TOOLING.md)

## Compiler

Compiler, validator, evaluator, LLVM backend, tests and benchmarks are maintained in
[AnLangCode](https://github.com/Antruly/AnLangCode). `AnLangCode` consumes this repository's
`lib/std` as its standard library.
