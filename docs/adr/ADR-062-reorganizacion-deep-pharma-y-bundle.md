# ADR-062 — Reorganización de DeepPharma y del bundle de Skills

**Status:** Accepted
**Date:** 2026-12-05
**Decision-maker:** Project owner

## Context

DeepPharma debe reorganizarse sin romper conceptualmente el producto ni el
bundle de Skills, y debe completar sus requisitos académicos. La reorganización
abarca ambos ámbitos juntos: plataforma y bundle. Los requisitos aprobados y
los ADRs aceptados son la fuente de verdad; los PDFs académicos son evidencia
de diseño, no evidencia de implementación ni de producción institucional.

## Decision

1. La reorganización se ejecutará como una única revisión de contratos: los
   contratos incompatibles se rehacen en un corte único, sin mantener una
   compatibilidad transitoria entre versiones.
2. La migración se realizará en una ventana controlada con backup verificado,
   downtime explícito y rollback mediante restauración del backup.
3. El cierre requiere gates técnicos y académicos con evidencia reproducible.
   La producción institucional se valida en una vía separada y no se infiere
   desde los gates locales o académicos.
4. Los riesgos y decisiones no confirmadas permanecen visibles; no se elevan
   propuestas, parámetros ilustrativos o PDFs a requisitos institucionales.

## Consequences

- El alcance de plataforma y bundle debe conservar trazabilidad común.
- El corte único simplifica el estado final, pero concentra riesgo de migración.
- La ventana controlada exige definir backup, downtime, restauración y criterios
  de abortar antes de ejecutar cualquier migración.
- La evidencia académica puede demostrar diseño y completitud documental, pero
  no sustituye pruebas técnicas ni autorización institucional.

## Open decisions and risks

- Quedan por concretar los contratos finales, el inventario de consumidores y
  el orden operativo de la ventana de migración.
- Quedan por fijar los valores institucionales de RPO/RTO, duración máxima del
  downtime, criterios de éxito y autoridad para ejecutar el rollback.
- La producción institucional requiere evidencia, controles y aprobación
  separados de este cierre documental.
