# Seguimiento 1 — Refinamiento de casos de uso y escenarios

**Proyecto:** DeepPharma
**Asignatura:** Ingeniería de Software II
**Versión:** 3.0, corrección completa F1
**Fecha:** 2026-12-02
**Alcance:** modelo académico conceptual; sin implementación de software

## 1. Propósito y estado honesto

Este documento entrega el refinamiento académico del Seguimiento 1. Presenta un único modelo general, seis especificaciones académicas (`CU-01` a `CU-06`), catálogo completo de escenarios, trazabilidad y prototipos conceptuales.

`CU-03` y `CU-04` son los dos casos refinados de continuidad para Seguimientos 2–3. `CU-01`, `CU-02`, `CU-05` y `CU-06` siguen siendo especificaciones académicas completas y no se degradan a “solo contexto”.

**Estado:** la estructura académica está completada; requisitos operativos, umbrales, contratos institucionales, permisos y catálogo permanecen bajo validación. Nada de este documento convierte propuestas en requisitos institucionalmente aprobados.

Los datos y valores de escenarios son ilustrativos y no son datos reales. DeepPharma apoya la gestión operativa; no decide compras, no sustituye al farmacéutico y no produce afirmaciones clínicas.

## 2. Actores canónicos

| ID | Actor | Objetivo en el modelo |
|---|---|---|
| `ACT-01` | Administrador del sistema | Configurar la plataforma y ejecutar manualmente CU-03 con autorización |
| `ACT-02` | Farmacéutico | Consultar alertas, revisar resultados y operar inventario según permisos |
| `ACT-03` | Ingeniero ML | Preparar datos y entrenar/evaluar modelos en CU-02 |
| `ACT-04` | Evaluador de usabilidad | Aplicar y analizar evaluación SUS en CU-06 |
| `ACT-05` | Administrador de farmacia | Supervisar inventario y alertas de su ámbito |
| `EXT-01` | SALMI/fuente externa autorizada | Proporcionar o recibir datos mediante contrato pendiente |
| `EXT-02` | Portal de datos públicos | Proporcionar datos históricos autorizados |
| `EXT-03` | Servicio de notificaciones | Recibir solicitudes autorizadas de notificación |

Los actores están fuera del límite del sistema. La ejecución programada de CU-03 es evento interno, no actor UML. La realización académica actual usa `ACT-01`; `ACT-02`/`ACT-05` quedan como variantes sujetas a RBAC/autorización institucional pendiente. No se inventan permisos.

## 3. Modelo general

![Modelo general de casos de uso](seguimiento-1-modelo-casos-uso.svg)

- Fuente editable: [`seguimiento-1-modelo-casos-uso.puml`](seguimiento-1-modelo-casos-uso.puml).
- El `.svg` fue compilado desde la fuente `.puml` el 2026-12-02 con PlantUML 1.2026.10 en Docker (`plantuml/plantuml:1.2026.10`, Java 21); la fuente `.puml` sigue siendo normativa.
- Verificación reproducible: compilación sin advertencias (`stdout` y `stderr` vacíos) y `xmllint --noout` correcto sobre `docs/follow-ups/seguimiento-1-modelo-casos-uso.svg`; el SVG contiene `<?plantuml 1.2026.10?>`.
- El diagrama no modifica Seguimientos 2–3 ni sus diagramas.

## 4. Las seis especificaciones académicas

| Caso | Especificación | Actor principal | Estado académico |
|---|---|---|---|
| `CU-01` | Registrar datos históricos de inventario | `ACT-01` | Completa bajo validación |
| `CU-02` | Entrenar y evaluar modelos ML | `ACT-03` | Completa bajo validación |
| `CU-03` | Generar predicciones de riesgo operativo | `ACT-01` manual; evento interno programado | Refinada; continuidad F2–F3 |
| `CU-04` | Visualizar y revisar alertas priorizadas | `ACT-02`, `ACT-05` | Refinada; continuidad F2–F3 |
| `CU-05` | Gestionar inventario en tiempo real | `ACT-02`, `ACT-05` | Completa bajo validación |
| `CU-06` | Evaluar usabilidad mediante SUS | `ACT-04` | Completa bajo validación |

