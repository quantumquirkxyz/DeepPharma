# ADR-007 — Alembic as Schema Authority

**Status:** Accepted
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Context

The project contains Alembic migrations, and the current startup process also
uses `Base.metadata.create_all`. Having two authorities can conceal drift and
create different schemas across environments.

## Proposed Decision

Alembic will be the sole authority for creating and modifying the schema. The
application will not execute `create_all` at startup. Deployment will:

1. validate configuration;
2. apply migrations;
3. start the API/worker;
4. run health/readiness checks.

## Consequences

- Greater reproducibility.
- Tests will use migrations or explicit fixtures.
- Local development will require a documented initialization command.
