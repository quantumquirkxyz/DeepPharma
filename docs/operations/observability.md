# Observability

- **Status:** Accepted
- **Owner:** Project maintainer
- **Date:** 2026-12-10
- **Scope:** Local logs, health checks, metrics, and audit events
- **Verification:** `apps/api/tests/test_observability.py` and `apps/api/tests/test_security_hardening.py`

## Signals

| Signal | Required content | Purpose |
|---|---|---|
| Logs | JSON event, level, redacted fields, correlation ID, `traceId`, duration, result | Diagnosis |
| Metrics | In-process requests, errors, latency, status codes, workflow counts | Local health |
| Health | `/health`, `/ready`, `/health/readiness` | Liveness and dependency state |
| Audit | Actor, action, scope, previous/new state, source | Accountability |

`ObservabilityMiddleware` supplies `X-Correlation-Id` and `X-Trace-Id`.
`/health` is liveness; readiness checks the database and returns `503` when
the dependency is unavailable. Compose rotates local JSON logs. The worker
health check covers process/readiness state, not a durable monitoring service.

## Rules

- Never log secrets, bearer tokens, passwords, or unclassified sensitive data.
- Keep identifiers sufficient for diagnosis without copying payloads.
- Do not present a local metric as a production SLO.
- Link alerts and incident records to the relevant runbook.
- Close an incident only after evidence and verification are recorded.

Durable collectors, dashboards, alert thresholds, retention, and on-call
ownership are not configured here ([DEC-008](../decisions/DEC-008-operations.md)).
