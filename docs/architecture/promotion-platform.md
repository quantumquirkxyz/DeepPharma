# Plataforma de promoción: LangGraph + Next.js

**Fecha de actualización:** 2026-12-03
**Estado:** implementada como corte local síncrono; no es una plataforma ML de producción

## Alcance implementado

La API FastAPI incorpora un grafo LangGraph en `apps/api/app/promotion.py` y la
migración `011_promotion_runs`. El grafo tiene tres nodos ejecutables:

1. `validation`: exige versiones de modelo/dataset, columnas requeridas presentes
en el conjunto disponible y registros con forma de objeto.
2. `evaluation`: evalúa la métrica primaria contra `minimum_metric`, o usa
`FALLBACK_DETERMINISTA` únicamente cuando `model_available=false`,
`fallback_enabled=true` y `fallback_approved=true`.
3. `decision`: deja la corrida en revisión humana; no promueve automáticamente.

La tabla `promotion_runs` conserva entrada, resultado JSON, origen, motivo,
actor, timestamps, estado, historial y `trace_id`. La ejecución es síncrona y
se persiste antes de devolver la respuesta.

## Endpoints reales

Todos los endpoints de promoción requieren bearer JWT y devuelven errores con
`traceId` mediante el manejador común de FastAPI.

| Método y ruta | Scope | Comportamiento |
|---|---|---|
| `POST /api/v1/promotions/runs` | `inventory:read` | Crea una corrida UUID, ejecuta el grafo y persiste el resultado. |
| `GET /api/v1/promotions/runs` | `inventory:read` | Lista las corridas durables ordenadas por creación descendente; la UI usa esta respuesta para construir el dashboard. |
| `GET /api/v1/promotions/runs/{run_id}` | `inventory:read` | Recupera una corrida durable; `404` si no existe. |
| `POST /api/v1/promotions/runs/{run_id}/approve` | `models:promote` | Registra la decisión humana `APROBADO` o `RECHAZADO`, razón y actor. Solo acepta `PENDIENTE_REVISION`. |
| `POST /api/v1/promotions/runs/{run_id}/promote` | `models:promote` | Compatibilidad: aprueba cuando incluye `approved`; publica cuando `approved` es nulo. |
| `POST /api/v1/promotions/runs/{run_id}/publish` | `models:promote` | Marca `APROBADO` como `PROMOVIDO` y añade un evento durable; no publica en un registry. |
| `POST /api/v1/promotions/runs/{run_id}/rollback` | `models:promote` | Marca `APROBADO` o `PROMOVIDO` como `ROLLBACK` y añade el evento de rollback. |

El payload de inicio admite `model_version`, `dataset_version`, `metrics`,
`required_columns`, `available_columns`, `records`, disponibilidad del modelo,
configuración/aprobación de fallback, métrica primaria, umbral, variables
influyentes y limitaciones. Los campos extra son aceptados por el modelo
Pydantic y se conservan en `input_data`.

## Estados y flujo

Estados observables de una corrida:

| Estado | Entrada o condición |
|---|---|
| `INICIADO` | Registro creado antes de invocar el grafo. |
| `VALIDADO` | Estado interno del nodo de validación cuando no hay errores; no sustituye el estado final persistido. |
| `RECHAZADO` | Fallan validaciones o falta la métrica primaria/está bajo umbral. |
| `BLOQUEADO` | El modelo no está disponible y no existe fallback habilitado y aprobado. |
| `PENDIENTE_REVISION` | Evaluación completada; requiere decisión humana. |
| `APROBADO` | Revisión humana aprobada con razón y actor. |
| `PROMOVIDO` | Marcador local posterior a aprobación; no equivale a publicación externa. |
| `RECHAZADO` | Revisión humana denegada con razón y actor. |
| `ROLLBACK` | Rollback solicitado para una corrida previamente aprobada. |

