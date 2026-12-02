# Logical Data Model

**Version:** 0.1
**Status:** Architectural proposal under refinement
**Source:** glossary, use cases, data view, and traceability

## Main entities

| Entity | Purpose |
|---|---|
| `Usuario` | Identity and access |
| `Rol` | Authorized capabilities |
| `CentroSalud` | Operational scope |
| `Medicamento` | Medicine catalog |
| `InventarioActual` | Current state by medicine and center |
| `RegistroInventario` | Update history |
| `ConjuntoDatos` | Received and versioned dataset |
| `Experimento` | Training/evaluation run |
| `Modelo` | Versioned predictive artifact |
| `PrediccionRiesgo` | Inference result |
| `AlertaDesabastecimiento` | Actionable operational condition |
| `GestionAlerta` | Alert action history |
| `FuenteIntegracion` | External configuration and provenance |

## Integrity rules

- `InventarioActual` identifies a medicine and a center.
- `RegistroInventario` does not delete history.
- `PrediccionRiesgo` references the model and version used.
- `AlertaDesabastecimiento` references a prediction or operational condition.
- `GestionAlerta` retains the actor, previous status, new status, and date.
- `ConjuntoDatos`, `Experimento`, and `Modelo` retain versions and provenance.
- An `Experimento` records configuration, seed, metrics, limitations, and a
  reference to the dataset.
- A `Modelo` is not enabled for inference merely because it was trained;
  evaluation and explicit approval are required.
- `FuenteIntegracion` does not store secrets in plain text.

## Open items

- Define physical keys and types.
- Define normalization.
- Define indexes.
- Define the retention policy.
- Define migrations.
