# SDD Specification — Inventory and Risk MVP

**Status:** MVP baseline approved for planning; not published on GitHub
**Scope:** Executable MVP

> **Handoff status:** `blocked` until the approved benchmark and formal baseline
> approval are complete.

## Problem

Users need to record inventory by medicine and care site, validate data
loads, detect stockout risk, and manage alerts with auditable evidence.

## Objectives

- Record current inventory without duplicating the medicine–center combination.
- Validate imported data before persisting it.
- Train/evaluate a reproducible ML model with synthetic or authorized public data
  and retain a deterministic baseline as a fallback.
- Manage alerts within the authorized scope.
- Maintain traceability of actor, source, version, and status.

## Stories and Criteria

### US-01 — Import Data

As an administrator, I want to upload an inventory dataset so that I can
validate it and learn about errors before applying it.

- AC-01: schema and types are validated.
- AC-02: nonexistent references, duplicates, and invalid quantities are detected.
- AC-03: a rejected load does not modify current inventory.
- AC-04: the load preserves provenance, version, and status.

### US-02 — Evaluate Risk

As a pharmacist, I want to view the risk of current inventory.

- AC-05: the evaluation uses a versioned, reproducible model or the documented
  deterministic fallback.
- AC-06: each prediction records level, probability, configurable horizon,
  model, version, dataset, and limitations.
- AC-06a: the experiment records temporal splits, leakage controls, and
  precision, recall, F1, confusion matrix, and PR-AUC when applicable.
- AC-06b: if the ML model is unavailable, the system can use
  `baseline-rules-1`, recording the degradation as
  `FALLBACK_DETERMINISTA`, its cause, version, and `traceId`.
- AC-06c: each result records origin, version, dataset/experiment, horizon,
  timestamp, and `traceId`; recalculation creates a new result.
- AC-06d: the MVP records quality, distribution, and comparison against a
  reference to detect controlled changes in data or performance.
- AC-06e: approved ML results include an operational explanation, influential
  variables, horizon, limitations, and origin, without asserting causality.
- AC-06f: no ML result or fallback automatically executes a clinical action,
  organization-provided replenishment, or irreversible mutation; every action requires
  authorized human review and auditing.
- AC-06g: domain events and human decisions are recorded as append-only
  audit events, with `traceId` and verifiable integrity.
- AC-06h: audit queries respect role and scope; an unauthorized query is
  rejected and is also recorded.
- AC-06i: the system can deactivate a defective model, notification system, or
  integration through an authorized action, apply the fallback or safe state,
  and record the operation.
- AC-07: reevaluation does not duplicate active alerts.

### US-03 — Manage Alerts

As a pharmacist, I want to acknowledge and resolve alerts.

- AC-08: only authorized roles can change statuses.
- AC-09: each transition records the actor, previous status, new status, and comment.
- AC-10: closed alerts cannot be modified.

### US-04 — Simulated Integration

As an operator, I want to test an external source without yet depending on SALMI.

- AC-11: the simulated adapter conforms to the integration port.
- AC-12: failures do not silently modify inventory.
- AC-13: each synchronization records the source, result, and error.
- AC-14: simulated notifications record the attempt, result, error, and retry
  without sending organization-provided messages.

## MVP Non-Goals

- Claim clinical accuracy or organization-provided validity without documented data and
  evaluation.
- Connect to real SALMI without an authorized technical contract.
- Notify real organization-provided channels.
- Replace clinical or human supply decisions.
