# Agents service

**Status:** Phase 4 pilot
**Tickets:** #151, #154
**Scope:** Independent service boundary for human-reviewed LangGraph agents

`apps/agents` is an independent uv workspace member. It exposes versioned
health/readiness seams and:

- `GET /api/v1/agents/health`
- `GET /api/v1/agents/ready`
- `POST /api/v1/agents/dataset-validation`

The service owns its Python project, tests, and OpenAPI export. Its checked
contract is stored at `packages/agents-contract/openapi.json`; the agents
drift-check runs the same generated-artifact `git diff --exit-code` pattern as
the TypeScript SDK contract.

The root Turbo tasks invoke API, agents, and web work together. The
dataset-validation graph is backend-only. Its one write operation is
`POST /api/v1/datasets/validate`, called exclusively through `packages/py-core`
only after a separate invocation supplies a matching short-lived `proposal_id`
and `approval=true`. The initial invocation creates the UUID proposal,
performs no transport call, and stores the payload/key for five minutes; both
invocations use the request trace/correlation context and required idempotency
key.