### CU-01 — Registrar datos históricos de inventario

**Objetivo:** cargar un conjunto histórico, validar su estructura y procedencia, y dejarlo en un estado explícito.
**Flujo:** seleccionar fuente → indicar período/versión → validar estructura y referencias → registrar procedencia → dejar conjunto `VALIDO`, `INVALIDO` o `PENDIENTE`.
**Excepciones:** formato no soportado, columnas faltantes, fuente no disponible o duplicados se informan y conservan trazabilidad.
**Requisitos:** `RF-01`; escenarios `ESC-CU01-01..04`.

### CU-02 — Entrenar y evaluar modelos ML

**Objetivo:** ejecutar un experimento reproducible sobre datos validados y registrar métricas y limitaciones.
**Flujo:** seleccionar conjunto → definir configuración/semilla → entrenar → evaluar → registrar métricas → recomendar o rechazar sin confundir recomendación con aprobación.
**Excepciones:** fuga de información, métricas insuficientes, configuración incompleta o ejecución fallida.
**Requisitos:** `RF-02`; escenarios `ESC-CU02-01..04`.

### CU-03 — Generar predicciones de riesgo operativo

Especificación ampliada: [`requirements/use-cases/CU-03.md`](../requirements/use-cases/CU-03.md).
Actores y estados: `ACT-01` únicamente para ejecución manual; evento interno para programación; `risk_level`, `risk_origin`, `risk_result_state`, `run_state` e `inventory_state` son independientes.
Escenarios: `ESC-CU03-01..05`.
Requisitos: `RF-03`, `RNF-03`, `RNF-12`, `RNF-14`.

### CU-04 — Visualizar y revisar alertas priorizadas

Especificación ampliada: [`requirements/use-cases/CU-04.md`](../requirements/use-cases/CU-04.md).
Actores: `ACT-02` y `ACT-05`. “Revisar” significa registrar una acción y solicitar una transición de `ADR-018`; no existe estado `REVISADA`.
Escenarios: `ESC-CU04-01..06`.
Requisitos: `RF-04`, `RF-12`, `RF-13`, `RF-14`, `RNF-12`, `RNF-14`, `RNF-15`, `RNF-18`.

### CU-05 — Gestionar inventario en tiempo real

**Objetivo:** registrar y consultar existencias actuales por medicamento y centro dentro del ámbito autorizado.
**Flujo:** seleccionar medicamento/centro → ingresar cantidad/fecha → validar rango y referencia → registrar fuente → actualizar existencia e historial.
**Excepciones:** cantidad negativa, referencia inexistente, conflicto de concurrencia o fuente externa caída.
**Requisitos:** `RF-05`, `RNF-05`; escenarios `ESC-CU05-01..05`. `RF-05` pertenece a CU-05/CU-13, no a CU-03/CU-04.

### CU-06 — Evaluar usabilidad mediante SUS

**Objetivo:** aplicar un protocolo SUS a prototipos, registrar respuestas completas y documentar resultados y limitaciones.
**Flujo:** preparar participantes/tareas → observar interacción → aplicar instrumento → validar respuestas → calcular resultado → documentar hallazgos por pantalla.
**Excepciones:** respuestas incompletas, muestra insuficiente o tarea no disponible.
**Requisitos:** `RF-06`, `RNF-06`; escenarios `ESC-CU06-01..04`.

## 5. Estados y parámetros

