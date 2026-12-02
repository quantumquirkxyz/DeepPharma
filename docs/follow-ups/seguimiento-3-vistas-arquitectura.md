# Seguimiento 3 - Vistas de arquitectura

**Proyecto:** DeepPharma  
**Asignatura:** Ingenieria de Software II  
**Version:** 3.0  
**Fecha:** 2026-12-02  
**Estado:** Propuesta conceptual para planificación; no baseline aprobada ni producción  
**Metodo:** RUP / UML 2.5.1 / modelo 4+1 parcial

## 1. Alcance y continuidad

Este seguimiento entrega las vistas lógica, procesos, despliegue y escenarios de
calidad. Implementación, desarrollo, infraestructura física, datos físicos y
métricas quedan fuera o se referencian como decisiones pendientes. No se cambian
IDs canónicos ni se regresan F1/F2.

- F1 conserva `CU-03`, `CU-04`, `ESC-CU03-01..05` y `ESC-CU04-01..06`.
- F2 conserva `ESC-CU04-01` y `ESC-CU04-02`; los escenarios F2 01/02 siguen siendo
  trazadores de consulta/priorización y consulta vacía con cambio explícito a
  `MEDIO`.
- `ESC-CU04-03` detalle y `ESC-CU04-04` revisión son subflujos posteriores
  explícitos, no renombrados ni fusionados con `ESC-CU04-01`.

## 2. Fundamento RUP / 4+1 / UML

| Vista | Pregunta | Artefactos |
|---|---|---|
| Lógica | Responsabilidades, dominio, puertos y adaptadores | [`logical-view.puml`](../architecture/views/logical-view.puml), [`logical-view.svg`](../architecture/views/logical-view.svg) |
| Procesos | Flujo, estados, publicación y fallos | [`process-view.puml`](../architecture/views/process-view.puml), [`process-view.svg`](../architecture/views/process-view.svg) |
| Despliegue | Nodos y artefactos actuales/diferidos | [`deployment-view.puml`](../architecture/views/deployment-view.puml), [`deployment-view.svg`](../architecture/views/deployment-view.svg) |
| Datos | Entidades y procedencia | [`data-view.puml`](../architecture/views/data-view.puml), [`data-view.svg`](../architecture/views/data-view.svg), [`data-model.puml`](../architecture/views/data-model.puml), [`data-model.svg`](../architecture/views/data-model.svg) |
| Escenarios | Validación de las vistas | `ESC-CU03-01`, `ESC-CU04-01`, `ESC-CU04-02` |

Es una entrega 4+1 parcial: lógica, procesos, despliegue y escenarios; la vista
de implementación y la materialización física son referencias pendientes.

## 3. Reglas y estados

El contrato MVP síncrono, alineado con ADR-005, observa `PENDIENTE`, `EJECUTANDO`,
`COMPLETADO` y `FALLIDO` cuando aplique. La extensión conceptual propone
`COMPLETADA_CON_LIMITACIONES`, `BLOQUEADO` y scheduler/cola/worker diferidos,
sin afirmar implementación.

Se mantienen separados `run_state`, `risk_level`, `risk_origin`,
`risk_result_state`, `alert_state`, `inventory_state` y `publication/vigencia`.
Alertas usan `NUEVA`, `RECONOCIDA`, `EN_REVISION`, `RESUELTA`, `DESCARTADA` según
ADR-018. Una transición válida persiste `estadoAnterior`, `estadoNuevo`, actor,
fecha y observación; una inválida se rechaza sin mutación.

## 4. Política unificada de fuente/modelo

