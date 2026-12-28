# Risk triage agent

**Status:** Phase 4 pilot, Ticket #155
**Scope:** Read-only human-operator triage over API predictions and alerts

The risk-triage graph is a fresh LangGraph `StateGraph` per invocation with
typed `RiskTriageState`. Its nodes fetch data, prioritize active alerts, and
produce a deterministic human-review summary. State is passed explicitly
between nodes; no global run state or hidden mutation is used.

The graph has exactly two allowed operations:

- `GET /api/v1/predictions`
- `GET /api/v1/alerts`

Both calls go through `packages/py-core` and receive the request's
`RequestContext`. There is no tool registry, write-capable tool, alert
transition, inventory mutation, acknowledgement, dismissal, or publication
path in this graph. The response explicitly marks `read_only` and
`human_review_required`.

`POST /api/v1/agents/risk-triage` requires a bearer token, invokes the graph,
and returns the typed triage response. The checked agents OpenAPI artifact
includes this route. The integration test runs this route against the real
agents and API FastAPI applications, proving both read calls, one correlated
trace, and no mutating endpoint access.