Estados MVP: `risk_level=CRITICO|MEDIO|OK|INDETERMINADO`; `risk_origin=MODELO_ML|FALLBACK_DETERMINISTA`; `risk_result_state=PENDIENTE|CALCULADO|INDETERMINADO|FALLBACK_DETERMINISTA`; `run_state=PENDIENTE|EJECUTANDO|COMPLETADO|FALLIDO`; `alert_state=NUEVA|RECONOCIDA|EN_REVISION|RESUELTA|DESCARTADA` según ADR-018; `inventory_state=ACTUAL|DESACTUALIZADO`. `COMPLETADA_CON_LIMITACIONES` y `BLOQUEADO` son estados `<<propuesto>>`/`<<diferido>>` de la extensión ADR-005, no del contrato MVP.

ADR-057 fija técnicamente la fórmula y ventana móvil de consumo, pero separa los umbrales. El horizonte de 30 días y los ejemplos `<10`, `10–20`, `>20` días son parámetros ilustrativos/hipótesis `HIP-01`/`HIP-02`, no reglas institucionales aprobadas. Los 10 minutos, 2 segundos y 5 minutos son objetivos de evaluación; requieren volumen, entorno, percentil y evidencia y no son SLO ni criterios definitivos.

## 6. Catálogo completo y selección F1

El catálogo completo, sin renombrar IDs usados por Seguimientos 2–3, está en [`scenario-catalog.md`](../requirements/scenario-catalog.md) e incluye `ESC-CU01-01..04`, `ESC-CU02-01..04`, `ESC-CU03-01..05`, `ESC-CU04-01..06`, `ESC-CU05-01..05`, `ESC-CU06-01..04` y los escenarios `CU-07..CU-19`.

Para F1 se seleccionan como rutas refinadas los cinco escenarios de CU-03 y los seis de CU-04. Los demás permanecen en el catálogo completo y no se eliminan ni se renombran.

### Selección académica F1

- **Seleccionados para profundización en F1:** `ESC-CU03-01` a `ESC-CU03-05` y `ESC-CU04-01` a `ESC-CU04-06`.
- **Catalogados para continuidad:** `ESC-CU01-01..04`, `ESC-CU02-01..04`, `ESC-CU05-01..05` y `ESC-CU06-01..04` conservan identificación, tipo, nombre y caso; su especificación detallada queda como alcance académico posterior, sin degradar `CU-01`, `CU-02`, `CU-05` ni `CU-06` a contexto.

### Fichas académicas de escenarios seleccionados

Las fichas siguientes usan los nombres canónicos del catálogo. Los pasos conservan la numeración del flujo del caso de uso y enlazan cada acción con requisitos y con el prototipo conceptual correspondiente.

#### CU-03 — Generar predicciones de riesgo operativo

**Reglas comunes:** `ADR-057` (ventana/fórmula de cobertura), separación de `risk_level`, `risk_origin`, `risk_result_state`, `run_state` e `inventory_state`, no convertir `INDETERMINADO` en `OK`, y declarar que horizonte, umbrales y objetivo de 10 minutos son hipótesis/objetivos bajo validación.

##### `ESC-CU03-01` — Successful scheduled generation

- **Actor:** evento interno programado; `ACT-01` no actúa en esta variante.
- **Estado inicial y precondiciones:** corrida configurable; alcance y datos disponibles o declarables; modelo aprobado aplicable; fórmula de `ADR-057` disponible.
- **Disparador:** llega la ventana de ejecución programada.
- **Pasos:** 1. El sistema solicita la corrida y registra origen `PROGRAMADA` (`RF-03`, `RNF-12`). 2. Crea la corrida `PENDIENTE` y la pasa a `EJECUTANDO` (`RF-03`). 3. Obtiene y valida inventario, históricos, referencias, fechas y suficiencia (`RF-03`, `RNF-14`). 4. Aplica `ADR-057` y ejecuta `MODELO_ML` (`RF-03`, `RNF-12`). 5. Persiste resultado, nivel, versión, fecha, limitaciones y cierra `COMPLETADO` (`RNF-12`, `RNF-14`).
- **Resultado y postcondición:** cada entidad elegible tiene resultado trazable y queda disponible para `CU-04`; la corrida está `COMPLETADO`.
- **Flujos alternos/excepciones:** datos insuficientes por entidad → `INDETERMINADO` (`FA-02`); fuente no disponible → corte anterior solo con vigencia explícita y `DESACTUALIZADO` (`FA-04`); error de inferencia/persistencia → `FALLIDO` o `COMPLETADA_CON_LIMITACIONES` (`FE-03`).
- **Trazabilidad:** requisitos `RF-03`, `RNF-03`, `RNF-12`, `RNF-14`; prototipo [`prototipo-cu03.svg`](prototipos/prototipo-cu03.svg), estados `PROGRAMADA`/`EJECUTANDO`/`COMPLETADO`, ruta `MODELO_ML`, confirmación de cierre.

