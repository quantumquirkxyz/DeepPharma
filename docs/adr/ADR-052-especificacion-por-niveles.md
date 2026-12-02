# ADR-052 — Layered Specification

**Status:** Accepted for the SDD/tracker workflow
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Decision

Each Parent Spec will first be published through `to-spec` with a valid,
approved, non-stale `RequirementsArtifact`. After the Parent Spec is approved,
its Sub-Specs will be derived under the same requirements contract and linked
through native sub-issues.

`to-tickets` will generate Tickets only after the corresponding Sub-Spec is
concrete, approved, and has a valid architecture/design handoff.

## Consequences

- The remote hierarchy preserves provenance at each level.
- Tickets are not created from a conversation without an approved spec.
- Each level can have its own criteria, risks, and evidence.