| Condición | Acción | Publicación/inventario | Referencias |
|---|---|---|---|
| Fuente no disponible | Retener último resultado válido, marcarlo `DESACTUALIZADO`; fallback solo aprobado/configurado | MVP sin fallback: `FALLIDO`, no publicar; `BLOQUEADO` es <<diferido>>; nunca mutar inventario silenciosamente | ADR-004, ADR-024, QA-03 |
| Modelo no disponible | Igual; si fallback autorizado, identificar `FALLBACK_DETERMINISTA`, versión, causa y `traceId` | Publicar solo tras persistencia y con origen visible | ADR-024, QA-07 |
| Datos insuficientes | Resultado `INDETERMINADO`, causa y limitaciones | MVP síncrono: registrar limitación y cerrar `COMPLETADO` o `FALLIDO`; `COMPLETADA_CON_LIMITACIONES` es <<diferido>> | `ESC-CU03-01`, catálogo |
| Fallback autorizado | Ejecutar baseline aprobada/configurada, nunca presentarla como ML | Resultado identificado y vigente solo tras persistencia | ADR-024 |
| Persistencia fallida | Registrar error y conservar resultado anterior desactualizado | `FALLIDO`; no publicar nuevo resultado | QA-11 |

## 5. Vista lógica

![Vista lógica](../architecture/views/logical-view.svg)

El monolito modular separa visualmente dominio puro, puertos de entrada/salida y
adaptadores. Incluye `Usuario`, `CentroSalud`, `Medicamento`, `InventarioActual`,
`RevisionAlerta`, autorización por ámbito, `PuertoAlmacenamientoModelos` y su
`RepositorioModelos`. El runtime depende del puerto, no de almacenamiento
concreto. `GeneradorAlerta` produce el evento; `PublicadorEventoCritico` y
`AdaptadorNotificacion` separan publicación y entrega.

## 6. Vista de despliegue

![Vista de despliegue](../architecture/views/deployment-view.svg)

El despliegue MVP actual/propuesto es Browser, `frontend-build`, `api-service` y
esquemas PostgreSQL. Scheduler, cola, `worker-package` e `inference-runtime` se
marcan `<<diferido>>`/`<<propuesto>>` y no existen como implementación MVP. Model storage contiene `approved-model-artifact`,
`baseline-artifact` y `evaluation-report`. El canal de eventos tiene un productor
único y suscriptores Dashboard, Notificaciones y Auditoría; es conceptual y no
afirma un broker real.

## 7. Procesos

### 7.1 General

![Proceso general](../architecture/views/process-view.svg)

`process-view.puml` muestra relaciones entre procesos sin fork global. La
publicación de un resultado persistido y vigente es precondición/evento para
CU-04; la consulta no es concurrente obligatoria durante la corrida.

### 7.2 Detalles

- [`process-cu03-01.puml`](../architecture/views/process-cu03-01.puml) / [`process-cu03-01.svg`](../architecture/views/process-cu03-01.svg): corrida síncrona, estados MVP, seis filtros explícitos con salidas/rechazos, fuente/modelo/fallback, datos insuficientes, persistencia, publicación y registro de notificación simulada (sin entrega real).
- [`process-cu04-01.puml`](../architecture/views/process-cu04-01.puml) / [`process-cu04-01.svg`](../architecture/views/process-cu04-01.svg): solo consulta crítica/priorización; enlaza `ESC-CU04-03` detalle y `ESC-CU04-04` revisión; valida ADR-018.
- [`process-cu04-02.puml`](../architecture/views/process-cu04-02.puml) / [`process-cu04-02.svg`](../architecture/views/process-cu04-02.svg): lista vacía y cambio explícito a `MEDIO`.

## 8. Patrones demostrados

| Patrón | Escenario/problema | Participantes y evidencia | Límite/estado |
|---|---|---|---|
| Layered Architecture | Todos; evitar mezcla | Presentación, aplicación, dominio puro, infraestructura; `logical-view` | Propuesto; disciplina no garantiza rendimiento |
| Ports and Adapters | CU-03, SALMI/modelo variable | Puertos de inventario, inferencia, almacenamiento de modelos, persistencia y notificación; adaptadores | SALMI simulado; integración no probada |
| Pipes and Filters | Validar corrida | `FiltroEsquema` -> `FiltroReferencias` -> `FiltroFechas` -> `FiltroDuplicados` -> `FiltroDatosCalculables` -> `FiltroClasificacion`; cada filtro tiene decisión de salida/rechazo en [`process-cu03-01.svg`](../architecture/views/process-cu03-01.svg) | Rechazo no puede volverse válido; datos insuficientes producen `INDETERMINADO` |
| Producer-Consumer | Corrida prolongada | Scheduler/API productor, cola conceptual, Worker consumidor, estados | Diferido por ADR-005 |
| Observer/Publish-Subscribe | Condición crítica | Un `GeneradorAlerta` produce `EventoCondicionCritica`; `CanalAlertas` conceptual notifica Dashboard, Notificaciones, Auditoría | Sin broker real; entrega no equivale a solicitud |