##### `ESC-CU03-02` — Authorized manual execution

- **Actor:** `ACT-01` Administrador del sistema.
- **Estado inicial y precondiciones:** actor autenticado con permiso de ejecución manual; alcance, motivo, configuración y datos identificables; modelo o fallback autorizado.
- **Disparador:** `ACT-01` solicita una corrida manual.
- **Pasos:** 1. `ACT-01` selecciona alcance, período, horizonte y motivo (`RF-03`). 2. El sistema valida identidad, permisos y configuración y registra `MANUAL` (`RNF-12`, `RNF-18` como control de acceso). 3. Crea `PENDIENTE` y ejecuta las validaciones de datos (`RF-03`, `RNF-14`). 4. Ejecuta la ruta autorizada y registra origen, versión y limitaciones (`RNF-12`). 5. Muestra el resumen y deja el resultado disponible para `CU-04` (`RF-03`).
- **Resultado y postcondición:** corrida manual trazable, con responsable, motivo y alcance; en el contrato MVP termina `COMPLETADO` o `FALLIDO`. `COMPLETADA_CON_LIMITACIONES` es `<<propuesto>>`/`<<diferido>>` por ADR-005.
- **Flujos alternos/excepciones:** configuración inválida → `FALLIDO` sin iniciar (`FE-01`); permiso o ámbito insuficiente → rechazo sin corrida; error técnico → `FALLIDO` (`FE-03`). `BLOQUEADO` es una extensión `<<propuesto>>`/`<<diferido>>` de ADR-005.
- **Trazabilidad:** requisitos `RF-03`, `RNF-03`, `RNF-12`, `RNF-14`; prototipo [`prototipo-cu03.svg`](prototipos/prototipo-cu03.svg), control `MANUAL`, configuración inicial, confirmación y estados de corrida.

##### `ESC-CU03-03` — Insufficient data for an entity

- **Actor:** evento interno programado o `ACT-01` autorizado, según el origen de la corrida.
- **Estado inicial y precondiciones:** corrida válida en `EJECUTANDO`; una entidad carece de observaciones suficientes, denominador válido o referencias completas.
- **Disparador:** la validación de suficiencia detecta insuficiencia para la entidad.
- **Pasos:** 1. El sistema identifica entidad, campo y período afectados (`RF-03`). 2. Registra causa, cobertura y limitación (`RNF-12`, `RNF-14`). 3. Asigna `risk_result_state=INDETERMINADO` y no calcula nivel ficticio (`RF-03`). 4. Continúa otras entidades elegibles y cierra en MVP como `COMPLETADO` o `FALLIDO` según persistencia (`RNF-03`). `COMPLETADA_CON_LIMITACIONES` queda como extensión `<<propuesto>>`/`<<diferido>>` de ADR-005.
- **Resultado y postcondición:** entidad visible como `INDETERMINADO`, sin convertirse en `OK`; las demás salidas conservan trazabilidad.
- **Flujos alternos/excepciones:** si ninguna entidad es procesable, la corrida MVP queda `FALLIDO` con causa; `BLOQUEADO` es extensión `<<propuesto>>`/`<<diferido>>` de ADR-005. Si no existe dato válido para la fórmula, se mantiene `INDETERMINADO` (`FE-04`).
- **Trazabilidad:** requisitos `RF-03`, `RNF-12`, `RNF-14`; prototipo [`prototipo-cu03.svg`](prototipos/prototipo-cu03.svg), bloque “Datos insuficientes”, nivel `INDETERMINADO` y cierre con limitaciones.

