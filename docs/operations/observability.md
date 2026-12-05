# Observability Design

**Status:** Production design proposed for planning; not deployed and not validated in production; numeric SLOs pending measurement.

## Signals

| Signal | Content | Use |
|---|---|---|
| Logs | event, level, anonymized actor, `traceId`, duration, result | diagnosis |
| Metrics | requests, errors, latency, rows, jobs, alerts | capacity and health |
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

## Do Not

- log secrets;
- log sensitive data without classification;
- present a development metric as a production SLO;
- close an incident without evidence.
