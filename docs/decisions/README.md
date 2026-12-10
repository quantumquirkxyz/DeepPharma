# Technical Decisions

- Status: Accepted
- Date: 2026-12-10
- Owner: Project maintainer

This directory is the new decision record surface for DeepPharma. Existing ADR
files were intentionally removed as part of the documentation rebuild. New
records are created from current project context rather than migrated history.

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
