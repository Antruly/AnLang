# Security Policy

## Supported versions

Security fixes are provided for the latest state of `main` of
[Antruly/AnLang](https://github.com/Antruly/AnLang) and the latest compiler state
in [Antruly/AnLangCode](https://github.com/Antruly/AnLangCode). The project is
pre-1.0; until the first tagged release, fixes land on `main`.

## Reporting a vulnerability

Do not disclose vulnerabilities in a public issue.

Use **Report a vulnerability** in the repository's **Security** tab to submit a
report privately. Include the affected revision, the module (`lib/std/*.anl`),
the compiler revision used, whether the reference interpreter or the native
LLVM backend is affected, impact, minimal reproduction, and any suggested
mitigation. Remove credentials, tokens, private paths, and unintended personal
data from logs and sample programs.

The maintainer will acknowledge the report, assess its scope, and coordinate
remediation and disclosure timing with the reporter.

## Security boundary

This repository contains the language design documents and the standard library
(`lib/std/*.anl`). The standard library is safe AnLang code: it does not expose
raw pointers, bounds its inputs, and makes fallibility explicit through result
values. It is not a sandbox, and it inherits the boundaries of the compiler and
runtime that execute it:

- **Provider runtimes live in AnLangCode.** Modules such as `crypto`, `tls`,
  `zlib`, `json`, `net`, `async` and `coro` call safe runtime wrappers in
  [Antruly/AnLangCode](https://github.com/Antruly/AnLangCode), which may load or
  link system libraries (zlib, OpenSSL). Report provider or runtime issues
  through AnLangCode's security policy; harmless-looking bugs in either place
  are in scope here too if they concern a standard-library contract.
- **`unsafe` blocks and FFI are explicit escape hatches.** Standard-library
  wrappers keep raw operations inside audited `unsafe`/runtime boundaries. User
  code that leaves safe code takes responsibility for its own bounds.
- **Cryptography notice.** The `crypto` and `tls` modules wrap backends such as
  OpenSSL or mbedTLS through the runtime. They have not been independently
  audited and are not a substitute for a reviewed cryptographic design or a
  FIPS-certified module where one is required.
- **No telemetry or network access of its own.** Standard-library source does
  not contact a network service unless the program calls a networking module.
- **Effect annotations are static declarations, not OS enforcement.** A program
  declaring `(effects io)` is not confined by the kernel; review code and runtime
  permissions as you would for any native program.

## Supported platform

The standard library is verified against the Linux x86_64 compiler toolchain in
AnLangCode. Behaviour on other platforms is unknown until tested there.