##### `ESC-CU03-04` — Lack of approved model

- **Actor:** evento interno programado o actor autorizado; la realización académica actual usa `ACT-01` y `ACT-02`/`ACT-05` quedan como variantes sujetas a RBAC institucional pendiente.
- **Estado inicial y precondiciones:** corrida configurada y datos válidos; no hay modelo aprobado aplicable; se conoce si existe fallback determinista autorizado.
- **Disparador:** selección de modelo aprobado no encuentra candidato válido.
- **Pasos:** 1. El sistema registra la ausencia y la versión/alcance consultados (`RNF-12`, `RNF-14`). 2. Verifica política de fallback (`RF-03`). 3. Si está autorizado, ejecuta fallback y marca `FALLBACK_DETERMINISTA` con limitación visible (`RF-03`, `RNF-12`). 4. Si no está autorizado, no ejecuta inferencia y cierra la corrida MVP como `FALLIDO` (`RF-03`). `BLOQUEADO` es una extensión `<<propuesto>>`/`<<diferido>>` de ADR-005. 5. Persiste la decisión y su causa (`RNF-14`).
- **Resultado y postcondición:** resultado explícitamente ML o fallback, nunca equivalente; sin fallback autorizado, no se publican resultados.
- **Flujos alternos/excepciones:** configuración incompatible → `FE-02`; falla del fallback → `FALLIDO` en MVP; `COMPLETADA_CON_LIMITACIONES` queda como extensión `<<propuesto>>`/`<<diferido>>` de ADR-005 (`FE-03`).
- **Trazabilidad:** requisitos `RF-03`, `RNF-12`, `RNF-14`; prototipo [`prototipo-cu03.svg`](prototipos/prototipo-cu03.svg), rutas `MODELO_ML`/`FALLBACK_DETERMINISTA`; `BLOQUEADO` queda rotulado `<<propuesto>>`/`<<diferido>>` por ADR-005.

##### `ESC-CU03-05` — Failure with previous prediction available

- **Actor:** evento interno programado o `ACT-01` autorizado.
- **Estado inicial y precondiciones:** existe predicción previa identificada; nueva corrida configurada; fuente, modelo o persistencia falla durante la ejecución.
- **Disparador:** ocurre una falla después de existir un resultado anterior.
- **Pasos:** 1. El sistema registra corrida, punto de falla y alcance (`RF-03`, `RNF-14`). 2. Conserva la predicción previa con fecha, versión y origen (`RNF-12`, `RNF-14`). 3. Marca su vigencia `DESACTUALIZADO` y no la reemplaza silenciosamente (`RF-03`). 4. Cierra la nueva corrida `FALLIDO` en MVP y comunica la limitación (`RNF-03`, `RNF-12`); `COMPLETADA_CON_LIMITACIONES` es extensión `<<propuesto>>`/`<<diferido>>` de ADR-005.
- **Resultado y postcondición:** el último resultado válido queda identificado como anterior/desactualizado; no se presenta como predicción vigente ni se pierde su trazabilidad.
- **Flujos alternos/excepciones:** si una ruta fallback está autorizada, se registra como nueva salida diferenciada; si la persistencia no permite verificar cobertura, se mantiene `FALLIDO`.
- **Trazabilidad:** requisitos `RF-03`, `RNF-03`, `RNF-12`, `RNF-14`; prototipo [`prototipo-cu03.svg`](prototipos/prototipo-cu03.svg), falla, limitaciones, versión/fecha/origen y confirmación de cierre.

#### CU-04 — Visualizar y revisar alertas priorizadas

