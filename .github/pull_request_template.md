<!--
PR title: type(optional-scope): imperative outcome
The title becomes the squash-merge commit subject and the generated changelog entry.

Agents: leave the Author readiness declarations for the human owner, and merge only
once the owner has explicitly approved this PR —
see CONTRIBUTING.md#pull-request-ownership-and-readiness.
-->

## Summary

<!-- What problem does this solve for a user, an agent, or a maintainer? Link the
issue with "Fixes #123" when applicable. -->

## Problem and expected behavior

<!-- For fixes, give the smallest trigger and the invariant it violated. For
features, describe the use case and the observable outcome. -->

## Change and scope

<!-- Explain the chosen approach, why it fits the language and standard-library
design, and what is intentionally not included. Note any companion change needed
in Antruly/AnLangCode (compiler, runtime provider, docs, tests) and link it. -->

## Contract and safety impact

- Affected modules and functions (`lib/std/*.anl`):
- Language or Core IR dependency, with design discussion link:
- Ownership / effects / `unsafe` / FFI boundary impact:
- Provider backend used (runtime lives in AnLangCode) and whether replaceable:
- Error/result/fallback semantics:
- Documentation updates (`docs/STDLIB.md`, design docs, examples):
- Companion AnLangCode changes or issue link:

Expected effects (check the ones this change can produce). Unchecked items do
not establish absence — leave uncertainty visible.

- [ ] Pure standard-library logic; no new external capability.
- [ ] Calls a runtime provider or system library through AnLangCode.
- [ ] Performs filesystem, process, network, or timer operations.
- [ ] Uses `unsafe` or FFI inside a reviewed wrapper boundary.
- [ ] Documentation or examples only; no runtime effect.
- [ ] Not sure yet; needs maintainer guidance.

## Evidence and regression coverage

- Tests or examples added or updated:
- Base reproduction or other evidence:
- The exact command a reviewer can run to see this themselves:
- Remaining proof gaps:

- [ ] Observed and inferred claims remain distinguishable in the output.
- [ ] Coverage that was not examined is reported as `unknown`, not `complete`.
- [ ] A check that could not run yields `not verified`, not a fabricated pass.
- [ ] No test was weakened, skipped, or deleted to make the suite pass.

## Validation performed

- `command` — result

- [ ] Validated through a real AnLangCode checkout (`make test`, `make sync-test`, and provider tests where relevant).
- [ ] Not applicable (documentation-only change; links checked).

## Compatibility, safety, and release

- Breaking changes or migration steps:
- Standard-library version or API deprecation impact:
- Provider/platform limits (Linux x86_64 verified; others unknown unless stated):
- Related Antruly/AnLangCode PR or issue:

## Author readiness

<!-- The human owner completes these declarations before requesting review. The
PR author is the owner by default; a different owner must explicitly accept
ownership on this PR.

Agents must leave these unchecked and must not dictate or attest to them. A
readiness check validates that the declarations were filled in; it cannot verify
that human review occurred. See CONTRIBUTING.md#pull-request-ownership-and-readiness. -->

Human owner: <!-- @GitHub-handle -->

- [ ] I reviewed the final diff and relevant existing code, understand the change and its edge cases, and take responsibility for the complete PR, including AI-assisted work.
- [ ] I checked the evidence above, confirmed it supports the current change, and recorded meaningful validation gaps.
- [ ] I declare this PR ready for initial maintainer review.

## Before merge

- [ ] All required CI checks pass on the current head.
- [ ] The sync gate in AnLangCode passes when stdlib, docs or examples changed.
- [ ] The PR body reflects the final state of the branch.
- [ ] The human owner has approved the PR for merge.
