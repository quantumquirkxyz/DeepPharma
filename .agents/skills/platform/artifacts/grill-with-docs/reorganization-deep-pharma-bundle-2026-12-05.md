# Grill With Docs: reorganización DeepPharma y bundle

**Artifact ID:** `reorganization-deep-pharma-bundle-2026-12-05`
**Operation ID:** `grill-with-docs-2026-12-05-deep-pharma-bundle`
**Estado:** refinado y pendiente de revisión; sin spec, tickets ni publicación

## Objetivo y alcance

Reorganizar conjuntamente la plataforma DeepPharma y el bundle canónico de Skills,
completar los requisitos académicos y dejar un contrato trazable para la fase de
spec. La fuente de verdad son requisitos aprobados y ADRs aceptados. Los PDFs son
solo evidencia de diseño.

## Milestones e iniciativas

Milestones: **M0 Baseline**, **M1 Setup/Gobernanza**, **M2 Requisitos/Grill**,
**M3 Spec/Arquitectura**, **M4 Contratos**, **M5 Backend modular**, **M6 Frontend**,
**M7 Datos/ML/Jobs**, **M8 Seguridad/Operación**, **M9 Validación/Release**.

Iniciativas: **Gobernanza**, **Producto**, **Datos/ML**, **Experiencia**,
**Plataforma** y **Calidad**.

## Taxonomía contractual

- **Types:** Initiative, Epic, Feature, Requirement, Design, ADR, Task, Bug, Refactor, Test, Security, Documentation, Research, Operations, Spike, Release.
- **Priority:** P0 Critical, P1 High, P2 Medium, P3 Low.
- **Risk:** R0 Blocker, R1 High, R2 Medium, R3 Low, R4 Accepted.
- **Area:** Product, Requirements, Domain, API, Backend, Frontend, UX, Data, ML, Security, Infrastructure, DevOps, QA, Accessibility, Documentation, Academic, Skills, Release.
- **Effort:** XS, S, M, L, XL.
- **Evidence status:** Not started, Draft, Partial, Verified, Accepted, Superseded.

## Campos, relaciones y ownership

Campos obligatorios para cada work item: `id`, `title`, `type`, `initiative`,
`milestone`, `area`, `owner`, `priority`, `risk`, `effort`, `status`, `source`,
`acceptanceCriteria`, `dependencies`, `evidenceStatus`, `evidence`, `reviewers`,
`createdAt`, `updatedAt` y `releaseTarget`. `owner` es único; los reviewers no
sustituyen ownership.

Relaciones obligatorias y completas: `parent/child`, `dependsOn`, `blocks/blockedBy`,
`implements`, `validatedBy`, `evidencedBy`, `supersedes`, `relatedTo` y
`releasedIn`. No se acepta un item sin padre cuando el tipo lo requiere, una
dependencia sin destino, ni una evidencia sin fuente.

## Gates

- **Ready:** fuente y owner únicos; campos completos; relaciones resueltas; criterios de aceptación verificables; dependencia y riesgo revisados; plan de evidencia definido.
- **Review:** implementación acotada a rama corta; tests y seguridad ejecutados; diff revisable; evidencia adjunta; reviewers asignados; sin bloqueos abiertos.
- **Validating:** gates técnicos y académicos ejecutados; trazabilidad requisito-evidencia completa; contrato, accesibilidad, observabilidad, backup y rollback comprobados; discrepancias registradas.
- **Done:** validación aprobada, evidencia en estado `Accepted`, revisión independiente aprobada y documentación actualizada; ningún claim institucional implícito.
- **Released:** aprobación de release, paquete de evidencia completo, migración ejecutada en ventana controlada o explícitamente no aplicable, backup verificado, downtime registrado, rollback probado o evidenciado y observabilidad activa.

## Flujo y corte contractual

Flujo único: **spec -> ready -> rama corta -> implementación -> tests -> evidencia ->
revisión -> merge -> release**. `main` no recibe cambios directos. Los contratos
incompatibles se rehacen en un único corte, sin compatibilidad transitoria. Antes
del corte se verifica el backup; se declara downtime; se valida después de migrar;
si falla un gate, el rollback es restauración del backup.

## Paleta WCAG aprobada

Canvas `#FFFFFF`; text `#172B4D`; muted `#42526E`; primary `#0052CC`; success
`#006644`; warning `#974F0C`; danger `#BF2600`; info `#0747A6`; border `#6B778C`.
Los estados siempre incluyen texto o icono además del color.

## Paquete de evidencia

Cada item reúne fuente/requisito, ADR o design, diff, tests, seguridad,
accesibilidad, observabilidad, evidencia académica cuando aplique, backup/downtime/
rollback, revisión independiente, aprobación y release. `Verified` prueba una
comprobación; `Accepted` requiere además decisión del owner/reviewer autorizado.

## Decisiones abiertas y límites

Siguen abiertos los valores concretos de RPO/RTO, downtime máximo, autoridad nominal
de rollback, inventario final de consumidores y mapeo requisito-evidencia. La
producción institucional tiene una vía de aprobación separada.

## Validación y siguiente consumidor

- JSON conforme a `grill-with-docs-artifact.schema.json`.
- JSON y Markdown comparten identificador y operación.
- Enlaces locales resueltos.
- `git diff --check` pasado.
- No se generaron specs, issues, tickets, ramas, PRs ni publicaciones.

Siguiente consumidor: revisión del plan y después `spec-driven-development`; no
ejecutar `to-tickets` ni implementación todavía.
