# Reproduce a validated data and ML run

## Metadata
- Parent: #56
- Labels: `ready-for-agent`, `enhancement`
- Milestone: M7 Datos ML y Jobs
- Project: #32
- Blocked by: T05

## What It Delivers
Synthetic/public/authorized run with immutable provenance, temporal validation, leakage checks and reproducible metrics.

## Acceptance Criteria
- [ ] Evidence records dataset, schema, configuration, seed, environment, digest and metrics.
- [ ] Temporal and leakage violations fail deterministically.
- [ ] Fallback, model metrics and availability claims stay separate.

## Validation
Run fixture twice and compare digests; run invalid temporal/leakage fixtures.

## Risks and Evidence
No institutional generalization or clinical validity claim. Evidence: `requirements-m7-2026-12-05`, approved handoff.
