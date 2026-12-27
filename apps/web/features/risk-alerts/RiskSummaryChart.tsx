"use client";

import { useMemo } from "react";
import styles from "./RiskSummaryChart.module.css";

const categories = ["CRITICA", "MEDIA", "BAJA", "INDETERMINADO"] as const;
const colors: Record<(typeof categories)[number], string> = {
  CRITICA: "var(--color-danger-text)",
  MEDIA: "var(--color-warning-text)",
  BAJA: "var(--color-success-text)",
  INDETERMINADO: "var(--color-neutral-9)",
};

type Props = {
  counts: Record<(typeof categories)[number], number>;
  status?: "ready" | "loading" | "error" | "stale" | "indeterminate";
  sourceStatus?: "ready" | "degraded";
};

export default function RiskSummaryChart({
  counts,
  status = "ready",
  sourceStatus = "ready",
}: Props) {
  const total = useMemo(
    () => categories.reduce((sum, category) => sum + counts[category], 0),
    [counts],
  );

  return (
    <section
      className={styles.container}
      aria-labelledby="risk-summary-heading"
    >
      <h2 id="risk-summary-heading">Alertas por nivel</h2>
      {status === "loading" ? (
        <p role="status">Cargando resumen de riesgos…</p>
      ) : status === "error" ? (
        <p role="alert">No se pudo cargar el resumen de riesgos.</p>
      ) : status === "stale" ? (
        <p role="status">
          Resumen desactualizado; revise la fuente antes de usarlo.
        </p>
      ) : status === "indeterminate" ? (
        <p role="status">
          Resumen indeterminado; no hay datos suficientes para interpretarlo.
        </p>
      ) : total === 0 ? (
        <p>No hay categorías de riesgo para mostrar.</p>
      ) : (
        <div
          className={styles.chart}
          role="img"
          aria-label={`Resumen de categorías de riesgo: ${categories
            .map((category) => `${category} ${counts[category]}`)
            .join(", ")}`}
        >
          {categories.map((category) => (
            <div className={styles.barGroup} key={category}>
              <div
                className={styles.bar}
                style={{
                  backgroundColor: colors[category],
                  height: `${Math.max((counts[category] / total) * 100, counts[category] ? 8 : 0)}%`,
                }}
                title={`${category}: ${counts[category]}`}
              />
              <span>{category}</span>
              <strong>{counts[category]}</strong>
            </div>
          ))}
        </div>
      )}
      {sourceStatus === "degraded" && (
        <p role="status">
          La fuente externa está degradada; estos conteos pueden estar
          incompletos.
        </p>
      )}
      <ul className={styles.list} aria-label="Conteo por categoría de riesgo">
        {categories.map((category) => (
          <li key={category}>
            <span
              className={styles.swatch}
              style={{ backgroundColor: colors[category] }}
              aria-hidden="true"
            />
            <span>{category}</span>
            <strong>{counts[category]}</strong>
          </li>
        ))}
      </ul>
      <p className={styles.note}>
        Conteos de alertas en el ámbito y filtros aplicados, sin interpretación
        de probabilidad ni regla de prioridad institucional.
      </p>
    </section>
  );
}