**Reglas comunes:** `ADR-018` para transiciones; ámbito autorizado y mínimo privilegio; `risk_origin` siempre visible; vacío no es error; `DESACTUALIZADO` no es vigente; no existe estado `REVISADA`; prioridad nivel/cobertura/probabilidad es criterio candidato bajo validación, no regla aprobada.

##### `ESC-CU04-01` — Consult critical alerts

- **Actor:** `ACT-02` Farmacéutico o `ACT-05` Administrador de farmacia.
- **Estado inicial y precondiciones:** actor autenticado; ámbito de centros resuelto; resultados consultables con fecha, vigencia y estados.
- **Disparador:** actor abre el panel y solicita alertas críticas.
- **Pasos:** 1. El sistema verifica identidad, rol y ámbito (`RNF-18`). 2. El actor aplica filtro de nivel `CRITICO` y centro (`RF-04`). 3. El sistema consulta, ordena con el criterio declarado y separa indeterminados (`RF-04`, `RNF-12`). 4. Presenta medicamento, centro, origen, estado, actualización y limitaciones (`RF-12`, `RF-13`, `RNF-12`). 5. El actor abre una alerta para su detalle y acción sugerida (`RF-13`).
- **Resultado y postcondición:** lista crítica autorizada y detalle disponible; no se afirma que la acción sugerida sea orden de compra.
- **Flujos alternos/excepciones:** sin críticas pero con medios → informa ausencia y permite consultar medios (`FA-02`); sin coincidencias → vacío editable (`FA-01`); error → no presenta lista válida (`FE-01`).
- **Trazabilidad:** requisitos `RF-04`, `RF-12`, `RF-13`, `RNF-12`, `RNF-14`, `RNF-18`; prototipo [`prototipo-cu04.svg`](prototipos/prototipo-cu04.svg), filtros, lista priorizada, detalle y acción sugerida.

##### `ESC-CU04-02` — Check without results

- **Actor:** `ACT-02` o `ACT-05` autorizado.
- **Estado inicial y precondiciones:** sesión válida, ámbito resuelto y filtros editables; no se presupone existencia de coincidencias.
- **Disparador:** actor consulta con filtros que no encuentran alertas.
- **Pasos:** 1. El sistema valida el ámbito (`RNF-18`). 2. Consulta resultados para los filtros elegidos (`RF-04`). 3. Determina conjunto vacío sin convertirlo en error (`RF-04`). 4. Presenta estado vacío y conserva filtros para limpiar/modificar (`RNF-12`).
- **Resultado y postcondición:** no se presentan datos inventados ni lista parcial; la consulta queda explícitamente `VACIO`.
- **Flujos alternos/excepciones:** filtros demasiado restrictivos → actor los modifica (`FA-01`); fallo de consulta → `ERROR`, no `VACIO` (`FE-01`); ámbito no autorizado → rechazo sin revelar datos (`FE-02`).
- **Trazabilidad:** requisitos `RF-04`, `RNF-12`, `RNF-18`; prototipo [`prototipo-cu04.svg`](prototipos/prototipo-cu04.svg), panel `VACIO`, filtros editables y contraste con `ERROR`.

##### `ESC-CU04-03` — Review alert detail

- **Actor:** `ACT-02` o `ACT-05` autorizado.
- **Estado inicial y precondiciones:** alerta seleccionable dentro del ámbito; predicción con origen, cobertura, fecha de corte, versión y vigencia disponibles o declarados ausentes.
- **Disparador:** actor abre el detalle de una alerta desde la lista.
- **Pasos:** 1. El sistema revalida ámbito y permisos (`RNF-18`). 2. Recupera evidencia y metadatos de la alerta (`RF-13`, `RNF-14`). 3. Muestra nivel, resultado, origen ML/fallback, cobertura, fecha, versión, vigencia y limitaciones (`RF-12`, `RF-13`, `RNF-12`). 4. Presenta acción sugerida contextual sin ejecutarla automáticamente (`RF-04`).
- **Resultado y postcondición:** detalle comprensible y auditable; ausencia de explicación se muestra como limitación, no se inventa.
- **Flujos alternos/excepciones:** explicación ausente → muestra “no disponible” (`FA-04`); predicción desactualizada → etiqueta y edad (`FA-03`); acceso fuera de ámbito → `FE-02`.
- **Trazabilidad:** requisitos `RF-04`, `RF-12`, `RF-13`, `RNF-12`, `RNF-14`, `RNF-18`; prototipo [`prototipo-cu04.svg`](prototipos/prototipo-cu04.svg), “Detalle y acción sugerida” y evidencia visible.

