"use client";

import { Badge } from "../../app/PresentationPrimitives";
import { ageLabel, label } from "../shared/labels";
import type {
  AlertItem,
  AlertState,
  CatalogItem,
  DashboardFilters,
  InventoryItem,
  PredictionItem,
  Revision,
} from "../shared/types";
import RiskSummaryChart from "./RiskSummaryChart";

export type RiskAlertsFeatureProps = {
  visibleAlerts: AlertItem[];
  visiblePredictions: PredictionItem[];
  medicines: CatalogItem[];
  centers: CatalogItem[];
  inventoryById: Map<number, InventoryItem>;
  predictionById: Map<number, PredictionItem>;
  appliedFilters: DashboardFilters;
  riskCounts: Record<"CRITICA" | "MEDIA" | "BAJA" | "INDETERMINADO", number>;
  hasMediumAlerts: boolean;
  hasStaleInventory: boolean;
  selectedAlertId: number | null;
  selectedAlert: AlertItem | null;
  selectedPrediction: PredictionItem | undefined;
  selectedInventory: InventoryItem | undefined;
  availableTransitions: AlertState[];
  alertHistory: Revision[];
  alertHistoryState: "idle" | "loading" | "ready" | "error";
  reviewState: AlertState;
  reviewNote: string;
  reviewMessage: string;
  reviewConfirmation: Revision | null;
  exportMessage: string;
  onQueryMediumAlerts: () => void;
  onLoadAlertHistory: (alertId: number) => void;
  onCloseAlert: () => void;
  onReviewStateChange: (value: AlertState) => void;
  onReviewNoteChange: (value: string) => void;
  onSubmitReview: (event: React.FormEvent<HTMLFormElement>) => void;
  onExportAlerts: () => void;
};

