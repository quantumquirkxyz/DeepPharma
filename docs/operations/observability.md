# Observability Design

**Status:** Non-invasive local baseline implemented and tested; production collection, ownership and numeric SLOs remain pending measurement.

## Signals

| Signal | Content | Use |
|---|---|---|
| Logs | JSON event, level, redacted fields, correlation ID, `traceId`, duration, result | diagnosis |
| Metrics | in-process requests, errors, latency, status codes and workflow counts | local capacity and health |
| Traces | API, persistence, import, ML, and adapters | causality |
| Audit | actor, action, previous/new status, source | compliance |

## Dashboards

- API and database health;
- validation/import;
- ML training/evaluation;
- alerts and transitions;
- external sources;
- security and authorization errors.

## Alerts

Thresholds must be approved after measurement. Rules must avoid duplicate alerts,
include context, and link to a runbook.

## Local Baseline

Compose uses the Docker `json-file` driver with 10 MiB maximum file size and
three retained files for PostgreSQL, API, and web containers. Uvicorn access logging is enabled in the API image. `ObservabilityMiddleware` adds `X-Correlation-Id` and `X-Trace-Id`; `/ready` evaluates the database check and returns `503` when it fails. No secret, bearer token, password, or institutional payload should be logged. The Compose worker has a health check, but queue depth and job latency are not exported as production metrics.

## Operational Boundary

The implementation is verified by the observability tests and the 98-test API suite. A production collector, durable metrics backend, dashboards, alert threshold approval, retention policy and on-call response are not configured.

## Do Not

- log secrets;
- log sensitive data without classification;
- present a development metric as a production SLO;
- close an incident without evidence.
