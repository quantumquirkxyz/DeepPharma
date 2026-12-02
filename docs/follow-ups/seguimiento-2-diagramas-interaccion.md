# Seguimiento 2 — Diagramas de interacción

**Proyecto:** DeepPharma  
**Caso de uso:** `CU-04 — Visualizar y revisar alertas priorizadas`  
**Alcance:** diseño conceptual académico; no implica implementación, integración real, ML real ni notificaciones.

## 1. Decisión canónica

La entrega desarrolla exactamente `ESC-CU04-01` y `ESC-CU04-02`; sus IDs no se redefinen. `ESC-CU04-03` (detalle) y `ESC-CU04-04` (registro de revisión) siguen siendo escenarios independientes del catálogo. Para cumplir el flujo ampliado, `ESC-CU04-01` se documenta como realización compuesta: consulta/priorización y subflujos trazados 03 y 04. `ESC-CU04-02` permanece consulta vacía seguida de cambio explícito a `MEDIO`.

Los actores canónicos son `ACT-02` Farmacéutico y `ACT-05` Administrador de farmacia, como variantes sujetas a RBAC/autorización institucional pendiente; no se inventan permisos. Los estados son `NUEVA`, `RECONOCIDA`, `EN_REVISION`, `RESUELTA` y `DESCARTADA`; no existe `REVISADA`. Registrar una revisión conserva `estadoAnterior`, `estadoNuevo`, actor, fecha y observación, y valida la transición permitida por ADR-018. La transición concreta queda condicionada a permiso y tabla de dominio cuando el catálogo no la determina.

## 2. Modelo BCE normativo

| Capa | Clases |
|---|---|
| `<<boundary>>` | `VistaDashboardAlertas`, `VistaDetalleAlerta` |
| `<<control>>` | `ControladorAlertas` |
| `<<service>>` | `ServicioAlertas`, `ServicioPriorizacionAlertas` |
| `<<repository>>` | `RepositorioAlertas`, `RepositorioRevision` |
| `<<entity>>` | `AlertaDesabastecimiento`, `PrediccionRiesgo`, `InventarioActual`, `Medicamento`, `CentroSalud`, `RevisionAlerta`, `Usuario` |
| `<<value object>>` | `FiltrosAlerta`, `ResultadoConsulta`, `DetalleAlerta`, `DatosRevision`, `ActorContexto`, `ConfirmacionRevision`, `PersistenciaRevision` |

La dirección es `boundary → control → service → repository → entity`. No hay control directo a entidades ni entidades coordinándose entre sí. Los mensajes usan camelCase, receptor claro y argumentos tipados. Secuencia y comunicación conservan el mismo orden semántico y numeración. Los retornos UML discontinuos solo expresan lista, vacío, detalle y confirmación/error de persistencia.

## 3. Escenario `ESC-CU04-01`

**Nombre:** consulta/priorización de alertas críticas con detalle y revisión.  
**Actor:** `ACT-02` o `ACT-05`, variante autorizable según RBAC institucional pendiente.  
**Resultado:** lista priorizada; luego detalle; finalmente registro auditable de una transición ADR-018 válida o rechazo explícito.

| Traza | Pasos |
|---|---|
| `ESC-CU04-01` | El actor abre filtros, consulta `CRITICO`, recibe lista priorizada y selecciona una alerta. |
| `ESC-CU04-03` | El subflujo independiente recupera y muestra detalle con `MODELO_ML`/`FALLBACK_DETERMINISTA`, `EstadoResultado`, nivel, vigencia, fecha de corte, modelo/versión, explicación, limitaciones y acción sugerida informativa. |
| `ESC-CU04-04` | El subflujo independiente valida permiso/ADR-018 y registra estado anterior/nuevo, actor, fecha y observación; no crea `REVISADA` ni elimina la alerta. |

La prioridad visible es un criterio candidato bajo validación: nivel/cobertura/probabilidad no constituyen una regla aprobada. ADR-057 acepta la fórmula base de cobertura; unidades, periodicidad, horizonte y umbrales operativos siguen pendientes.

**Fuentes:** [`seguimiento-2-secuencia-escenario-1.puml`](seguimiento-2-secuencia-escenario-1.puml) ([SVG](seguimiento-2-secuencia-escenario-1.svg)), [`seguimiento-2-comunicacion-escenario-1.puml`](seguimiento-2-comunicacion-escenario-1.puml) ([SVG](seguimiento-2-comunicacion-escenario-1.svg)).

## 4. Escenario `ESC-CU04-02`

**Nombre:** consulta crítica vacía y cambio explícito a `MEDIO`.  
**Actor:** `ACT-02` o `ACT-05`, variante autorizable según RBAC institucional pendiente.  
**Resultado:** estado vacío que no se confunde con error; el actor cambia deliberadamente el nivel y recibe resultados `MEDIO` o un nuevo vacío/error.

| Traza | Pasos |
|---|---|
| `ESC-CU04-02` | Abrir filtros, consultar `CRITICO`, mostrar vacío, cambiar explícitamente a `MEDIO`, consultar y presentar resultados o error. |
| Catálogo | No invoca ni redefine `ESC-CU04-03`, `ESC-CU04-04`, `ESC-CU04-05` o `ESC-CU04-06`. |