##### `ESC-CU04-04` — Register alert review

- **Actor:** `ACT-02` o `ACT-05` autorizado.
- **Estado inicial y precondiciones:** detalle abierto; actor autorizado para la alerta; estado actual y transiciones válidas de `ADR-018` disponibles.
- **Disparador:** actor selecciona registrar revisión y confirma comentario/estado objetivo.
- **Pasos:** 1. El actor introduce comentario y transición objetivo (`RF-14`). 2. El sistema valida permisos y transición de `ADR-018` (`RF-14`, `RNF-18`). 3. Registra actor, fecha, estado previo, estado nuevo y comentario (`RF-14`, `RNF-15`). 4. Confirma la acción sin crear `REVISADA` (`RNF-15`).
- **Resultado y postcondición:** transición canónica persistida y auditable; la alerta no se elimina automáticamente.
- **Flujos alternos/excepciones:** transición válida → registra (`FA-05`); transición inválida → rechaza sin mutar (`FE-03`); comentario o permiso insuficiente → solicita corrección/rechaza sin registro.
- **Trazabilidad:** requisitos `RF-04`, `RF-14`, `RNF-15`, `RNF-18`; prototipo [`prototipo-cu04.svg`](prototipos/prototipo-cu04.svg), “Registrar revisión”, confirmación y nota “No existe REVISADA”.

##### `ESC-CU04-05` — Check outdated prediction

- **Actor:** `ACT-02` o `ACT-05` autorizado.
- **Estado inicial y precondiciones:** resultado consultable con fecha de corte/actualización anterior a la vigencia declarada o con `inventory_state=DESACTUALIZADO`.
- **Disparador:** actor consulta o abre la predicción desactualizada.
- **Pasos:** 1. El sistema consulta resultado y vigencia (`RF-04`, `RF-13`). 2. Compara fecha/estado con la política declarada (`RNF-12`, `RNF-14`). 3. Etiqueta `DESACTUALIZADO` y muestra fecha/edad y origen (`RF-13`). 4. Impide presentarlo como actual y comunica limitación (`RNF-12`).
- **Resultado y postcondición:** dato visible con advertencia; no se altera silenciosamente la predicción ni se convierte en vigente.
- **Flujos alternos/excepciones:** existe resultado posterior → prioriza el vigente según regla declarada; no existe fecha fiable → vigencia desconocida, no se afirma actualidad; error de consulta → `FE-01`.
- **Trazabilidad:** requisitos `RF-04`, `RF-13`, `RNF-12`, `RNF-14`, `RNF-18`; prototipo [`prototipo-cu04.svg`](prototipos/prototipo-cu04.svg), estado `DESACTUALIZADO`, fecha/edad y limitación.

##### `ESC-CU04-06` — Export filtered alerts

