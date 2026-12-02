# ADR-014 — Verifiable Backup and Recovery

**Status:** Accepted as design; numerical objectives pending
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Decision

The system must provide backup, verified restoration, and failure recovery.
Each environment will define RPO/RTO, retention, encryption, access, and
restoration testing. A backup is not considered valid until its ability to be
restored has been verified.

## Consequences

- Operations must retain evidence of backups and restorations.
- Recovery tests must not modify production data without authorization.
- The local MVP will have a documented procedure and must not be presented as
  production capability.
