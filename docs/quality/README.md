# Quality and Testing

- **Status:** Accepted
- **Owner:** Project maintainer
- **Date:** 2026-12-10
- **Scope:** Repository verification, test planning, and local release evidence
- **Verification:** `npm run docs:check`, targeted tests, and the commands recorded in the evidence register

This section records what was verified and what remains unverified. A designed
case is not an executed test. A pass requires reproducible execution with
environment, revision, input/data source, result, and evidence
([ADR-007](../decisions/ADR-007-testing.md)).

## Documents

- [Test plan](test-plan.md): levels, priorities, and evidence rules.
- [Test catalog](test-catalog.md): requirement-linked test identifiers and
  coverage boundary.
- [Evidence register](evidence-register.md): dated repository evidence.
- [`MIGRATION_PLAN.md`](../../MIGRATION_PLAN.md): current migration gates and
  known verification blockers.

Evidence is scoped to the behavior actually executed. It must not claim
clinical validity, production readiness, or external security assurance.
