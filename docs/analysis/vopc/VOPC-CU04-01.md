# VOPC-CU04-01 — Critical alert query

**Composite scenario:** `ESC-CU04-01`
**Traced subflows:** `ESC-CU04-03` detail, `ESC-CU04-04` review registration
**Use case:** `CU-04`
**Status:** conceptual model aligned with F2

## BCE participants

| Participant | Stereotype | Responsibility |
|---|---|---|
| `VistaDashboardAlertas`, `VistaDetalleAlerta` | Boundary | Capture filters/context and show the list, detail, confirmation, or error |
| `ControladorAlertas` | Control | Coordinate view requests without directly accessing entities; carry `ActorContexto` |
| `ServicioAlertas`, `ServicioPriorizacionAlertas` | Service | Authorize by scope, validate DEC-006, apply pending/provisional priority, and decide whether to persist |
| `RepositorioAlertas`, `RepositorioRevision` | Repository | Query results/detail and persist only authorized, valid reviews |
| CU-04 entities | Entity | Alerts, prediction, inventory, medicine, center, review, and user |

## Constraints

- `InventarioActual` participates in the detail and provides `ACTUAL` or `DESACTUALIZADO` coverage/state.
- `risk_origin` is `MODELO_ML` or `FALLBACK_DETERMINISTA`; `EstadoResultado` is independent.
- `ActorContexto` carries identity, `RolUsuario`, and authorized scope; the variants are `ACT-02` Pharmacist and `ACT-05` Pharmacy Administrator, without inventing permissions.
- The review records `estadoAnterior`, `estadoNuevo`, actor, date, and note in `ConfirmacionRevision`.
- The transition is validated against scope authorization and DEC-006. When valid, `RepositorioRevision.guardarRevision` returns `PersistenciaRevision[confirmada]` and a confirmation is shown.
- When invalid or unauthorized, it returns `ConfirmacionRevision[rechazada]`, shows an error, and neither invokes nor persists `RevisionAlerta`. `REVISADA` does not exist.

## Operations and flow

| Operation | Canonical flow | Authorization data |
|---|---|---|
| `consultar` | `VistaDashboardAlertas → ControladorAlertas → ServicioAlertas → RepositorioAlertas` | `FiltrosAlerta, ActorContexto` at entry; the service validates scope before `obtenerPorFiltros` |
| `obtenerPorId` | `VistaDetalleAlerta → ControladorAlertas → ServicioAlertas → RepositorioAlertas` | `UUID, ActorContexto`; the service revalidates scope before querying detail/evidence |
| `registrarRevision` | `VistaDetalleAlerta → ControladorAlertas → ServicioAlertas → RepositorioRevision` | `DatosRevision, ActorContexto`; validates scope authorization and the DEC-006 transition before reading state and saving |

`ActorContexto` identifies the actor, their `RolUsuario`, and authorized scope.
`ACT-02` (Pharmacist) and `ACT-05` (Pharmacy Administrator) are explicit
variants of the same contract; their permissions apply only to the received
scope, without assuming equivalent privileges.

During review, `ServicioAlertas` executes `validarAutorizacionPorAmbito` and
`validarTransicionADR018` before
`RepositorioRevision.guardarRevision(RevisionAlerta, ActorContexto)`. The
authorized branch returns `PersistenciaRevision[confirmada]` and confirmation;
the invalid or unauthorized branch returns an error and does not persist.
Coverage and probability remain secondary criteria while the candidate priority
criterion is pending validation.
