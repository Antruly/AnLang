# Disclaimer

## Responsible use

AnLang and its standard library are designed for lawful software development:
writing, checking, compiling, debugging, and benchmarking programs you own or are
authorised to work on, and integrating with C libraries your project is licensed
to use.

The project does not support and will not help with:

- writing malware, or code whose purpose is to attack, deceive, or degrade
  another system;
- bypassing authentication, access controls, or transport security on systems
  you do not control;
- using the standard-library `net`, `tls` or `crypto` modules to attack or scan
  third-party systems;
- violating the licences of C libraries linked or loaded through FFI.

## User responsibility

You decide what you compile and run. Native binaries and the reference
interpreter execute with your permissions; `unsafe` blocks and FFI calls to C
libraries are your responsibility to bound and review. Standard-library modules
call runtime providers that may dynamically load system libraries; point them
at trusted paths.

The language and standard library are pre-1.0. Standard-library APIs may change
as the language and compiler evolve; pin a revision for production use and read
the changelog before upgrading.

## Benchmarks and claims

Performance numbers and cross-language comparisons live in the compiler
repository's [docs/BENCHMARKS.md](https://github.com/Antruly/AnLangCode/blob/main/docs/BENCHMARKS.md).
They describe measurements on one machine with specific toolchain versions, not
a guarantee for every workload.

## No warranty

The software and documentation are provided under the [MIT License](LICENSE),
without warranty of any kind. See the licence for the full terms.