- **Actor:** `ACT-02` o `ACT-05` autorizado.
- **Estado inicial y precondiciones:** filtros aplicados; resultados dentro del ámbito; formato y permiso de exportación disponibles.
- **Disparador:** actor solicita exportar la vista filtrada.
- **Pasos:** 1. El sistema revalida identidad, ámbito y filtros (`RNF-18`). 2. Congela el conjunto autorizado y conserva criterio/fecha (`RF-04`, `RNF-14`). 3. Genera PDF/CSV identificable con estados, origen y limitaciones (`RF-04`, `RF-12`, `RF-13`). 4. Registra solicitud y confirma resultado (`RNF-15`).
- **Resultado y postcondición:** archivo autorizado, identificable y correspondiente a los filtros; no incluye datos fuera del ámbito.
- **Flujos alternos/excepciones:** sin coincidencias → exportación vacía solo si el formato lo permite y se declara (`FA-01`); ámbito no autorizado → rechazo (`FE-02`); generación fallida → no presenta archivo incompleto (`FE-04`).
- **Trazabilidad:** requisitos `RF-04`, `RF-12`, `RF-13`, `RNF-12`, `RNF-14`, `RNF-15`, `RNF-18`; prototipo [`prototipo-cu04.svg`](prototipos/prototipo-cu04.svg), `EXPORTACION`, `CONFIRMACION` y filtros.

## 7. Prototipos y trazabilidad de interacción

Los prototipos son conceptos, no pantallas implementadas ni evidencia de datos institucionales:

- [Prototipo CU-03](prototipos/prototipo-cu03.svg): caso → escenarios `ESC-CU03-01..05` → pasos → regla/criterio → `RF-03`, `RNF-03`, `RNF-12`, `RNF-14`; estados MVP inicial, ejecutando, completada/fallida y confirmación; `COMPLETADA_CON_LIMITACIONES`/`BLOQUEADO` permanecen rotulados como `<<propuesto>>`/`<<diferido>>` ADR-005; distingue ML/fallback.
- [Prototipo CU-04](prototipos/prototipo-cu04.svg): caso → escenarios `ESC-CU04-01..06` → pasos → regla/criterio → requisitos trazados; resultados, vacío, error, desactualizado, acción sugerida, estado canónico, revisión/confirmación y exportación.

## 8. Matriz resumida de trazabilidad

| Caso | Requisitos canónicos | Escenarios |
|---|---|---|
| CU-01 | `RF-01` | `ESC-CU01-01..04` |
| CU-02 | `RF-02` | `ESC-CU02-01..04` |
| CU-03 | `RF-03`, `RNF-03`, `RNF-12`, `RNF-14` | `ESC-CU03-01..05` |
| CU-04 | `RF-04`, `RF-12`, `RF-13`, `RF-14`, `RNF-12`, `RNF-14`, `RNF-15`, `RNF-18` | `ESC-CU04-01..06` |
| CU-05 | `RF-05`, `RNF-05` | `ESC-CU05-01..05` |
| CU-06 | `RF-06`, `RNF-06` | `ESC-CU06-01..04` |

`RF-09` pertenece a `CU-09`; solo puede aparecer como dependencia de datos de CU-03 con esa nota. `RF-05` pertenece a `CU-05`/`CU-13`.

## 9. Conflictos y límites para F2–F3

- La continuidad de F2–F3 debe conservar los IDs `CU-03`, `CU-04`, `ESC-CU03-01..05` y `ESC-CU04-01..06`.
- No se modifican aquí `docs/design/` ni diagramas de Seguimientos 2–3. Si sus artefactos aún contienen nombres/estados antiguos, el conflicto queda diferido a Seguimiento 2.
- Permanecen abiertos la validación institucional de actores/roles, contrato SALMI, fórmula operativa completa, umbrales, vigencia, permisos de transición, medición de rendimiento y protocolo SUS.

## Referencias

- [`requirements/use-case-catalog.md`](../requirements/use-case-catalog.md)
- [`requirements/scenario-catalog.md`](../requirements/scenario-catalog.md)
- [`requirements/traceability-matrix.md`](../requirements/traceability-matrix.md)
- [`requirements/actors-and-goals.md`](../requirements/actors-and-goals.md)
- [`requirements/clarifications.md`](../requirements/clarifications.md)
- [`academic/follow-ups.md`](../academic/follow-ups.md)
