# Skills, Rules, and Agents Stability Plan — 2026

## Objective

Establish a deterministic, auditable, and fail-closed lifecycle for the repository's skills, rules, agents, projections, and QSLP campaign artifacts.

## Implementation plan

1. **Contract integrity** — validate persisted QSLP artifacts against the canonical schemas, including external references, lifecycle states, fixed-point metadata, provenance, blockers, and review evidence.
2. **Safe persistence** — validate before writing, preserve prior artifacts on failure, and make campaign preflight ledger events idempotent.
3. **Runtime support** — standardize the supported Node.js floor and test the maintained runtime lines through the composite action and distribution matrix.
4. **Evidence completeness** — regenerate output-migration evidence from the canonical inventory and fail when a skill lacks a verifiable mapping.
5. **Projection consistency** — regenerate site data from canonical sources and keep generated projections covered by drift tests.
6. **Behavioral safety** — remove hidden-reasoning language, enforce least privilege, and keep high-trust operations approval-gated.
7. **Release verification** — run the complete test suite, strict artifact validation, QSLP audit mode, projection checks, and repository status checks before publication.

## Acceptance criteria

- The complete test suite passes with zero failures.
- Strict QSLP validation reports no schema, provenance, or lifecycle errors.
- Repeated campaign preflight does not duplicate the same ledger operation.
- All canonical skills have output evidence and generated projections remain synchronized.
- Runtime documentation, package metadata, action defaults, and CI matrices agree.
- Remote publication is performed through granular, reviewable English commits without force-pushing or overwriting unrelated history.

## Residual follow-up

The next hardening increment should add a staged-directory transaction for multi-artifact campaign publication, a recovery command for interrupted ledger writes, and an external CI smoke test against every supported Node.js line.
