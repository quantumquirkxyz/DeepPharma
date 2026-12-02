# ADR-005 — Jobs for asynchronous evaluation and heavy processing

**Estado:** Accepted with deferred scope
**Fecha:** 2026-11-25
**Decisor:** Pending architecture approval

## Context

Risk evaluation, preprocessing, and future training may process many records and
must not block the API or depend on a long-running HTTP request.

## Decision

The MVP will run training and evaluation synchronously and under control, with
explicit size and time limits. A service seam will be maintained so that a
worker can be introduced later. Job-based separation with:

- idempotent request;
- status `PENDIENTE`, `EJECUTANDO`, `COMPLETADO`, `FALLIDO`;
- persisted progress and error;
- worker separate from the web process;
- creation and status-query endpoint.

is deferred to a later evolution and is not an initial infrastructure
requirement.

## Consequences

- Better isolation between the API and processing.
- Requires job persistence, retries, and observability.
- The MVP must declare size and time limits while the worker does not exist.