**Fuentes:** [`seguimiento-2-secuencia-escenario-2.puml`](seguimiento-2-secuencia-escenario-2.puml) ([SVG](seguimiento-2-secuencia-escenario-2.svg)), [`seguimiento-2-comunicacion-escenario-2.puml`](seguimiento-2-comunicacion-escenario-2.puml) ([SVG](seguimiento-2-comunicacion-escenario-2.svg)).

## 5. Pantallas conceptuales

Los SVG contienen datos sintéticos, enlaces e IDs de trazabilidad. Son prototipos académicos, no evidencia institucional.

| Estado | Artefacto |
|---|---|
| Dashboard `CRITICO` | [`seguimiento-2-pantalla-escenario-1-dashboard-critico.svg`](seguimiento-2-pantalla-escenario-1-dashboard-critico.svg) |
| Detalle (`ESC-CU04-03`) | [`seguimiento-2-pantalla-escenario-1-detalle.svg`](seguimiento-2-pantalla-escenario-1-detalle.svg) |
| Confirmación (`ESC-CU04-04`) | [`seguimiento-2-pantalla-escenario-1-confirmacion.svg`](seguimiento-2-pantalla-escenario-1-confirmacion.svg) |
| Vacío `CRITICO` | [`seguimiento-2-pantalla-escenario-2-vacio.svg`](seguimiento-2-pantalla-escenario-2-vacio.svg) |
| Resultados `MEDIO` | [`seguimiento-2-pantalla-escenario-2-resultados-medio.svg`](seguimiento-2-pantalla-escenario-2-resultados-medio.svg) |
| Error de consulta | [`seguimiento-2-pantalla-escenario-2-error.svg`](seguimiento-2-pantalla-escenario-2-error.svg) |

La confirmación muestra `actor`, `fecha`, `estadoAnterior`, `estadoNuevo`, `observacion` y `resultadoPersistencia` (`PersistenciaRevision`). Para transición inválida o falta de autorización por ámbito, muestra error y no persiste. No muestra `REVISADA`.

## 6. Clases de diseño

El modelo consolidado está en [`seguimiento-2-clases-diseno.puml`](seguimiento-2-clases-diseno.puml) y su SVG compilado en [`seguimiento-2-clases-diseno.svg`](seguimiento-2-clases-diseno.svg). Incluye `InventarioActual`, asociaciones alerta–medicamento `1`, alerta–centro `1`, alerta–predicción `1`, alerta–revisiones `0..*`, revisión–usuario `1` y consulta–alertas `0..*`. Se separan `NivelRiesgo`, `EstadoResultado`, `OrigenRiesgo`, `EstadoAlerta` y `EstadoInventario`.

## 7. Correspondencia y retornos

La numeración de cada secuencia y comunicación es idéntica: `1–2` consulta de `ESC-CU04-01`, `3` detalle de `ESC-CU04-03`, `4` revisión de `ESC-CU04-04`; en `ESC-CU04-02`, `1–2.3` vacío y `3–3.2` reconsulta `MEDIO`. En revisión, la rama válida/autorizada guarda y confirma; la rama inválida o sin permiso retorna error sin persistencia. Las flechas discontinuas son retornos mínimos: lista, vacío, detalle y confirmación/error de persistencia. No representan acciones de negocio.

## 8. Estado de compilación

Los cinco diagramas `.puml` de este seguimiento fueron compilados a SVG el 2026-12-02 con PlantUML 1.2026.10 en Docker (`plantuml/plantuml:1.2026.10`, Java 21), sin advertencias (`stdout` y `stderr` vacíos). Las pantallas SVG siguen siendo artefactos conceptuales autónomos y no se consideran salidas PlantUML.

Comando reproducible:

```text
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" -w /workspace plantuml/plantuml:1.2026.10 -tsvg docs/follow-ups/seguimiento-2-secuencia-escenario-1.puml docs/follow-ups/seguimiento-2-comunicacion-escenario-1.puml docs/follow-ups/seguimiento-2-secuencia-escenario-2.puml docs/follow-ups/seguimiento-2-comunicacion-escenario-2.puml docs/follow-ups/seguimiento-2-clases-diseno.puml
xmllint --noout docs/follow-ups/seguimiento-2-secuencia-escenario-1.svg docs/follow-ups/seguimiento-2-comunicacion-escenario-1.svg docs/follow-ups/seguimiento-2-secuencia-escenario-2.svg docs/follow-ups/seguimiento-2-comunicacion-escenario-2.svg docs/follow-ups/seguimiento-2-clases-diseno.svg
```

Los cinco SVG de la lista anterior (`seguimiento-2-secuencia-escenario-1.svg`, `seguimiento-2-comunicacion-escenario-1.svg`, `seguimiento-2-secuencia-escenario-2.svg`, `seguimiento-2-comunicacion-escenario-2.svg` y `seguimiento-2-clases-diseno.svg`) pasaron `xmllint --noout` y contienen la instrucción de procesamiento `<?plantuml 1.2026.10?>`; no se editaron manualmente.

## Referencias

- [`../requirements/use-cases/CU-04.md`](../requirements/use-cases/CU-04.md)
- [`../requirements/scenario-catalog.md`](../requirements/scenario-catalog.md)
- [`../requirements/traceability-matrix.md`](../requirements/traceability-matrix.md)
- [`../analysis/vopc/VOPC-CU04-01.md`](../analysis/vopc/VOPC-CU04-01.md)
