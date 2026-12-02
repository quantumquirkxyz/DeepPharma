# VOPC-CU04-01 — Consulta de alertas críticas

**Escenario compuesto:** `ESC-CU04-01`
**Subflujos trazados:** `ESC-CU04-03` detalle, `ESC-CU04-04` registro de revisión
**Caso de uso:** `CU-04`
**Estado:** modelo conceptual alineado con F2

## Participantes BCE

| Participante | Estereotipo | Responsabilidad |
|---|---|---|
| `VistaDashboardAlertas`, `VistaDetalleAlerta` | Boundary | Capturar filtros/contexto y mostrar lista, detalle, confirmación o error |
| `ControladorAlertas` | Control | Coordinar solicitudes de vistas sin acceder directamente a entidades; transportar `ActorContexto` |
| `ServicioAlertas`, `ServicioPriorizacionAlertas` | Service | Autorizar por ámbito, validar ADR-018, aplicar prioridad pendiente/provisional y decidir si se persiste |
| `RepositorioAlertas`, `RepositorioRevision` | Repository | Consultar resultados/detalle y persistir solo revisiones autorizadas y válidas |
| Entidades CU-04 | Entity | Alertas, predicción, inventario, medicamento, centro, revisión y usuario |

## Restricciones

- `InventarioActual` participa en el detalle y aporta cobertura/estado `ACTUAL` o `DESACTUALIZADO`.
- `risk_origin` es `MODELO_ML` o `FALLBACK_DETERMINISTA`; `EstadoResultado` es independiente.
- `ActorContexto` transporta identidad, `RolUsuario` y ámbito autorizado; las variantes son `ACT-02` Farmacéutico y `ACT-05` Administrador de farmacia, sin inventar permisos.
- La revisión registra `estadoAnterior`, `estadoNuevo`, actor, fecha y observación en `ConfirmacionRevision`.
- La transición se valida contra autorización por ámbito y ADR-018. Si es válida, `RepositorioRevision.guardarRevision` retorna `PersistenciaRevision[confirmada]` y se muestra confirmación.
- Si es inválida o no hay permiso, retorna `ConfirmacionRevision[rechazada]`, se muestra error y no se invoca ni persiste `RevisionAlerta`. No existe `REVISADA`.

## Operaciones y recorrido

| Operación | Recorrido canónico | Datos de autorización |
|---|---|---|
| `consultar` | `VistaDashboardAlertas → ControladorAlertas → ServicioAlertas → RepositorioAlertas` | `FiltrosAlerta, ActorContexto` en la entrada; el servicio valida ámbito antes de `obtenerPorFiltros` |
| `obtenerPorId` | `VistaDetalleAlerta → ControladorAlertas → ServicioAlertas → RepositorioAlertas` | `UUID, ActorContexto`; el servicio revalida el ámbito antes de consultar detalle/evidencia |
| `registrarRevision` | `VistaDetalleAlerta → ControladorAlertas → ServicioAlertas → RepositorioRevision` | `DatosRevision, ActorContexto`; valida autorización por ámbito y transición ADR-018 antes de leer estado y guardar |

`ActorContexto` identifica al actor, su `RolUsuario` y el ámbito autorizado. `ACT-02` (Farmacéutico) y `ACT-05` (Administrador de farmacia) son variantes explícitas del mismo contrato; sus permisos se aplican únicamente al ámbito recibido, sin asumir equivalencia de privilegios.

En revisión, `ServicioAlertas` ejecuta `validarAutorizacionPorAmbito` y `validarTransicionADR018` antes de `RepositorioRevision.guardarRevision(RevisionAlerta, ActorContexto)`. La rama autorizada retorna `PersistenciaRevision[confirmada]` y confirmación; la rama inválida o sin permiso retorna error y no persiste. Cobertura y probabilidad siguen siendo criterios secundarios mientras el criterio candidato de prioridad permanece pendiente de validación.