Flujo normal: `INICIADO -> validation -> evaluation -> decision ->
PENDIENTE_REVISION -> APROBADO|RECHAZADO -> ROLLBACK (solo desde APROBADO)`.
La validación y evaluación también pueden terminar directamente en `RECHAZADO`
o `BLOQUEADO`.

## Trazabilidad y explicación

Cada corrida recibe un UUID `run_id` y hereda `X-Trace-Id` si el cliente lo
envía; si no, FastAPI genera un `trace_id`. Ese identificador se devuelve en
la respuesta, se indexa en `promotion_runs` y se copia a cada evento del
historial. Los eventos incluyen timestamp UTC, nodo, estado, detalle y, para
acciones humanas, actor.

El resultado de evaluación conserva métricas, errores de validación, decisión y
una explicación operacional con método `operational-feature-summary`, variables
influyentes, versiones y limitaciones. La explicación no es causal y el código
marca explícitamente que la revisión humana es obligatoria.

## Fallback y rollback

El fallback solo se ejecuta si está habilitado y aprobado en la entrada. Se
identifica como `FALLBACK_DETERMINISTA`, usa `baseline-rules-1` y publica la
métrica `baseline: 1.0` únicamente como resultado pendiente de revisión. Si no
se cumplen ambas autorizaciones, la corrida queda `BLOQUEADO` y `RECHAZAR` sin
publicar una promoción.

El endpoint de publicación no modifica un registry ni despliega un modelo. El
endpoint de rollback tampoco revierte un despliegue: registra una transición
durable `ROLLBACK` sobre una corrida aprobada o marcada `PROMOVIDO`. La
recuperación operativa, kill switch, despliegue canary y restauración de un
modelo anterior siguen pendientes.

## Next.js y limitación conocida

`apps/web/app/PromotionDashboard.tsx` consulta el listado real:

```text
${NEXT_PUBLIC_API_URL}/api/v1/promotions/runs
```

La respuesta se transforma en el estado visual del dashboard. `RunsPanel` conecta
acciones reales desde el navegador para aprobar, publicar, promover y hacer
rollback mediante `POST` a los endpoints correspondientes, con motivo obligatorio
e `Idempotency-Key`; después actualiza la corrida visible con la respuesta de la
API. Los errores de consulta o mutación se muestran como estados de error y no se
presentan como datos demo.

## Pendiente y fuera de alcance

- Agregación server-side opcional de corridas, modelos, gates y trazabilidad; el
  dashboard actual deriva esos datos del listado de corridas.
- Pruebas de navegador autenticadas para las acciones de `RunsPanel`.
- Ejecución de un modelo ML, registro de artefactos, experimentos versionados y
validación temporal/leakage.
- Canaries, métricas de salud, publicación en producción y rollback de despliegue.
- Worker/cola, ejecución asíncrona, reintentos y cancelación.
- PostgreSQL verificado para esta migración, seguridad externa, observabilidad
productiva y autorización institucional.
- Datos clínicos/institucionales: no están incluidos ni autorizados.

## Verificación reproducible

Desde el repositorio:

```bash
cd apps/api
uv run pytest tests/test_promotion.py

cd ../web
bun run lint
npx tsc --noEmit
bun run build
```

El 2026-12-03, `uv run pytest tests/test_promotion.py` ejecutó 9 tests y los 9
pasaron. En el frontend, `bun test` ejecutó 7 tests y los 7 pasaron; `bun lint`,
`bun typecheck` y `bun run build` también pasaron en el entorno local. Los tests
API usan SQLite aislado; no constituyen evidencia de PostgreSQL, producción,
seguridad ni idoneidad clínica.

## Fuentes de implementación

- `apps/api/app/promotion.py`
- `apps/api/app/models.py` (`PromotionRun`)
- `apps/api/migrations/versions/011_promotion_runs.py`
- `apps/api/tests/test_promotion.py`
- `apps/web/app/PromotionDashboard.tsx`
