# ADR-039 — Requirements Area for the Work Hierarchy

**Status:** Accepted for the initial MVP workflow
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Decision

Parent Specs, Sub-Specs, and MVP Tickets will use `area:requirements` to keep
their membership in the requirements chain visible.

The `type:*` label will continue to express the nature of the work item:

- `type:spec` for Parent Specs;
- `type:sub-spec` for Sub-Specs;
- `type:feature`, `type:bug`, `type:architecture`, or another valid type for
  Tickets, as appropriate.

More detailed classification of modules, tests, or security will remain in the
body, criteria, references, and Project, rather than in another required area.

## Consequences

- The hierarchy can be filtered uniformly.
- Artificially splitting the requirements chain across areas is avoided.
- The `area:*` taxonomy can be expanded later through a separate decision.
