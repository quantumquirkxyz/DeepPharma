# Catalog of scenarios

**Version:** 0.1
**Status:** Canonical complete catalog; selected F1 scenarios are identified in the follow-up
**Source:** specifications`CU-01`to`CU-19`and`SRC-06`

| ID | Use case | Type | Description | Test |
|---|---|---|---|---|
|ESC-CU01-01|CU-01| Main | Register a valid history file |CP-CU01-01|
|ESC-CU01-02|CU-01| Exception | Reject unsupported format |CP-CU01-02|
|ESC-CU01-03|CU-01| Alternate | Record data from external source available |CP-CU01-03|
|ESC-CU01-04|CU-01| Exception | Manage external source not available |CP-CU01-04|
|ESC-CU02-01|CU-02| Main | Reproducible training with valid data |CP-CU02-01|
|ESC-CU02-02|CU-02| Exception | Reject information leak |CP-CU02-02|
|ESC-CU02-03|CU-02| Exception | No model meets the minimum criterion |CP-CU02-03|
|ESC-CU02-04|CU-02| Alternate | Register recommended model pending approval |CP-CU02-04|
| ESC-CU03-01 | CU-03 | Main | Successful scheduled generation | CP-CU03-01 |
| ESC-CU03-02 | CU-03 | Alternate | Authorized manual execution | CP-CU03-02 |
| ESC-CU03-03 | CU-03 | Exception | Insufficient data for an entity | CP-CU03-03 |
| ESC-CU03-04 | CU-03 | Exception | Lack of approved model | CP-CU03-04 |
| ESC-CU03-05 | CU-03 | Exception | Failure with previous prediction available | CP-CU03-05 |
| ESC-CU04-01 | CU-04 | Main | Consult critical alerts | CP-CU04-01 |
| ESC-CU04-02 | CU-04 | Alternate | Check without results | CP-CU04-02 |
| ESC-CU04-03 | CU-04 | Alternate | Review alert detail | CP-CU04-03 |
| ESC-CU04-04 | CU-04 | Alternate | Register alert review | CP-CU04-04 |
| ESC-CU04-05 | CU-04 | Exception | Check outdated prediction | CP-CU04-05 |
| ESC-CU04-06 | CU-04 | Alternate | Export filtered alerts | CP-CU04-06 |
|ESC-CU05-01|CU-05| Main | Register valid update |CP-CU05-01|
|ESC-CU05-02|CU-05| Exception | Reject negative amount |CP-CU05-02|
|ESC-CU05-03|CU-05| Alternate | Consult inventory by center and medication |CP-CU05-03|
|ESC-CU05-04|CU-05| Exception | Resolve concurrency conflict |CP-CU05-04|
|ESC-CU05-05|CU-05| Alternate | Receive data via external adapter |CP-CU05-05|
|ESC-CU06-01|CU-06| Main | SUS assessment completed |CP-CU06-01|
|ESC-CU06-02|CU-06| Exception | Incomplete answers |CP-CU06-02|
|ESC-CU06-03|CU-06| Exception | Insufficient sample |CP-CU06-03|
|ESC-CU06-04|CU-06| Alternate | Finding associated with a screen |CP-CU06-04|
|ESC-CU07-01|CU-07| Main | Successful validation |CP-CU07-01|
|ESC-CU07-02|CU-07| Exception | Missing required columns |CP-CU07-02|
|ESC-CU07-03|CU-07| Exception | Duplicate and null data |CP-CU07-03|
|ESC-CU07-04|CU-07| Alternate | Revalidation of corrected version |CP-CU07-04|
|ESC-CU08-01|CU-08| Main | Successful reproducible preprocessing |CP-CU08-01|
|ESC-CU08-02|CU-08| Exception | Unvalidated set lock |CP-CU08-02|
|ESC-CU08-03|CU-08| Exception | Rejection due to information leak |CP-CU08-03|
|ESC-CU08-04|CU-08| Alternate | Reprocessing with new version |CP-CU08-04|
|ESC-CU09-01|CU-09| Main | Complete sync successful |CP-CU09-01|
|ESC-CU09-02|CU-09| Alternate | Incremental synchronization |CP-CU09-02|
|ESC-CU09-03|CU-09| Alternate | Using the mock adapter |CP-CU09-03|
|ESC-CU09-04|CU-09| Exception | External source not available |CP-CU09-04|
|ESC-CU09-05|CU-09| Exception | Incompatible response |CP-CU09-05|
|ESC-CU10-01|CU-10| Main | Successful evaluation of a model |CP-CU10-01|
|ESC-CU10-02|CU-10| Alternate | Comparison of candidate models |CP-CU10-02|
|ESC-CU10-03|CU-10| Exception | Information leak detection |CP-CU10-03|
|ESC-CU10-04|CU-10| Exception | Underperformance |CP-CU10-04|
|ESC-CU10-05|CU-10| Alternate | Metrics by segment |CP-CU10-05|
|ESC-CU11-01|CU-11| Main | Approve evaluated model |CP-CU11-01|
|ESC-CU11-02|CU-11| Exception | Incomplete report |CP-CU11-02|
|ESC-CU11-03|CU-11| Alternate | Remove current model |CP-CU11-03|
|ESC-CU11-04|CU-11| Alternate | Replace model preserving history |CP-CU11-04|
|ESC-CU12-01|CU-12| Main | Consult local explanation |CP-CU12-01|
|ESC-CU12-02|CU-12| Alternate | Consult model metadata |CP-CU12-02|
|ESC-CU12-03|CU-12| Alternate | Consult prediction with retired model |CP-CU12-03|
|ESC-CU12-04|CU-12| Exception | Explanation not available |CP-CU12-04|
|ESC-CU13-01|CU-13| Main | Consultation by center and medication |CP-CU13-01|
|ESC-CU13-02|CU-13| Alternate | Query without results |CP-CU13-02|
|ESC-CU13-03|CU-13| Exception | Outdated data query |CP-CU13-03|
|ESC-CU13-04|CU-13| Alternate | History query |CP-CU13-04|
|ESC-CU13-05|CU-13| Exception | Unauthorized scope |CP-CU13-05|
|ESC-CU14-01|CU-14| Main | Detail with complete evidence |CP-CU14-01|
|ESC-CU14-02|CU-14| Exception | Outdated prediction |CP-CU14-02|
|ESC-CU14-03|CU-14| Alternate | Linked explanation |CP-CU14-03|
|ESC-CU14-04|CU-14| Exception | Unauthorized access |CP-CU14-04|
|ESC-CU15-01|CU-15| Main | Acknowledge alert |CP-CU15-01|
|ESC-CU15-02|CU-15| Alternate | Escalate alert |CP-CU15-02|
|ESC-CU15-03|CU-15| Alternate | Register external replacement action |CP-CU15-03|
|ESC-CU15-04|CU-15| Alternate | Resolve alert |CP-CU15-04|
|ESC-CU15-05|CU-15| Exception | Invalid transition |CP-CU15-05|
|ESC-CU16-01|CU-16| Main | Critical notification attempt recorded (simulated; no institutional delivery) |CP-CU16-01|
|ESC-CU16-02|CU-16| Alternate | Alert visible on dashboard |CP-CU16-02|
|ESC-CU16-03|CU-16| Exception | External service not available |CP-CU16-03|
|ESC-CU16-04|CU-16| Alternate | Retry without duplication |CP-CU16-04|
|ESC-CU16-05|CU-16| Exception | Recipient not configured |CP-CU16-05|
|ESC-CU17-01|CU-17| Main | Alert report by center |CP-CU17-01|
|ESC-CU17-02|CU-17| Main | Inventory report by period |CP-CU17-02|
|ESC-CU17-03|CU-17| Exception | Report without data |CP-CU17-03|
|ESC-CU17-04|CU-17| Alternate | Authorized export |CP-CU17-04|
|ESC-CU17-05|CU-17| Exception | Rejection by area |CP-CU17-05|
|ESC-CU18-01|CU-18| Main | Create pharmacist user |CP-CU18-01|
|ESC-CU18-02|CU-18| Alternate | Assign scope by center |CP-CU18-02|
|ESC-CU18-03|CU-18| Alternate | Deactivate user |CP-CU18-03|
|ESC-CU18-04|CU-18| Exception | Reject elevation of privileges |CP-CU18-04|
|ESC-CU19-01|CU-19| Main | Configure mock adapter |CP-CU19-01|
|ESC-CU19-02|CU-19| Alternate | Test source without activating it |CP-CU19-02|
|ESC-CU19-03|CU-19| Main | Activate authorized source |CP-CU19-03|
|ESC-CU19-04|CU-19| Alternate | Rotate credentials |CP-CU19-04|
|ESC-CU19-05|CU-19| Exception | Incompatible contract |CP-CU19-05|

