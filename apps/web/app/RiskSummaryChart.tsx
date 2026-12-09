"use client";

import { useMemo } from "react";
import styles from "./RiskSummaryChart.module.css";

const categories = ["CRITICA", "MEDIA", "BAJA", "INDETERMINADO"] as const;
const colors: Record<(typeof categories)[number], string> = {
  CRITICA: "#b42318",
  MEDIA: "#b54708",
  BAJA: "#027a48",
  INDETERMINADO: "#667085",
};

type Props = {
  counts: Record<(typeof categories)[number], number>;
};

export default function RiskSummaryChart({ counts }: Props) {
  const total = useMemo(
    () => categories.reduce((sum, category) => sum + counts[category], 0),
    [counts],
  );

  return (
    <section className={styles.container} aria-labelledby="risk-summary-heading">
      <h2 id="risk-summary-heading">Alertas por nivel</h2>
      {total === 0 ? (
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
