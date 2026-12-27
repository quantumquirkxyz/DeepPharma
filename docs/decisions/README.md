# Technical Decisions

- Status: Accepted
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: Decision record format and index for accepted technical decisions
- Verification: `npm run docs:check` validates decision indexing, metadata, and links.

This directory is the decision record surface for DeepPharma. Existing
historical records are not retained. These decisions are derived from the
current project context and approved product decisions.

## Required format

```markdown
# ADR-NNN: Title

- Status: Proposed | Accepted | Superseded | Rejected
- Date: YYYY-MM-DD
- Owner: ...

## Context
## Decision
## Consequences
## Alternatives considered
## Verification
```

Only `Accepted` decisions are normative. Each decision covers one stable
technical choice and must not silently expand the product boundary in
`CONTEXT.md`.

## Accepted decisions

| Decision | Topic |
|---|---|
| [ADR-001](ADR-001-documentation-authority.md) | Documentation authority |
| [ADR-002](ADR-002-product-boundary.md) | Product boundary |
| [ADR-003](ADR-003-data-policy.md) | Data policy |
| [ADR-004](ADR-004-modular-architecture.md) | Modular architecture |
| [ADR-005](ADR-005-api-versioning.md) | API versioning |
| [ADR-006](ADR-006-authorization.md) | Authorization |
| [ADR-007](ADR-007-testing.md) | Testing |
| [ADR-008](ADR-008-operations.md) | Operations |
| [ADR-009](ADR-009-web-platform-first-release.md) | Web platform first-release boundary |