## 2. Academic detail for F1-selected scenarios

The following fichas complete the academic structure for every `ESC-CU03-01..05` and `ESC-CU04-01..06`. The canonical names in section 1 are unchanged. Each numbered step includes its requirement and prototype trace; the [Follow-up 1 document](../follow-ups/seguimiento-1-casos-de-uso.md) contains the expanded narrative and acceptance interpretation.

### CU-03 — Generate shortage risk predictions

**Common actors and rules:** the scheduled path is an internal event; the current academic manual realization uses `ACT-01`; `ACT-02`/`ACT-05` remain institution/RBAC-authorizable variants only. Apply `ADR-057`, keep `risk_level`, `risk_origin`, `risk_result_state`, `run_state` and `inventory_state` independent, never map `INDETERMINADO` to `OK`, and treat horizon/threshold/performance values as validation hypotheses or evaluation objectives.

| ID and canonical name | Actor | Initial state / preconditions | Trigger | Numbered steps with traceability | Result / postcondition | Alternate flows / exceptions | Rules applied | Prototype trace |
|---|---|---|---|---|---|---|---|---|
| `ESC-CU03-01` — Successful scheduled generation | Internal scheduled event | Configurable run; data available or absence declared; approved model and `ADR-057` available | Scheduled window arrives | 1. Create `PROGRAMADA` run (`RF-03`,`RNF-12`). 2. Set `PENDIENTE` then `EJECUTANDO` (`RF-03`). 3. Validate data and references (`RF-03`,`RNF-14`). 4. Apply formula and `MODELO_ML` (`RF-03`,`RNF-12`). 5. Persist and close (`RNF-12`,`RNF-14`). | Results by eligible entity; run `COMPLETADO`; available to CU-04 | Insufficient entity data -> `INDETERMINADO`/limitations (`FA-02`); unavailable source -> explicitly stale cut (`FA-04`); inference/persistence failure -> `FALLIDO` or limitations (`FE-03`) | `ADR-057`; provenance; independent states; no invented OK | `prototipo-cu03.svg`: initial, `EJECUTANDO`, `MODELO_ML`, completed confirmation |
| `ESC-CU03-02` — Authorized manual execution | `ACT-01` in current academic realization; `ACT-02`/`ACT-05` are institution/RBAC-authorizable variants only | Authenticated manual permission; scope, reason, configuration and data identified | Authorized actor requests manual run | 1. Select scope/period/horizon/reason (`RF-03`). 2. Validate permission and record `MANUAL` (`RNF-12`,`RNF-18`). 3. Create and validate run (`RF-03`,`RNF-14`). 4. Execute authorized route and persist provenance (`RNF-12`). 5. Show summary (`RF-03`). | Traceable run with responsible actor, reason and scope; MVP `COMPLETADO` or `FALLIDO` | Invalid configuration -> MVP `FALLIDO`; insufficient permission -> reject; technical failure -> `FE-03`; `BLOQUEADO`/`COMPLETADA_CON_LIMITACIONES` are `<<propuesto>>`/`<<diferido>>` ADR-005 extensions | Manual authorization; independent states; objective timing only | `prototipo-cu03.svg`: `MANUAL`, initial configuration, run states, confirmation; future states are deferred |
| `ESC-CU03-03` — Insufficient data for an entity | Scheduled event or authorized actor variant | Valid run in `EJECUTANDO`; entity lacks sufficient observations/denominator/references | Sufficiency validation detects gap | 1. Identify entity/field/period (`RF-03`). 2. Record cause and coverage (`RNF-12`,`RNF-14`). 3. Set `risk_result_state=INDETERMINADO` (`RF-03`). 4. Continue eligible entities and close MVP as `COMPLETADO` or `FALLIDO` according to persistence (`RNF-03`). | Entity remains `INDETERMINADO`, never `OK`; other results remain traceable | No processable entity -> MVP `FALLIDO`; `BLOQUEADO` and `COMPLETADA_CON_LIMITACIONES` are `<<propuesto>>`/`<<diferido>>` ADR-005 extensions; invalid formula data -> `FE-04` | `ADR-057`; explicit indeterminate; no silent default | `prototipo-cu03.svg`: “Datos insuficientes”, `INDETERMINADO`, limitations; future closure deferred |
| `ESC-CU03-04` — Lack of approved model | Scheduled event or authorized actor variant | Valid data/run; no approved model; fallback policy known | Model selection finds no approved model | 1. Record absence (`RNF-12`,`RNF-14`). 2. Check fallback authorization (`RF-03`). 3. If authorized, run and label `FALLBACK_DETERMINISTA` (`RF-03`,`RNF-12`). 4. Otherwise close MVP as `FALLIDO` (`RF-03`). 5. Persist decision (`RNF-14`). | Explicit ML or fallback result; no unapproved result is published | Incompatible schema -> `FE-02`; fallback failure -> `FE-03`; `BLOQUEADO` is a `<<propuesto>>`/`<<diferido>>` ADR-005 extension | Fallback is auditable degradation, not ML equivalence | `prototipo-cu03.svg`: ML/fallback routes; future `BLOQUEADO` branch is deferred |
| `ESC-CU03-05` — Failure with previous prediction available | Scheduled event or authorized `ACT-01` | Prior prediction identified; new run configured; source/model/persistence can fail | Failure occurs after prior result exists | 1. Record run/failure scope (`RF-03`,`RNF-14`). 2. Preserve prior date/version/origin (`RNF-12`,`RNF-14`). 3. Mark prior result `DESACTUALIZADO` (`RF-03`). 4. Close new run and communicate limitation (`RNF-03`,`RNF-12`). | Prior result remains identifiable but not current; no silent replacement | Authorized fallback is a separate result; unverifiable persistence remains `FALLIDO` | Do not present incomplete/current; preserve lineage | `prototipo-cu03.svg`: failure, limitations, version/date/origin, closure |

