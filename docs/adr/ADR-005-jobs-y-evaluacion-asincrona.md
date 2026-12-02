# ADR-005 - Jobs for asynchronous evaluation and heavy processing

**Estado:** Accepted with deferred scope
**Fecha:** 2026-11-25
**Decisor:** Pending architecture approval

## Context

Risk evaluation, preprocessing, and future training may process many records and
must not block the API or depend on a long-running HTTP request.

## MVP contract

The current MVP runs evaluation synchronously and under control, with explicit
size/time limits. Its only run states are `PENDIENTE`, `EJECUTANDO`,
`COMPLETADO`, and `FALLIDO` when applicable. The service seam is documentary;
no scheduler, queue, worker, `idempotencyKey`, or asynchronous job execution is
implemented.

## Conceptual extension

A future scheduler/queue/worker may add idempotent jobs (`idempotencyKey`),
persisted progress and errors, separate status queries, and states
`COMPLETADA_CON_LIMITACIONES` and `BLOQUEADO`. This is a `<<propuesto>>`
/`<<diferido>>` planning extension only: it does not assert deployed
asynchronous infrastructure or replace the MVP synchronous contract.

## Consequences

- Current diagrams distinguish actual/proposed/deferred elements.
- The extension requires job persistence, retries and observability.
- Follow-up 3 uses the extension to reason about failure and publication without
  claiming implementation.
