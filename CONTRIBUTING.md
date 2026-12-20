# Contributing to AnLang

AnLang welcomes focused bug fixes, documentation improvements, standard-library
modules and functions, examples, and tests. Language design changes — syntax,
Core IR, validator rules, ownership/effects/`unsafe` — need a design discussion
first so the direction is agreed before code.

AnLang is an AI-native project: it exists to be written and maintained with
agents. That does not lower the bar — it raises it, because a plausible-looking
change that quietly claims success is the failure mode this project avoids.

## Choosing a contribution

Good first contributions:

- A standard-library module or function with clear semantics, providers kept
  replaceable, and a test that exercises it through the compiler.
- A design-document correction with the source or behaviour that proves it.
- An example that demonstrates a real workflow in `.anl`.
- A test case for a failure mode the current harness does not cover.

Changes that need a design discussion first:

- A new syntax form, Core IR instruction, or validator rule.
- A change to ownership, effects, memory safety, or the `unsafe`/FFI boundary.
- A new standard-library module category, provider backend, or external
  dependency.
- A breaking change to an existing standard-library function signature.

Open a [Design discussion issue](https://github.com/Antruly/AnLang/issues/new/choose).
Unresolved scope or safety questions block integration; they do not block
opening an issue to discuss them.

## Reporting issues

Use the issue form that fits and keep it concise. For bugs, include the actual
result, a minimal `.anl` reproduction, the compiler revision
([Antruly/AnLangCode](https://github.com/Antruly/AnLangCode)), the module
involved, and whether `anlangc run` and native `anlangc build` both reproduce it.

Incomplete reports are welcome. If an answer or supporting evidence is
unavailable, write `NOT_ENOUGH_INFO` and explain the gap. Label source-only
findings and proposed checks; do not claim a runtime reproduction you did not
perform. A diagnosis or a fix is not required to report a problem.

## Development setup

```sh
git clone --recurse-submodules https://github.com/Antruly/AnLangCode.git
cd AnLangCode
# point the submodule at your checkout of this repository
git -C anlang remote set-url origin https://github.com/<you>/AnLang.git
# or replace anlang/ with a local clone before building
make
make test
make sync-test         # skill / MCP / docs / stdlib / Makefile sync gate
make provider-test
```

Validate standard-library changes against the full compiler suite
(`make test`, `make sanitize`, `make debug-test`, `make provider-test`,
`make sync-test`) from AnLangCode with this repository's `lib/std` checked out.
If you add a module or function, update:

- `lib/std/<module>.anl` (for `std.json`, edit the source in the standalone
  Antruly/anjson repository and run `scripts/vendor_anjson.sh` to refresh
  `lib/vendor/anjson/anjson.anl`; `lib/std/json.anl` is a thin adapter)
- `docs/STDLIB.md` (API listing) and the design doc when the contract changes
- examples/tests that demonstrate it
- any synced list checked by `make sync-test` in AnLangCode

Do not weaken or delete a test to make it pass.

## Pull request ownership and readiness

Every PR must have a human owner who takes responsibility for the complete
change — code, tests, documentation, and anything produced with AI assistance.
The PR author is the owner unless another human is named on the PR and
explicitly accepts ownership. This applies to maintainer-authored PRs too.

One branch per issue, one PR per branch. Nothing is pushed to `main` directly by
an outside contributor; open a PR against `main`.

The human owner must:

- Review the final diff and the surrounding code, and understand the change and
  its edge cases.
- Confirm the validation evidence supports the change as it now stands, and
  record the gaps that remain.
- Complete the **Author readiness** declaration in the PR template.
- Keep the PR body current as the work changes.

The `Validate author declaration` check validates that the declaration was filled in.
It cannot verify that human review occurred, and it is not a code-quality gate.

## AI contribution policy

AnLang uses an **AI-first, human-gate** model.

**AI is a first-class tool.** Use it for code, tests, documentation, and review
passes. There is no expectation that any given file was typed by hand; the
repository is designed to be driven by agents.

**A human is responsible for all of it.** The owner of a PR must be able to
explain what the change does, why the approach was chosen, and what could go
wrong.

**Agents act on the repository within that rule, and no further.** With the
operator's standing authorization an agent may create a branch for a tracked
issue, push it, open one PR against `main`, and write the PR description. It
never approves a change, never attests to human review, and never ticks the
**Author readiness** declarations on behalf of a person.

**Disclosure is required, but light.** Mention in the PR body when a change was
produced with substantial AI assistance so reviewers know how to read the
evidence. The owner remains accountable either way.

## Commit and PR conventions

- Commit subjects and PR titles use Conventional Commits:
  `type(scope): imperative outcome`, for example
  `feat(stdlib): add zlib gzip helpers` or
  `fix(crypto): reject truncated AEAD tag`.
  Allowed types: `feat`, `fix`, `docs`, `refactor`, `perf`, `test`, `build`,
  `ci`, `chore`, `revert`. The `pr-title` workflow rejects non-conventional PR
  titles; changelog entries are generated from them.
- Keep the subject imperative and under ~72 characters.
- Sign commits with your own identity. Do not add assistant or tool names as
  co-authors in commit messages, PR text, or documentation.
- To mark a breaking change, add `!` after the scope and describe the migration
  in the PR body.
- Update documentation in `docs/` when behaviour or API changes, and update any
  synced lists (stdlib docs, examples, tests) in the same PR.
- Tests that claim a fix must fail on the base revision before the change when
  practical; paste the observed result in the PR.

## Contribution licensing

By contributing, you agree that your contribution is licensed under the
project's [MIT License](LICENSE), and that you have the right to submit it,
including any AI-assisted content you are responsible for.

## Review and merge

The maintainer reviews PRs with the evidence in the description, the diff, and
the CI result. A green run is evidence, not approval. The maintainer may return
a PR to the author or close it when the problem is unsupported, validation is
missing, the sync gate was bypassed, or the owner cannot explain the change.
