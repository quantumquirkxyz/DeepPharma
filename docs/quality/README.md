# Quality and Testing

- **Status:** Accepted
- **Owner:** Project maintainer
- **Date:** 2026-12-10
- **Scope:** Repository verification, test planning, and local release evidence
- **Verification:** `npm run docs:check`, targeted tests, and the commands recorded in the evidence register

This section records what was verified and what remains unverified. A designed
case is not an executed test. A pass requires reproducible execution with
environment, revision, input/data source, result, and evidence
([DEC-007](../decisions/DEC-007-testing.md)).

## Documents

- [Test plan](test-plan.md): levels, priorities, and evidence rules.
- [Test catalog](test-catalog.md): deferred scenario index and coverage boundary.
- [Evidence register](evidence-register.md): dated repository evidence.
- [Release evidence](release-evidence-2026-12-09.md): a historical local run,
  not a current readiness claim.

Evidence is scoped to the behavior actually executed. It must not claim
clinical validity, production readiness, or external security assurance.
