# Physical Data Model

**Status:** Technical proposal; pending architecture approval.

## Proposed physical rules

- All entities have a stable primary key.
- Relationships use foreign keys and explicit constraints.
- `inventario_actual` is unique per medicine and center.
- `stock_actual` is a non-negative integer in the MVP.
- Histories and management records are append-only.
- Inventory, alert, and prediction queries require indexes by center, status,
  entity, and date.
- Large datasets must not depend indefinitely on a single JSON file;
  the partitioning or object-storage decision depends on measurements and retention.

## Candidate indexes

| Table | Index | Rationale |
|---|---|---|
| `inventario_actual` | `(centro_salud_id, medicamento_id)` | operational query |
| `registro_inventario` | `(inventario_id, registrado_en)` | history |
| `predicciones_riesgo` | `(inventario_id, generado_en)` | latest prediction |
| `alertas_desabastecimiento` | `(estado, nivel, creada_en)` | alert queue |
| `gestion_alerta` | `(alerta_id, gestionada_en)` | audit |
| `conjuntos_datos` | `(fuente, version, recibido_en)` | provenance |
| `experimentos` | `(conjunto_datos_id, creado_en)` | reproducibility |
| `modelos` | `(estado, creado_en)` | lifecycle |

## Pending approval

- final physical types;
- measured indexes;
- retention and archiving;
- data classification;
- strategy for large datasets;
- migration and rollback per environment.
