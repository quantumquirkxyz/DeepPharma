# Software Architecture Document

**Version:** 0.1
**Status:** MVP technical baseline; external decisions pending
**Methodology:** RUP
**Primary ADR:** `ADR-001-monolito-modular-en-capas.md`

## 1. Purpose

Describe the candidate DeepPharma architecture and its relationships to requirements, use cases, quality, and deployment.

## 2. Architectural goals

- Traceability between use cases and modules.
- High cohesion and low coupling.
- Data and model validation and reproducibility.
- Decoupled external integration.
- Role- and scope-based security.
- Automated testing capability.
- Reproducible deployment.

## 3. Constraints

- Compliance with the academic rubric.
- SALMI does not yet have a confirmed technical contract.
- The MVP must run with public, synthetic, or authorized data.
- Secrets and restricted data will not be published.

## 4. Architectural style

A layered modular monolith, with ports and adapters wherever isolation from external sources and models is required.

## 5. Candidate modules

- Identity and authorization.
- Inventory.
- Data ingestion and quality.
- ML training and evaluation.
- Inference and predictions.
- Alerts and notifications.
- Reports.
- Integrations.

## 6. RUP views

- **Use cases:** realizations `ESC-CU05-01` and `ESC-CU04-01`.
- **Logic:** domain, application, and interfaces.
- **Processes:** API, scheduled tasks, training, and inference.
- **Implementation:** monolith modules and contracts.
- **Deployment:** client, application, database, and model storage.
- **Data:** inventory, predictions, alerts, users, experiments, and models.

## 7. Status

The architecture remains a proposal. The consistency review is in
`architecture-baseline-review.md` and `api-data-security-consistency.md`. Its
approval will be decided through `grill-with-docs`.
