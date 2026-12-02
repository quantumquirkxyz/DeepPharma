# ADR-001 — Layered modular monolith

**Status:** Accepted
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Context

DeepPharma integrates inventory, data, prediction, alerts, a dashboard, and
academic evaluation. The first MVP requires traceability and reproducible
deployment with limited operational complexity.

## Proposed decision

Use a layered modular monolith:

- presentation;
- application;
- domain;
- infrastructure;
- data/ML through internal contracts;
- adapters for external sources.

## Alternatives

- Microservices: premature operational complexity for the MVP.
- Serverless: introduces platform decisions outside the current scope.
- Core logic in the database: increases coupling and makes testing more
  difficult.

## Consequences

The proposal reduces initial complexity and facilitates traceability, but
requires modular discipline, API boundaries, workers for future workloads, and
an explicit scaling policy.

## Acceptance condition

The proposal will become the baseline only after the following are finalized:

- RUP views;
- API contracts;
- data, indexes, and retention;
- scope-based authorization;
- workers/jobs;
- deployment and migrations;
- measurable quality scenarios.
