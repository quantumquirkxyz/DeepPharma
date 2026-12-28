# Dataset validation agent

**Status:** Phase 4 pilot, Ticket #154
**Scope:** Human-reviewed validation of persisted dataset submissions

`apps/agents` builds a fresh typed LangGraph `StateGraph` for each request.
The graph has a proposal node, a validation node, and a summary node. The first
invocation stops after the proposal and calls no transport. It creates a unique
UUID `proposal_id` in a short-lived server-side proposal store. Only a separate
follow-up invocation carrying that `proposal_id` and `approval=true` reaches
`ApiClient.validate_dataset()` from `packages/py-core`; the graph does not
import the API application, access the database, or use a direct HTTP transport.

The graph has one explicit write operation:

- `POST /api/v1/datasets/validate`

The agent request requires `idempotency_key`. The first request omits
`proposal_id` and returns `actionStatus=PROPOSED`,
`estado=PENDIENTE_APROBACION`, and the generated `proposalId`; its payload and
key expire after five minutes. A separate request must repeat the payload
exactly with that `proposal_id` and `approval=true`. Unknown, expired, or
mismatched proposals are rejected without transport calls. Only a matching
approval calls the persisting endpoint and returns `actionStatus=PERSISTED`.
The API also requires and persists `Idempotency-Key`, so retries replay the
original validation result instead of creating a second dataset record. The
graph passes the incoming `RequestContext` unchanged to the typed client,
preserving `X-Trace-Id` and `X-Correlation-Id` across the agents/API boundary.

Approved validation persists a dataset record, including rejected records and
row-level error details, but it does not mutate inventory when validation
errors exist. This is intentionally human-in-the-loop: the graph explains the
proposed action before approval, then explains each row error and marks
`human_review_required=true`; a human must decide
whether to correct and resubmit the source. Even a valid submission is not
treated as authorization for operational use, so the response keeps the
human-review flag and `inventory_mutated=false`. This separates durable
validation evidence from operational inventory changes and avoids an
autonomous agent making a clinical supply decision.

The checked agents OpenAPI artifact includes
`POST /api/v1/agents/dataset-validation`. The integration test invokes the
real graph against the real API FastAPI application through `packages/py-core`
and verifies the correlated trace IDs.
