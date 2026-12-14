# Documentation Policy

- Status: Accepted
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: All maintained project documentation
- Verification: `npm run docs:check` validates metadata, links, and the manifest.

## Purpose

This policy keeps DeepPharma documentation discoverable, stable, reviewable,
and aligned with Open Source contributor needs.

## Information architecture

Documentation follows four Diataxis modes:

- tutorials for guided learning;
- guides for task completion;
- reference for stable contracts;
- explanation for concepts and trade-offs.

Architecture, decisions, operations, and quality are supporting areas that use
the same ownership and lifecycle rules.

## Normative authority

Only `CONTEXT.md`, accepted decisions, accepted contracts, accepted
requirements, and accepted security or operations policies are normative.
Implementation must conform to normative documentation. A contradiction is an
implementation defect until the normative document is changed.

## Lifecycle

Documents use `Draft`, `Proposed`, `Accepted`, `Deprecated`, `Superseded`, or
`Rejected`. Only `Accepted` documents are normative. Deprecated, superseded,
and rejected documents are removed from the public active tree rather than
maintained as a historical archive.

## Ownership

Each normative document names an owner. The project maintainer may own multiple
areas, but ownership must remain explicit.

## Change control

Documentation changes use Pull Requests. Changes to context, decisions,
contracts, requirements, architecture, security, or operations require explicit
review. Incompatible changes must include impact, migration, rollback, and
verification information.

## Language and sources

Persisted documentation is written in English. External books and other
third-party material are local-only reference material and are not copied into
the repository or treated as project authority.
