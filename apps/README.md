# Aplicaciones

## Implementación ejecutable actual

- `api/`: FastAPI con JWT/RBAC, persistencia SQLAlchemy/Alembic, ejecución de riesgo determinista/fallback auditable, migraciones hasta `012_model_registry_and_drift`, cola durable, observabilidad y rutas de reportes/exportación.
- `web/`: Next.js App Router. La página inicial renderiza `PromotionDashboard`, que autentica contra `/token`, conserva el bearer token en `sessionStorage` y consulta la API real. Incluye seguimiento de alertas, configuración/ejecución de CU03, inventario, predicciones, datasets, corridas/modelos, reportes, usuarios/roles e integraciones; cada consulta distingue carga, vacío, error, permiso y datos desactualizados cuando aplica.
- Verificación local 2026-12-03: 98 pruebas API con 89% de cobertura total y 7 pruebas frontend pasan; lint, typecheck y build frontend pasan.
- La implementación de promoción es síncrona y experimental: no ejecuta un modelo ML real ni publica artefactos en un registry externo. El contrato y sus limitaciones están en [`docs/architecture/promotion-platform.md`](../docs/architecture/promotion-platform.md).

## Seed local de demostración

El seed es exclusivamente sintético y no productivo. Está bloqueado fuera de `DEV_MODE`: `uv run python -m scripts.seed` termina sin escribir datos si `DEV_MODE` no es `true`, `1` o `yes`.

```bash
export DEV_MODE=true
export DEMO_PASSWORD='local-only-password'
uv run alembic upgrade head
uv run python -m scripts.seed
```

La identidad creada es `farmaceutico.demo` con la contraseña indicada por `DEMO_PASSWORD` (por defecto, `demo-password`). Son credenciales de desarrollo local, no deben reutilizarse, publicarse ni configurarse en producción. El seed es idempotente y crea el ámbito `Centro de Salud Demo`, tres filas sintéticas de inventario y sus predicciones/alertas de fallback para recorrer CU03/CU04. El seed no se ejecuta automáticamente durante el arranque ni en Compose; cualquier entorno no local debe dejar `DEV_MODE` desactivado y crear identidades de prueba por un mecanismo controlado.

## Flujo CU03/CU04 en el frontend

1. Iniciar sesión con la identidad local anterior. La UI llama `POST /token`; sin bearer token no consulta datos.
2. En **Configurar CU03**, indicar ámbito/parámetros y, si procede, autorizar el fallback determinista. **Ejecutar corrida** llama `POST /api/v1/risk/runs`, muestra estado, procesados, indeterminados, horizonte y limitaciones, y vuelve al seguimiento.
3. En **Seguimiento de alertas**, el dashboard llama `GET /api/v1/alerts/dashboard`. El filtro `CRITICO` muestra una bandeja priorizada; una consulta sin coincidencias permanece como estado vacío y permite cambiar explícitamente a `MEDIO`.
4. **Revisar** una alerta obtiene detalle e historial mediante `GET /api/v1/alerts/{id}` y `GET /api/v1/alerts/{id}/history`. El actor debe escribir una observación y elegir una transición permitida; la UI registra el cambio con `PATCH /api/v1/alerts/{id}` y refresca la trazabilidad.

El detalle y la acción sugerida son informativos: el frontend no ejecuta compras ni otras acciones clínicas. Las credenciales demo y estos fixtures no son evidencia de autorización institucional, calidad clínica ni disponibilidad productiva.