## 9. Matriz de consistencia

| Escenario | Lógica | Procesos | Despliegue | Calidad |
|---|---|---|---|---|
| `ESC-CU03-01` | CasoUsoGenerarPredicciones, reglas, puertos, runtime | `process-cu03-01`; terminal y publicación | frontend/API, PostgreSQL, artefactos diferidos | QA-02, QA-03, QA-07, QA-11 |
| `ESC-CU04-01` | API, autorización, priorización, `RevisionAlerta` | `process-cu04-01`; subflujos 03/04 | Browser, frontend/API, PostgreSQL | QA-04, QA-09, QA-12 |
| `ESC-CU04-02` | consulta y filtro explícito | `process-cu04-02` | Browser, frontend/API, PostgreSQL | QA-04, QA-10 |

## 10. Calidad, riesgos y decisiones pendientes

La tabla canónica está en [`quality-scenarios.md`](../architecture/quality-scenarios.md)
con RNF, entorno, evidencia esperada y estado de medición. QA-03/07/11 ahora
comparten la política de fuente/modelo y no se presentan como medidos.

Decisiones pendientes: contrato SALMI, aprobación/configuración de baseline,
OpenAPI, persistencia de transiciones, retención, broker/cola, separación física,
actualización/exportación CU-04 y validación docente. Acción sugerida es
informativa; no hay compra automática ni decisión clínica.

## 11. Compilación y validación

Versión usada: Docker PlantUML `1.2026.10` con Java 21. Comando exacto:

```text
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" -w /workspace plantuml/plantuml:1.2026.10 -tsvg docs/architecture/views/*.puml
xmllint --noout docs/architecture/views/*.svg
python3 - <<'PY'
from pathlib import Path
for puml in Path('docs/architecture/views').glob('*.puml'):
    svg = puml.with_suffix('.svg')
    assert svg.exists(), svg
    text = svg.read_text()
    assert '<?plantuml 1.2026.10?>' in text, svg
PY
git diff --check
```

Se compilan todas las fuentes de `docs/architecture/views/`, incluyendo los tres
procesos detallados y vistas de datos. No se generan raster ni temporales.

El [informe auditable de validación F3](../architecture/notes/diagram-validation-2026-12-02.md)
registra la ejecución actual de estos comandos, el inventario exacto de artefactos,
la comprobación de metadato, los enlaces Markdown y el `diff check`.

La migración histórica del nombre del registro de transiciones se conserva fuera
de los diagramas en la [nota de migración](../architecture/notes/alerta-revision-migracion.md);
los artefactos vigentes usan exclusivamente `RevisionAlerta`.

## 12. Estado y referencias

| Entregable | Estado |
|---|---|
| Lógica, procesos, despliegue y datos | Propuesta conceptual para planificación |
| Patrones y trazabilidad | Documentados; evidencia no ejecutada |
| Calidad | Escenarios diseñados; medición pendiente |
| F1/F2 | Conservados; IDs canónicos no modificados |

Referencias: [Seguimiento 1](seguimiento-1-casos-de-uso.md), [Seguimiento 2](seguimiento-2-diagramas-interaccion.md), [architecture document](../architecture/architecture-document.md), [ADR-004](../adr/ADR-004-salmi-adaptable.md), [ADR-005](../adr/ADR-005-jobs-y-evaluacion-asincrona.md), [ADR-018](../adr/ADR-018-maquina-estados-alertas.md), [ADR-024](../adr/ADR-024-fallback-auditable-ml.md), [quality scenarios](../architecture/quality-scenarios.md), [traceability matrix](../requirements/traceability-matrix.md).
