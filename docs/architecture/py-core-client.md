# Shared Python API client

**Status:** Phase 4 Ticket #152
**Scope:** Typed transport used by future agents graph tool nodes

`packages/py-core` is the single HTTP boundary for Python callers of
`apps/api` and, going forward, `apps/agents`. It exposes typed models for
predictions, alerts, dataset validation results, and token responses. The
models are contract-checked against the checked OpenAPI artifacts before the
client is considered valid.

Authentication uses the API's bearer token contract. `login()` posts the
existing form-encoded `/api/v1/token` request and stores the returned bearer
token for subsequent calls. Every request carries `X-Trace-Id` and
`X-Correlation-Id`; callers may provide a `RequestContext`, otherwise both
identifiers are generated.

Retries are bounded and limited to transient statuses and transport failures.
Read operations can retry. Write operations, such as dataset validation, retry
only when the caller supplies an `Idempotency-Key`, which is forwarded
unchanged. The client does not contain graph-specific logic or direct database
access.
