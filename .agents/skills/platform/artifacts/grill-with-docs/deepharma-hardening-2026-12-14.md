# DeepPharma Hardening Refinement

## Objective

Prioritize a P0/P1 hardening cycle before expanding inventory, forecasting, or external integrations.

## Confirmed decisions

- DeepPharma is the product; Quirk Skills is tooling.
- Fix confirmed functional and transactional defects first.
- Validate PostgreSQL with disposable Compose evidence.
- Reject and reload stale inventory updates; never overwrite automatically.
- Guarantee one effective risk evaluation per valid idempotency key, including concurrency.

## Evidence

- `DP-001`: web inventory updates omit `expected_version`.
- `DP-002`: risk idempotency claim is recorded after result effects are committed.
- `DP-003`: inventory filters and limits are applied after materialization.
- `DP-004`: public route exceptions use prefix matching.
- `DP-005`: PostgreSQL behavior requires reproducible execution evidence.
- GitHub comparison: OpenLMIS supports explicit stock events and validators; DHIS2 supports layered test/environment gates; DeepAR demonstrates explicit model workflow states but is archived and cloud-coupled.

## Next consumer

Create a traceable remediation plan, then implement with regression tests. Do not create normative ADRs until the decisions are reviewed through the documentation workflow.
