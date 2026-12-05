# Plan refinado: reorganización de DeepPharma y bundle de Skills

**Estado:** refinado para revisión; no autoriza spec, implementación, issues, tickets ni publicación.
**Fuente de verdad:** requisitos aprobados y ADRs aceptados.
**Alcance:** plataforma DeepPharma + bundle canónico de Skills como una sola unidad.

## Objetivo

Reorganizar sin ruptura conceptual, completar requisitos académicos y preparar un
contrato trazable, reversible y verificable para una futura spec. Los PDFs son
evidencia de diseño, no evidencia de implementación ni de producción institucional.

## Milestones e iniciativas confirmados

| ID | Milestone |
|---|---|
| M0 | Baseline |
| M1 | Setup/Gobernanza |
| M2 | Requisitos/Grill |
| M3 | Spec/Arquitectura |
| M4 | Contratos |
| M5 | Backend modular |
| M6 | Frontend |
| M7 | Datos/ML/Jobs |
| M8 | Seguridad/Operación |
| M9 | Validación/Release |

Iniciativas: **Gobernanza**, **Producto**, **Datos/ML**, **Experiencia**,
**Plataforma** y **Calidad**.

## Taxonomía y campos

Types: `Initiative`, `Epic`, `Feature`, `Requirement`, `Design`, `ADR`, `Task`,
`Bug`, `Refactor`, `Test`, `Security`, `Documentation`, `Research`, `Operations`,
`Spike`, `Release`.

Priority: `P0 Critical`, `P1 High`, `P2 Medium`, `P3 Low`. Risk: `R0 Blocker`,
`R1 High`, `R2 Medium`, `R3 Low`, `R4 Accepted`. Effort: `XS`, `S`, `M`, `L`, `XL`.
Evidence status: `Not started`, `Draft`, `Partial`, `Verified`, `Accepted`,
`Superseded`.

Areas: `Product`, `Requirements`, `Domain`, `API`, `Backend`, `Frontend`, `UX`,
`Data`, `ML`, `Security`, `Infrastructure`, `DevOps`, `QA`, `Accessibility`,
`Documentation`, `Academic`, `Skills`, `Release`.

Campos obligatorios: `id`, `title`, `type`, `initiative`, `milestone`, `area`,
`owner`, `priority`, `risk`, `effort`, `status`, `source`, `acceptanceCriteria`,
`dependencies`, `evidenceStatus`, `evidence`, `reviewers`, `createdAt`, `updatedAt`
y `releaseTarget`. Hay un único `Owner` por item.

Relaciones completas: `parent/child`, `dependsOn`, `blocks/blockedBy`, `implements`,
`validatedBy`, `evidencedBy`, `supersedes`, `relatedTo` y `releasedIn`. Las
relaciones deben resolver a destinos existentes y la evidencia debe tener fuente.

## Estados y gates

`Ready`, `Review`, `Validating`, `Done` y `Released` son estados contractuales con
gates completos, no simples labels:

| Estado | Gate requerido |
|---|---|
| Ready | Fuente, owner, campos, relaciones, criterios, dependencias, riesgos y plan de evidencia completos. |
| Review | Rama corta, implementación acotada, tests, seguridad, diff, evidencia y reviewers; sin bloqueos abiertos. |
| Validating | Gates técnicos y académicos ejecutados, trazabilidad completa, contrato, accesibilidad, observabilidad, backup y rollback comprobados. |
| Done | Validación aprobada, evidencia `Accepted`, revisión independiente y documentación actualizada. |
| Released | Aprobación de release, paquete completo, backup verificado, downtime registrado, rollback probado/evidenciado y observabilidad activa. |

El terminado técnico/académico no afirma producción institucional; esa aprobación
se mantiene separada.

## Flujo de entrega y corte contractual

Flujo obligatorio: **spec -> ready -> rama corta -> implementación -> tests ->
evidencia -> revisión -> merge -> release**. No hay cambios directos en `main`.

Los contratos incompatibles se rehacen mediante un único corte, sin ventana de
compatibilidad transitoria. El corte requiere backup verificado antes del cambio,
downtime explícito, migración, validación posterior y rollback mediante restauración
del backup si cualquier gate falla.

## Paleta WCAG aprobada

| Token | Hex | Uso |
|---|---|---|
| canvas | `#FFFFFF` | Fondo |
| text | `#172B4D` | Texto principal |
| muted | `#42526E` | Texto secundario |
| primary | `#0052CC` | Acción/enlace |
| success | `#006644` | Éxito |
| warning | `#974F0C` | Advertencia |
| danger | `#BF2600` | Error/bloqueo |
| info | `#0747A6` | Información |
| border | `#6B778C` | Bordes |

El significado nunca depende solo del color: se muestra también con texto o icono.

## Paquete de evidencia completo

Cada item debe reunir requisitos/fuente, ADR o design, diff, tests, seguridad,
accesibilidad, observabilidad, evidencia académica aplicable, backup/downtime/
rollback, revisión independiente, aprobación y release. `Verified` representa una
comprobación; `Accepted` agrega aceptación autorizada.

## Secuencia de refinamiento

1. Consolidar requisitos aprobados, ADRs aceptados y límites de evidencia.
2. Mantener el mapa común de plataforma y bundle sin crear spec ni work items.
3. Aplicar este contrato de milestones, iniciativas, tipos, campos, relaciones,
   estados, gates, colores, flujo y evidencia.
4. Preparar el diseño operativo del corte único con backup, downtime y restauración.
5. Completar después la matriz requisito-evidencia y los valores institucionales.
6. Validar schema/JSON, enlaces y `git diff --check`.

## Decisiones abiertas y salida

Siguen abiertos los valores concretos de RPO/RTO, downtime máximo, autoridad nominal
de rollback, inventario final de consumidores y mapeo requisito-evidencia. No se
crean specs, issues, tickets, milestones, projects, ramas ni PRs en esta fase.

La salida queda lista para revisión cuando el artefacto grill-with-docs valida su
schema, los enlaces resuelven, el diff pasa y estas decisiones abiertas siguen
visibles. Siguiente consumidor: `spec-driven-development`, después de aprobación.