### CU-04 — View and manage prioritized alerts

**Common actors and rules:** `ACT-02`/`ACT-05` are variants subject to institutional RBAC/authorization; apply `ADR-018`, authorized scope/minimum privilege, visible origin, `VACIO` distinct from `ERROR`, `DESACTUALIZADO` not current, and no `REVISADA` state. The priority order is a candidate criterion pending validation.

| ID and canonical name | Actor | Initial state / preconditions | Trigger | Numbered steps with traceability | Result / postcondition | Alternate flows / exceptions | Rules applied | Prototype trace |
|---|---|---|---|---|---|---|---|---|
| `ESC-CU04-01` — Consult critical alerts | `ACT-02` or `ACT-05` | Authenticated actor; authorized centers; results with date/vigency/state | Open panel and request critical alerts | 1. Verify identity/role/scope (`RNF-18`). 2. Filter `CRITICO` and center (`RF-04`). 3. Query/order and separate indeterminate (`RF-04`,`RNF-12`). 4. Show origin/state/update/limits (`RF-12`,`RF-13`,`RNF-12`). 5. Open detail (`RF-13`). | Authorized critical list and detail; suggestion is not an automatic purchase | No critical but medium -> state absence (`FA-02`); no matches -> `FA-01`; query error -> `FE-01` | Scope; declared priority; visible origin and limitations | `prototipo-cu04.svg`: filters, prioritized list, detail/action |
| `ESC-CU04-02` — Check without results | `ACT-02` or `ACT-05` | Valid session/scope; editable filters; no assumed matches | Query returns no alerts | 1. Validate scope (`RNF-18`). 2. Query selected filters (`RF-04`). 3. Distinguish empty from error (`RF-04`). 4. Show `VACIO` and editable filters (`RNF-12`). | Explicit empty state; no fabricated/partial list | Change filters (`FA-01`); query failure -> `ERROR` (`FE-01`); unauthorized scope -> `FE-02` | Empty is not error; no disclosure | `prototipo-cu04.svg`: `VACIO`, filters, contrast with `ERROR` |
| `ESC-CU04-03` — Review alert detail | `ACT-02` or `ACT-05` | Alert in scope; evidence/origin/coverage/date/version/vigency available or declared absent | Open alert detail | 1. Revalidate scope (`RNF-18`). 2. Retrieve evidence (`RF-13`,`RNF-14`). 3. Show level/result/origin/coverage/date/version/limits (`RF-12`,`RF-13`,`RNF-12`). 4. Show contextual suggestion without executing it (`RF-04`). | Auditable detail; missing explanation is an explicit limitation | Missing explanation -> `FA-04`; stale result -> `FA-03`; unauthorized -> `FE-02` | Transparency; no invented explanation | `prototipo-cu04.svg`: detail/action panel and evidence |
| `ESC-CU04-04` — Register alert review | `ACT-02` or `ACT-05` | Detail open; actor authorized; valid `ADR-018` transitions known | Confirm review comment/target state | 1. Enter comment/transition (`RF-14`). 2. Validate permission and ADR transition (`RF-14`,`RNF-18`). 3. Record actor/date/previous/new/comment (`RF-14`,`RNF-15`). 4. Confirm without `REVISADA` (`RNF-15`). | Canonical auditable transition persisted; alert not silently removed | Valid transition -> `FA-05`; invalid -> `FE-03`; missing permission/comment -> reject without record | `ADR-018`; no invented state; audit fields | `prototipo-cu04.svg`: review, confirmation, “No existe REVISADA” |
| `ESC-CU04-05` — Check outdated prediction | `ACT-02` or `ACT-05` | Result has old cut/update date or `inventory_state=DESACTUALIZADO` | Query/open stale result | 1. Query result/vigency (`RF-04`,`RF-13`). 2. Compare date/state with declared policy (`RNF-12`,`RNF-14`). 3. Label stale and show age/origin (`RF-13`). 4. Prevent current presentation (`RNF-12`). | Warning is visible; prediction is not silently changed/current | Newer result -> prioritize by declared rule; unknown date -> unknown vigency; query error -> `FE-01` | Vigency and dates explicit; no false currentness | `prototipo-cu04.svg`: `DESACTUALIZADO`, date/age, limitation |
| `ESC-CU04-06` — Export filtered alerts | `ACT-02` or `ACT-05` | Filters applied; in-scope results; format/export permission available | Request filtered export | 1. Revalidate identity/scope/filters (`RNF-18`). 2. Freeze authorized set and date/criterion (`RF-04`,`RNF-14`). 3. Generate identified PDF/CSV with origin/limits (`RF-04`,`RF-12`,`RF-13`). 4. Record request and confirmation (`RNF-15`). | Identifiable export matches filters and scope | Empty export only if declared by format (`FA-01`); unauthorized -> `FE-02`; generation failure -> `FE-04` | Minimum privilege; reproducible filter context; audit | `prototipo-cu04.svg`: `EXPORTACION`, `CONFIRMACION`, filters |

