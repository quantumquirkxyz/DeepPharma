# Product glossary

- Status: Accepted
- Date: 2026-12-23
- Owner: Project maintainer
- Scope: Terms introduced or confirmed for the first web-platform release
- Verification: Review against `CONTEXT.md`, `ADR-009` and the approved product requirements.

## Operational User

A user who consults authorized inventory, reviews operational risk signals and
manages alerts within assigned health-centre scope.

## Supervisor / Pharmacy Manager

A user who supervises one or more authorized health centres, reviews operational
alerts, consults histories and validates operational actions.

## System Administrator

A user who manages users, roles, catalogues and global configuration. This role
does not make clinical decisions or train scientific models.

## Operational signal

An auditable result describing an operational inventory condition, including its
level, origin, horizon and limitations. It is not a diagnosis, treatment
recommendation or source of clinical truth.

## Work-oriented dashboard

The authenticated home screen prioritized around pending alerts, stale
inventory, indeterminate signals and recent actions. Summary metrics provide
context but are not the primary interaction.

## Authorized scope

The set of health centres, regions or operations a user is permitted to access.
All data access is denied by default outside this scope.

## First release

The initial complete web-platform slice containing the public landing page,
authentication, dashboard, inventory consultation, alert review and auditable
history. It excludes real external integrations, external notifications,
clinical decisions and production claims.
