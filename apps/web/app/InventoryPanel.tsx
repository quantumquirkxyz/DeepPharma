"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { Empty } from "./ui";

type InventoryItem = {
  id: number;
  medicamento_id: number;
  centro_salud_id: number;
  stock_actual: number;
  actualizado_en: string;
  version?: number;
};
type CatalogItem = { id: number; nombre: string };
type AlertItem = {
  id: number;
  inventario_id: number;
  nivel: string;
  estado: string;
};
type Props = { token: string };
const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export function InventoryPanel({ token }: Props) {
  const [items, setItems] = useState<InventoryItem[]>([]);
  const [medicamentos, setMedicamentos] = useState<CatalogItem[]>([]);
  const [centros, setCentros] = useState<CatalogItem[]>([]);
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [state, setState] = useState<"loading" | "ready" | "error">("loading");
  const [medicamentoId, setMedicamentoId] = useState("");
  const [centroSaludId, setCentroSaludId] = useState("");
  const [stockActual, setStockActual] = useState("");
  const [message, setMessage] = useState("");
  const headers = useMemo(
    () => ({ Authorization: `Bearer ${token}` }),
    [token],
  );
  const load = useCallback(async () => {
    if (!token) return;
    setState("loading");
    try {
      const [inventory, medicine, centers, alertData] = await Promise.all([
        fetch(`${apiUrl}/api/v1/inventory`, { headers }),
        fetch(`${apiUrl}/api/v1/catalog/medicamentos`, { headers }),
        fetch(`${apiUrl}/api/v1/catalog/centros-salud`, { headers }),
        fetch(`${apiUrl}/api/v1/alerts`, { headers }),
      ]);
      if (
        ![inventory, medicine, centers, alertData].every(
          (response) => response.ok,
        )
      )
        throw new Error("No se pudo consultar inventario");
      const [inventoryData, medicineData, centerData, alertsData] =
        (await Promise.all([
          inventory.json(),
          medicine.json(),
          centers.json(),
          alertData.json(),
        ])) as [InventoryItem[], CatalogItem[], CatalogItem[], AlertItem[]];
      setItems(inventoryData);
      setMedicamentos(medicineData);
      setCentros(centerData);
      setAlerts(alertsData);
      setMedicamentoId((value) => value || String(medicineData[0]?.id ?? ""));
      setCentroSaludId((value) => value || String(centerData[0]?.id ?? ""));
      setState("ready");
    } catch (error) {
      setMessage(
        error instanceof Error
          ? error.message
          : "No se pudo cargar el inventario.",
      );
      setState("error");
    }
  }, [headers, token]);
  useEffect(() => {
    const timer = window.setTimeout(() => void load(), 0);
    return () => window.clearTimeout(timer);
  }, [load]);
  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage("");
    const response = await fetch(`${apiUrl}/api/v1/inventory`, {
      method: "POST",
      headers: {
        ...headers,
        "Content-Type": "application/json",
        "X-Trace-Id": crypto.randomUUID(),
      },
      body: JSON.stringify({
        medicamento_id: Number(medicamentoId),
        centro_salud_id: Number(centroSaludId),
        stock_actual: Number(stockActual),
      }),
    });
    if (!response.ok) {
      setMessage("No se pudo registrar la actualización.");
      return;
    }
    setStockActual("");
    setMessage("Actualización registrada.");
    await fetch(`${apiUrl}/api/v1/risk/evaluate`, { method: "POST", headers });
    await load();
  }
  async function acknowledge(id: number) {
    const response = await fetch(`${apiUrl}/api/v1/alerts/${id}`, {
      method: "PATCH",
      headers: { ...headers, "Content-Type": "application/json" },
      body: JSON.stringify({
        estado: "RECONOCIDA",
        observacion: "Reconocida desde el dashboard",
      }),
    });
    if (response.ok)
      setAlerts((current) =>
        current.map((item) =>
          item.id === id ? { ...item, estado: "RECONOCIDA" } : item,
        ),
      );
  }
  if (state === "loading")
    return (
      <div className="state-card">
        <span className="placeholder-icon">◌</span>
        <h2>Consultando inventario</h2>
        <p>Se consultan registros, catálogos y alertas reales.</p>
      </div>
    );
  if (state === "error")
    return (
      <div className="error-card" role="alert">
        <strong>No se pudo cargar Inventario</strong>
        <p>{message}</p>
        <button className="secondary-button" onClick={() => void load()}>
          Reintentar
        </button>
      </div>
    );
  return (
    <>
      <div className="toolbar">
        <div>
          <strong>Inventario actual</strong>
          <p>Actualizaciones con control de alcance y trazabilidad.</p>
        </div>
        <button className="secondary-button" onClick={() => void load()}>
          ↻ Actualizar
        </button>
      </div>
      <section className="panel">
        <div className="panel-heading">
          <div>
            <h2>Registrar actualización</h2>
            <p>Los datos se envían al contrato de inventario.</p>
          </div>
        </div>
        <form className="inventory-form form-grid" onSubmit={submit}>
          <label>
            Medicamento
            <select
              required
              value={medicamentoId}
              onChange={(event) => setMedicamentoId(event.target.value)}
            >
              {medicamentos.map((item) => (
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
              onChange={(event) => setCentroSaludId(event.target.value)}
            >
              {centros.map((item) => (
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
              onChange={(event) => setStockActual(event.target.value)}
            />
          </label>
          <button className="primary-button" type="submit">
            Registrar actualización
          </button>
        </form>
        {message && (
          <p className="inline-notice" role="status">
            {message}
          </p>
        )}
      </section>
      <div className="two-column">
        <section className="panel">
          <div className="panel-heading">
            <div>
              <h2>Existencias</h2>
              <p>{items.length} registros devueltos por API.</p>
            </div>
          </div>
          {items.length ? (
            <div className="simple-list">
              {items.map((item) => (
                <div className="simple-row" key={item.id}>
                  <div>
                    <strong>
                      {medicamentos.find(
                        (entry) => entry.id === item.medicamento_id,
                      )?.nombre ?? `Medicamento ${item.medicamento_id}`}
                    </strong>
                    <small>
                      {centros.find(
                        (entry) => entry.id === item.centro_salud_id,
                      )?.nombre ?? `Centro ${item.centro_salud_id}`}
                    </small>
                  </div>
                  <strong>{item.stock_actual} unidades</strong>
                </div>
              ))}
            </div>
          ) : (
            <Empty text="No hay inventario registrado." />
          )}
        </section>
        <section className="panel">
          <div className="panel-heading">
            <div>
              <h2>Alertas asociadas</h2>
              <p>Acciones disponibles según estado real.</p>
            </div>
          </div>
          {alerts.length ? (
            <div className="simple-list">
              {alerts.map((alert) => (
                <div className="simple-row" key={alert.id}>
                  <div>
                    <strong>{alert.nivel}</strong>
                    <small>
                      Inventario {alert.inventario_id} · {alert.estado}
                    </small>
                  </div>
                  {alert.estado === "NUEVA" && (
                    <button
                      className="small-button"
                      onClick={() => void acknowledge(alert.id)}
                    >
                      Reconocer
                    </button>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <Empty text="No hay alertas devueltas por API." />
          )}
        </section>
      </div>
    </>
  );
}
