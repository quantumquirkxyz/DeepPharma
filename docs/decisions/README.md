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
# DEC-NNN: Title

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
| [DEC-001](DEC-001-documentation-authority.md) | Documentation authority |
| [DEC-002](DEC-002-product-boundary.md) | Product boundary |
| [DEC-003](DEC-003-data-policy.md) | Data policy |
| [DEC-004](DEC-004-modular-architecture.md) | Modular architecture |
| [DEC-005](DEC-005-api-versioning.md) | API versioning |
| [DEC-006](DEC-006-authorization.md) | Authorization |
| [DEC-007](DEC-007-testing.md) | Testing |
| [DEC-008](DEC-008-operations.md) | Operations |
