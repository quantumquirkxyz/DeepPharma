"use client";

import { label } from "../shared/labels";
import type {
  CatalogItem,
  InventoryHistoryItem,
  InventoryItem,
} from "../shared/types";

export type InventoryFeatureProps = {
  items: InventoryItem[];
  medicines: CatalogItem[];
  centers: CatalogItem[];
  medicamentoId: string;
  centroSaludId: string;
  stockActual: string;
  formMessage: string;
  selectedInventoryId: number | null;
  history: InventoryHistoryItem[];
  historyState: "idle" | "loading" | "ready" | "error";
  onMedicineChange: (value: string) => void;
  onCenterChange: (value: string) => void;
  onStockChange: (value: string) => void;
  onSubmitUpdate: (event: React.FormEvent<HTMLFormElement>) => void;
  onLoadHistory: (inventoryId: number) => void;
};

export function InventoryFeature({
  items,
  medicines,
  centers,
  medicamentoId,
  centroSaludId,
  stockActual,
  formMessage,
  selectedInventoryId,
  history,
  historyState,
  onMedicineChange,
  onCenterChange,
  onStockChange,
  onSubmitUpdate,
  onLoadHistory,
}: InventoryFeatureProps) {
  return (
    <>
      <section aria-labelledby="inventory-list-title">
        <h3 id="inventory-list-title">Inventario dentro del ámbito</h3>
        {items.length === 0 ? (
          <p className="state-panel empty-state">
            No hay inventario registrado para estos filtros.
          </p>
        ) : (
          <ul className="inventory-list">
            {items.map((item) => (
              <li key={item.id}>
                <strong>{item.stock_actual} unidades</strong> ·{" "}
                {medicines.find(
                  (medicine) => medicine.id === item.medicamento_id,
                )?.nombre ?? `Medicamento ${item.medicamento_id}`}{" "}
                ·{" "}
                {centers.find((center) => center.id === item.centro_salud_id)
                  ?.nombre ?? `Centro ${item.centro_salud_id}`}
                <br />
                <small>
                  <span
                    className={
                      item.estado === "DESACTUALIZADO"
                        ? "badge warning"
                        : "badge"
                    }
                  >
                    {label(item.estado)}
                  </span>{" "}
                  · Periodo: {item.periodo ?? "No disponible"} · v{item.version}{" "}
                  · Fuente: {item.provenance?.fuente ?? "No disponible"} ·
                  Actor: {item.provenance?.actor ?? "No disponible"} ·
                  Actualizado: {item.actualizado_en}
                </small>{" "}
                <button
                  type="button"
                  onClick={() => void onLoadHistory(item.id)}
                >
                  Ver historial
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>
      <details className="secondary-workflow">
        <summary>Registrar actualización de inventario</summary>
        <p>
          Registra un ajuste autorizado de existencias. Cada cambio conserva su
          procedencia.
        </p>
        <form className="inventory-form" onSubmit={onSubmitUpdate}>
          <label>
            Medicamento
            <select
              required
              value={medicamentoId}
              onChange={(event) => onMedicineChange(event.target.value)}
            >
              <option value="">Seleccionar medicamento</option>
              {medicines.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.nombre}
                </option>
              ))}
            </select>
          </label>
          <label>
            Centro de salud
            <select
              required
              value={centroSaludId}
              onChange={(event) => onCenterChange(event.target.value)}
            >
              <option value="">Seleccionar centro</option>
              {centers.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.nombre}
                </option>
              ))}
            </select>
          </label>
          <label>
            Stock actual
            <input
              min="0"
              required
              type="number"
              value={stockActual}
              onChange={(event) => onStockChange(event.target.value)}
            />
          </label>
          <button type="submit">Registrar actualización</button>
        </form>
        {formMessage && (
          <p role="status" aria-live="polite">
            {formMessage}
          </p>
        )}
      </details>
      {selectedInventoryId !== null && (
        <section aria-labelledby="history-title">
          <h3 id="history-title">
            Historial del inventario {selectedInventoryId}
          </h3>
          {historyState === "loading" && (
            <p role="status">Cargando historial…</p>
          )}
          {historyState === "error" && (
            <p role="alert">No se pudo cargar el historial.</p>
          )}
          {historyState === "ready" &&
            (history.length === 0 ? (
              <p className="state-panel empty-state">
                No hay transiciones registradas.
              </p>
            ) : (
              <ul>
                {history.map((entry) => (
                  <li key={entry.id}>
                    {entry.registrado_en}: {entry.stock_anterior} →{" "}
                    {entry.stock_nuevo} · {entry.fuente} · {label(entry.estado)}{" "}
                    · Actor: {entry.actor}
                  </li>
                ))}
              </ul>
            ))}
        </section>
      )}
    </>
  );
}