### F2 realization and selection status

- F2 realiza formalmente `ESC-CU04-01` y `ESC-CU04-02`, conservando sus IDs canónicos.
- `ESC-CU04-01` tiene una traza compuesta de consulta/priorización y enlaza como subflujos las realizaciones independientes `ESC-CU04-03` (detalle) y `ESC-CU04-04` (registro de revisión); no las redefine ni fusiona.
- `ESC-CU04-02` sigue siendo consulta vacía y cambio explícito a `MEDIO`; vacío, error y resultados medios permanecen estados distintos.

### Selection and continuity status

- **Selected for F1 deepening:** all five `ESC-CU03-01..05` and all six `ESC-CU04-01..06`; these are the only scenarios with full fichas in this catalog and in `docs/follow-ups/seguimiento-1-casos-de-uso.md`.
- **Catalogued for later academic continuation:** `ESC-CU01-01..04`, `ESC-CU02-01..04`, `ESC-CU05-01..05` and `ESC-CU06-01..04` remain identified with their canonical names and tests in section 1. Their detailed academic fichas are post-F1 scope; this does not make their six use-case specifications context-only and does not change the rubric.
- **Additional cases:** `ESC-CU07-01..04` through `ESC-CU19-01..05` remain catalog entries for later consolidation.

## 3. Rules

- A scenario describes a specific path, not the entire use case.
- Main, critical and exception scenarios have priority for testing.
- Each scenario must derive from a numbered flow of its use case.
- Identifiers are stable and are not reused.
- F1-selected scenario steps must identify their requirement and prototype trace; the prototype is conceptual evidence, not implementation or institutional approval.
