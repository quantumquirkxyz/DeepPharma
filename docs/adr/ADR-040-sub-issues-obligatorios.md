# ADR-040 — Mandatory sub-issues for the hierarchy

**Status:** Accepted for the tracker
**Date:** 2026-11-25
**Decision maker:** Project owner

## Decision

Each Sub-Spec will be a native sub-issue of its Parent Spec, and each Ticket will
be a native sub-issue of its Sub-Spec. The Issue hierarchy will be the source of
truth for the parent-child relationship.

If GitHub's available capacity or depth does not allow the agreed hierarchy to
be represented, publication will be blocked. It will not be silently replaced
with Markdown lists, titles, or informal links.

## Consequences

- Publication must first verify sub-issue capacity.
- Each Issue will also retain textual references to the Parent Spec and
  Sub-Spec for human traceability.
- `blocked_by` dependencies are modeled separately; being a child does not imply
  being blocked.
