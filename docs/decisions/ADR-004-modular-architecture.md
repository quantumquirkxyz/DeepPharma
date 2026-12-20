# ADR-004: Modular architecture

- Status: Accepted
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: Application structure
- Verification: Run the architecture checks and `npm test`.

## Context

The MVP needs clear seams and low operational complexity.

## Decision

DeepPharma uses a modular monolith with explicit domain, application,
 persistence, adapter, API, and web boundaries. External sources and future
workers are adapters or deferred seams rather than hidden dependencies.

## Consequences

Modules remain testable locally while deployment stays simple. Distributed
service and production integration guarantees are not claimed.

## Alternatives considered

Microservices and a database-centric design add operational coupling before the
product boundary requires it.

## Verification

Architecture documentation and module-level tests must agree with these seams.
