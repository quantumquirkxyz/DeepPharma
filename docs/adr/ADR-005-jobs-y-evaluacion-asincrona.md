# ADR-005 - Jobs for asynchronous evaluation and heavy processing

**Estado:** Accepted (local extension implemented; production broker deferred)
**Fecha:** 2026-11-25
**Decisor:** Pending architecture approval

## Context

Risk evaluation, preprocessing, and future training may process many records and
must not block the API or depend on a long-running HTTP request.

## Decision

Two seams coexist:

1. **Synchronous MVP evaluation.** Risk evaluation runs synchronously and under
   control, with explicit size/time limits and run states `PENDIENTE`,
   `EJECUTANDO`, `COMPLETADO`, and `FALLIDO`.
2. **Local durable job extension (implemented, issue #67).** A single-host
   SQLite queue provides durable job identity, leases with expiry recovery,
   bounded retries (`PENDIENTE`, `EJECUTANDO`, `REINTENTANDO`, `COMPLETADO`,
   `FALLIDO`, `CANCELADO`), explicit cancellation, and one committed effect per
   `(scope, job_type, idempotency_key, payload_fingerprint)` with an
   `Idempotency-Key` request header. Job, run and trace identifiers are
   persisted; evidence exposes payload keys and fingerprints, never payload
   values.

The local extension does not replace the synchronous contract for existing
endpoints and does not claim distributed delivery.

## Deferred scope

A production broker, multi-host delivery guarantees, cooperative cancellation of
running jobs, and automatic retry backoff remain `<<diferido>>`. They require
broker infrastructure, exactly-once semantics across hosts, and operational
observability that this repository does not yet provide.

## Consequences

- Current diagrams distinguish actual, accepted-local, and deferred elements.
- The local extension requires job persistence, retries and observability.
- Long-running handlers must renew their lease; a lease that expires while a
  handler still runs can allow a second attempt, so handlers that perform
  external side effects must also be idempotent until the deferred broker
  provides stronger guarantees.
- Follow-up 3 uses the extension to reason about failure and publication without
  claiming deployed production infrastructure.
