# SDD Plan — Inventory and Risk MVP

**Status:** Plan approved for ticket derivation; implementation requires
`status:ready` tickets

## Architecture

The layered modular monolith is retained:

- API/presentation;
- application;
- domain;
- persistence;
- integration adapters;
- synchronous reproducible ML pipeline and future jobs seam;

## Slices

1. **Import and validation:** dataset entities, load, validations, and error
   reporting.
2. **Transactional application:** apply only valid sets, and record provenance
   and audit data.
3. **Reproducible ML and risk:** prepare the dataset, train/evaluate the model,
   record the experiment, and retain the versioned baseline fallback.
4. **Alert management:** scaffolding/partial slice only; filters and persistence
   seams exist, but the complete ADR-018 state machine, visible per-state actions,
   transition enforcement, tests and reopening behavior are not implemented. The
   documentation remains conceptual and the relevant tests have not been executed.
5. **Simulated SALMI:** port, fixture adapter, and safe synchronization.
6. **Verification:** integration, traceability, documentation, and quality gates.

## Seams

- `DatasetValidator`: validation contract independent of FastAPI.
- `InventoryImportService`: validation and application transaction.
- `RiskEvaluator`: ML evaluation or versioned deterministic fallback.
- `ExperimentRunner`: reproducible, synchronous training/evaluation in the MVP,
  with a seam for later jobs.
- `TemporalEvaluator`: temporal splits, leakage controls, and metrics
  comparable with the fallback.
- `ExternalInventorySource`: port for SALMI and adapters.

## Data Strategy

Imported datasets are immutable. Applying data to inventory is performed only
from a valid set and records an actor and a source. Errors are queryable and are
not mixed with operational inventory.

## Risks

- The input contract may change: version the schema.
- Insufficient data: use synthetic fixtures and declare limitations.
- Large loads: start with explicit limits and measure before optimizing.
