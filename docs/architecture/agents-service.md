# Agents service

**Status:** Phase 4 scaffolding only
**Ticket:** #151
**Scope:** Independent service boundary for future human-reviewed LangGraph
agents

`apps/agents` is an independent uv workspace member. It exposes only the
versioned health and readiness seams at this stage:

- `GET /api/v1/agents/health`
- `GET /api/v1/agents/ready`

The service owns its Python project, tests, and OpenAPI export. Its checked
contract is stored at `packages/agents-contract/openapi.json`; the agents
drift-check runs the same generated-artifact `git diff --exit-code` pattern as
the TypeScript SDK contract.

The root Turbo tasks invoke API, agents, and web work together. The scaffolding
contains no graphs, tool nodes, API client, filesystem mutation capability, or
external integration. Those concerns require the separately ticketed Phase 4
work and remain disabled until their human-review boundaries are implemented.
