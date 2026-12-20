# DeepPharma Ticket Dry Run

This is a `to-tickets` dry run for approved RequirementsArtifact parents #49-#58 and the approved architecture/design handoff. No tracker mutation is authorized or performed.

## Proposed Tickets

1. **T01 Freeze the evidence-pinned baseline** (M0, parent #49, blocked by none): reproducible baseline manifest, evidence classification and rollback boundary.
2. **T02 Enforce governance metadata and Skills parity** (M1, parent #50, blocked by T01): metadata governance and canonical/compatibility parity checks.
3. **T03 Close requirements traceability for continuity states** (M2, parent #51, blocked by T02): requirement-to-evidence matrix with CU-03/CU-04 continuity states.
4. **T04 Expose the layered execution-plane seam** (M3, parent #52, blocked by T03): verified modular-monolith boundaries and job semantics.
5. **T05 Publish versioned API and domain-state contracts** (M4, parent #53, blocked by T04): `/api/v1`, structured errors, idempotency and typed states.
6. **T06 Deliver scoped inventory through the modular backend** (M5, parent #54, blocked by T05): authorized inventory read path with provenance and audit.
7. **T07 Run an auditable risk and alert lifecycle** (M5, parent #54, blocked by T05, T06): deterministic fallback risk and alert transitions.
8. **T08 Render transparent inventory and alert review states** (M6, parent #55, blocked by T06, T07): accessible frontend review slice.
9. **T09 Reproduce a validated data and ML run** (M7, parent #56, blocked by T05): provenance, temporal validation, leakage checks and reproducible metrics.
10. **T10 Operate idempotent durable jobs** (M7, parent #56, blocked by T09): submit/status/result/cancel with recovery and idempotency.
11. **T11 Enforce deny-by-default security and audit** (M8, parent #57, blocked by T06, T10): scope authorization, redaction and append-only audit.
12. **T12 Prove backup, restore and rollback safety** (M8, parent #57, blocked by T11): verified migration/restore and kill-switch rehearsal.
13. **T13 Gate the release candidate with complete evidence** (M9, parent #58, blocked by T08, T10, T12): full release gate and explicit deferred institutional decisions.

Each ticket has its full acceptance criteria, validation, risks, parent, labels, milestone, project field, source evidence and blocker edges in `ticket-artifact.json` and its corresponding `issues/TNN-*.md` file.

## Edge Policy

Edges represent only a real seam prerequisite. M7 data validation can start after contracts, independently of inventory; M8 security waits for both a data path and durable jobs; release waits for frontend, jobs and operational rollback evidence. No institutional blocker is attached because the approved handoff limits it to production/release claims.

## Approval Gate

This artifact is intentionally `draft` and `dryRun: true`. Before publication, approve or revise the granularity and blocker edges. Parent issues #49-#58 must remain unmodified.
