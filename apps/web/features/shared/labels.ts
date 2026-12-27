const stateLabel: Record<string, string> = {
  ACTUAL: "Vigente",
  DESACTUALIZADO: "Desactualizado",
  INDETERMINADO: "Indeterminado",
  CRITICA: "Crítica",
  CRITICO: "Crítico",
  MEDIA: "Media",
  MEDIO: "Medio",
  BAJA: "Baja",
  NUEVA: "Nueva",
  RECONOCIDA: "Reconocida",
  EN_REVISION: "En revisión",
  RESUELTA: "Resuelta",
  DESCARTADA: "Descartada",
  MODELO_ML: "Modelo ML",
  FALLBACK_DETERMINISTA: "Baseline determinista",
  BASELINE_DETERMINISTA: "Baseline determinista",
};

export function label(value: string | null | undefined) {
  return value
    ? (stateLabel[value] ?? value.replaceAll("_", " "))
    : "No disponible";
}

export function ageLabel(timestamp: string | null | undefined) {
  if (!timestamp) return "Edad no disponible";
  const ageDays = Math.max(
    0,
    Math.floor((Date.now() - new Date(timestamp).getTime()) / 86400000),
  );
  return `${ageDays} ${ageDays === 1 ? "día" : "días"} de antigüedad`;
}
