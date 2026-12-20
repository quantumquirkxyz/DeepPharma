# ADR-001: Documentation authority

- Status: Accepted
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: Maintained project documentation
- Verification: `npm run docs:check` verifies decision indexing and local links.

## Context

The repository needs one durable source of truth without retaining obsolete
decision archives or external legacy source authority.

## Decision

`CONTEXT.md` defines identity and product limits. `docs/decisions/` contains
accepted technical decisions. Accepted contracts, requirements, security
policies, and operations policies are normative within their areas. Other
documentation is informative.

## Consequences

Contradictions with accepted documentation are implementation defects. Superseded
or rejected decisions are removed from the active documentation tree.

## Alternatives considered

Keeping the deleted ADR archive would preserve conflicting authority.

## Verification

`npm run docs:check` verifies decision indexing and local links.
