# ADR-012 — Reproducible local deployment

**Status:** Accepted
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Decision

The MVP will have a reproducible local environment using Docker/Compose with web,
API, and database services. Alembic migrations will run as an explicit step.
No production platform is being established yet, and local results will not be
presented as evidence of production availability.

## Consequences

- The team will be able to run a consistent setup.
- Secrets are provided per environment and are never included in Compose.
- Local configuration must be distinguished from production configuration.
- CI can reuse the same environment for integration tests.
