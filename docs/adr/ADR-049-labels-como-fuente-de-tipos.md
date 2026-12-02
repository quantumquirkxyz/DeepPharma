# ADR-049 — Labels as the canonical source of types

**Status:** Accepted for use in the tracker
**Date:** 2026-11-25
**Decision maker:** Project owner

## Decision

The `type:spec`, `type:sub-spec`, and other `type:*` labels will be the
canonical source for classifying work items. If GitHub provides native Issue
Types, they will be used only when an exact mapping exists and they do not
introduce a second semantic layer.

Two contradictory classifications will not be assigned automatically to the
same Issue or PR.

## Consequences

- The local taxonomy remains portable and verifiable.
- The dry-run must check the availability and compatibility of Issue Types.
- Labels remain mandatory even when partial native support exists.