export function RiskAlertsFeature({
  visibleAlerts,
  visiblePredictions,
  medicines,
  centers,
  inventoryById,
  predictionById,
  appliedFilters,
  riskCounts,
  hasMediumAlerts,
  hasStaleInventory,
  selectedAlertId,
  selectedAlert,
  selectedPrediction,
  selectedInventory,
  availableTransitions,
  alertHistory,
  alertHistoryState,
  reviewState,
  reviewNote,
  reviewMessage,
  reviewConfirmation,
  exportMessage,
  onQueryMediumAlerts,
  onLoadAlertHistory,
  onCloseAlert,
  onReviewStateChange,
  onReviewNoteChange,
  onSubmitReview,
  onExportAlerts,
}: RiskAlertsFeatureProps) {
  return (
    <>
      <RiskSummaryChart
        counts={riskCounts}
        status={hasStaleInventory ? "stale" : "ready"}
      />
      {visibleAlerts.length === 0 ? (
        <div className="state-panel empty-state">
          <p>
            {appliedFilters.level === "CRITICA"
              ? "No hay alertas críticas para los filtros seleccionados."
              : "No hay alertas dentro del ámbito y filtros seleccionados."}{" "}
            Esto es un estado vacío, no un error.
          </p>
          {appliedFilters.level === "CRITICA" && hasMediumAlerts && (
            <button type="button" onClick={onQueryMediumAlerts}>
              Consultar alertas MEDIA
            </button>
          )}
        </div>
      ) : (
        <section className="alert-panel" aria-labelledby="alerts-title">
          <div className="section-heading">
            <div>
              <p className="eyebrow">CU-04 · ESC-CU04-01</p>
              <h3 id="alerts-title">Alertas priorizadas para revisión</h3>
            </div>
            <span className="result-count">
              {visibleAlerts.length} resultados
            </span>
          </div>
          <p>
            Orden candidato: Crítica → Media → Baja → Indeterminado. Criterio
            bajo validación, no regla institucional.
          </p>
          <ul className="inventory-list">
            {visibleAlerts.map((alert) => {
              const prediction = predictionById.get(alert.prediccion_id);
              const inventory = inventoryById.get(alert.inventario_id);
              const medicine = medicines.find(
                (item) => item.id === inventory?.medicamento_id,
              );
              const center = centers.find(
                (item) => item.id === inventory?.centro_salud_id,
              );
              return (
                <li className="alert-row" key={alert.id}>
                  <span
                    className={`risk-tag risk-tag--${alert.nivel.toLowerCase()}`}
                  >
                    {label(alert.nivel)}
                  </span>
                  <div className="alert-row__main">
                    <strong>
                      {medicine?.nombre ??
                        `Medicamento ${inventory?.medicamento_id ?? ""}`}
                    </strong>
                    <span>
                      {center?.nombre ??
                        `Centro ${inventory?.centro_salud_id ?? ""}`}
                    </span>
                  </div>
                  <div className="alert-row__meta">
                    <span>Origen: {label(prediction?.origen)}</span>
                    <span>
                      Cobertura:{" "}
                      {prediction?.dias_cobertura == null
                        ? "Indeterminada"
                        : `${prediction.dias_cobertura.toFixed(1)} días`}
                    </span>
                    <span>Estado: {label(alert.estado)}</span>
                    {inventory?.estado === "DESACTUALIZADO" && (
                      <Badge tone="warning">DESACTUALIZADO</Badge>
                    )}
                  </div>
                  <button
                    className="button-secondary"
                    type="button"
                    onClick={() => void onLoadAlertHistory(alert.id)}
                  >
                    Ver detalle
                  </button>
                </li>
              );
            })}
          </ul>
        </section>
      )}
      <div className="export-row">
        <button
          className="button-secondary"
          type="button"
          onClick={onExportAlerts}
        >
          Consultar disponibilidad de exportación
        </button>
        {exportMessage && (
          <p role="status" aria-live="polite">
            {exportMessage}
          </p>
        )}
      </div>
      <section className="risk-panel" aria-labelledby="risk-title">
        <h3 id="risk-title">Riesgo operativo</h3>
        <p className="risk-disclaimer">
          Baseline operativa para apoyar la revisión de inventario. No es una
          predicción clínica ni representa una verdad institucional.
        </p>
        {visiblePredictions.length === 0 ? (
          <p className="state-panel empty-state">
            No hay resultados de riesgo disponibles.
          </p>
        ) : (
          <ul className="inventory-list">
            {visiblePredictions.map((prediction) => {
              const inventory = inventoryById.get(prediction.inventario_id);
              return (
                <li key={prediction.id}>
                  <strong>{label(prediction.nivel)}</strong> · Origen:{" "}
                  {label(prediction.origen)} · Modelo/versión:{" "}
                  {prediction.modelo_version} · Cobertura:{" "}
                  {prediction.dias_cobertura == null
                    ? "Indeterminada"
                    : `${prediction.dias_cobertura.toFixed(1)} días`}{" "}
                  · Generado: {prediction.generado_en} · Vigencia:{" "}
                  {inventory?.estado ? label(inventory.estado) : "No declarada"}
                  {inventory?.estado === "DESACTUALIZADO" && (
                    <Badge tone="warning"> DESACTUALIZADO</Badge>
                  )}
                  {prediction.nivel === "INDETERMINADO" && (
                    <p className="state-note">
                      Resultado indeterminado: faltan datos suficientes para
                      calcular un nivel.
                    </p>
                  )}
                  {prediction.limitaciones.length > 0 && (
                    <small>
                      Limitaciones: {prediction.limitaciones.join("; ")}
                    </small>
                  )}
                </li>
              );
            })}
          </ul>
        )}
      </section>
      {selectedAlertId !== null && (
        <section className="review-panel" aria-labelledby="review-title">
          <div className="section-heading">
            <div>
              <p className="eyebrow">ESC-CU04-03 · ESC-CU04-04</p>
              <h3 id="review-title">Detalle y revisión de alerta</h3>
            </div>
            <button
              className="button-secondary"
              type="button"
              onClick={onCloseAlert}
            >
              Cerrar detalle
            </button>
          </div>
          {alertHistoryState === "loading" && (
            <p role="status">Cargando detalle…</p>
          )}
          {alertHistoryState === "error" && (
            <p role="alert">No se pudo cargar el detalle.</p>
          )}
          {selectedAlert && selectedInventory && (
            <dl className="detail-grid">
              <dt>Medicamento</dt>
              <dd>
                {medicines.find(
                  (item) => item.id === selectedInventory.medicamento_id,
                )?.nombre ?? selectedInventory.medicamento_id}
              </dd>
              <dt>Centro</dt>
              <dd>
                {centers.find(
                  (item) => item.id === selectedInventory.centro_salud_id,
                )?.nombre ?? selectedInventory.centro_salud_id}
              </dd>
              <dt>Nivel / estado de alerta</dt>
              <dd>
                {label(selectedAlert.nivel)} / {label(selectedAlert.estado)}
              </dd>
              <dt>Origen</dt>
              <dd>
                {selectedPrediction
                  ? label(selectedPrediction.origen)
                  : "No disponible en el contrato API"}
              </dd>
              <dt>Modelo / versión</dt>
              <dd>
                {selectedPrediction?.modelo_version ??
                  "No disponible en el contrato API"}
              </dd>
              <dt>Resultado</dt>
              <dd>
                {selectedPrediction?.nivel
                  ? label(selectedPrediction.nivel)
                  : "Estado de resultado no disponible en la API"}
              </dd>
              <dt>Cobertura</dt>
              <dd>
                {selectedPrediction?.dias_cobertura == null
                  ? "Indeterminada"
                  : `${selectedPrediction.dias_cobertura.toFixed(1)} días`}
              </dd>
              <dt>Fecha de corte</dt>
              <dd>No disponible en el contrato API</dd>
              <dt>Vigencia y edad</dt>
              <dd>
                <Badge
                  tone={
                    selectedInventory.estado === "DESACTUALIZADO"
                      ? "warning"
                      : "neutral"
                  }
                >
                  {label(selectedInventory.estado)}
                </Badge>{" "}
                · {ageLabel(selectedInventory.actualizado_en)}
              </dd>
              <dt>Explicación</dt>
              <dd>
                No disponible en el contrato API; no se inventa una explicación.
              </dd>
              <dt>Limitaciones</dt>
              <dd>
                {selectedPrediction?.limitaciones.length
                  ? selectedPrediction.limitaciones.join("; ")
                  : "No declaradas por la API"}
              </dd>
              <dt>Acción sugerida</dt>
              <dd>
                Revisar inventario y registrar una transición autorizada; no es
                una orden de compra.
              </dd>
            </dl>
          )}
          <p>
            El detalle conserva estados canónicos y no usa REVISADA. La acción
            sugerida es informativa.
          </p>
          {alertHistoryState === "ready" && (
            <>
              {alertHistory.length === 0 ? (
                <p>No hay revisiones anteriores.</p>
              ) : (
                <ul>
                  {alertHistory.map((revision) => (
                    <li key={revision.id}>
                      {revision.fecha}: {label(revision.estado_anterior)} →{" "}
                      {label(revision.estado_nuevo)} · {revision.actor} ·{" "}
                      {revision.observacion ?? "Sin observación"}
                    </li>
                  ))}
                </ul>
              )}
              {availableTransitions.length > 0 ? (
                <form onSubmit={onSubmitReview}>
                  <p className="transition-preview">
                    {label(selectedAlert?.estado)}{" "}
                    <span aria-hidden="true">→</span>{" "}
                    <strong>{label(reviewState)}</strong>
                  </p>
                  <label>
                    Estado objetivo
                    <select
                      value={reviewState}
                      onChange={(event) =>
                        onReviewStateChange(event.target.value as AlertState)
                      }
                    >
                      {availableTransitions.map((transition) => (
                        <option key={transition} value={transition}>
                          {label(transition)}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label>
                    Observación
                    <textarea
                      required
                      value={reviewNote}
                      onChange={(event) =>
                        onReviewNoteChange(event.target.value)
                      }
                    />
                  </label>
                  <button type="submit">Confirmar transición</button>
                </form>
              ) : (
                <p className="state-panel">
                  Esta alerta está cerrada y no admite más transiciones.
                </p>
              )}
            </>
          )}
          {reviewMessage && (
            <p role="status" aria-live="polite">
              {reviewMessage}
            </p>
          )}
          {reviewConfirmation && (
            <dl
              className="confirmation-grid"
              aria-label="Confirmación persistida"
            >
              <dt>Actor</dt>
              <dd>{reviewConfirmation.actor}</dd>
              <dt>Fecha</dt>
              <dd>{reviewConfirmation.fecha}</dd>
              <dt>Estado anterior</dt>
              <dd>{label(reviewConfirmation.estado_anterior)}</dd>
              <dt>Estado nuevo</dt>
              <dd>{label(reviewConfirmation.estado_nuevo)}</dd>
              <dt>Observación</dt>
              <dd>{reviewConfirmation.observacion ?? "Sin observación"}</dd>
              <dt>Persistencia</dt>
              <dd>Confirmada por la respuesta de historial</dd>
            </dl>
          )}
        </section>
      )}
    </>
  );
}
