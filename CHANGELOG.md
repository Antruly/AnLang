# Changelog

All notable changes to AnLang language design and the standard library are
documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project follows
semantic versioning; while pre-1.0, releases increment the minor version.
Entries are generated from conventional commit subjects.

## [Unreleased]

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
