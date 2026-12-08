"use client";

import { useCallback, useEffect, useState } from "react";

type InventoryItem = {
  id: number;
  medicamento_id: number;
  centro_salud_id: number;
  stock_actual: number;
  periodo: string | null;
  actualizado_en: string;
  version: number;
  estado: string;
  provenance?: {
    fuente: string;
    actor: string;
    registrado_en: string;
    traceId?: string;
    previous_hash?: string | null;
    integrity_hash?: string | null;
  } | null;
};
type InventoryHistoryItem = {
  id: number;
  stock_anterior: number;
  stock_nuevo: number;
  fuente: string;
  registrado_en: string;
  periodo: string | null;
  version: number;
  estado: string;
  actualizado_en: string;
  previous_hash: string | null;
  integrity_hash: string | null;
};

type CatalogItem = { id: number; nombre: string };
type AlertItem = {
  id: number;
  inventario_id: number;
  nivel: string;
  estado: string;
};
type PredictionItem = {
  id: number;
  nivel: string;
  modelo_version: string;
  origen: string;
  dias_cobertura: number | null;
  traceId?: string;
};

const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export function InventoryPanel() {
  const [token, setToken] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [authMessage, setAuthMessage] = useState("");
  const [items, setItems] = useState<InventoryItem[]>([]);
  const [medicamentos, setMedicamentos] = useState<CatalogItem[]>([]);
  const [centros, setCentros] = useState<CatalogItem[]>([]);
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [predictions, setPredictions] = useState<PredictionItem[]>([]);
  const [state, setState] = useState<"loading" | "ready" | "error">("loading");
  const [medicamentoId, setMedicamentoId] = useState("");
  const [centroSaludId, setCentroSaludId] = useState("");
  const [stockActual, setStockActual] = useState("");
  const [formMessage, setFormMessage] = useState("");
  const [filterMedicineId, setFilterMedicineId] = useState("");
  const [filterCenterId, setFilterCenterId] = useState("");
  const [filterPeriod, setFilterPeriod] = useState("");
  const [filterDate, setFilterDate] = useState("");
  const [filterState, setFilterState] = useState("");
  const [selectedInventoryId, setSelectedInventoryId] = useState<number | null>(
    null,
  );
  const [history, setHistory] = useState<InventoryHistoryItem[]>([]);
  const [historyState, setHistoryState] = useState<
    "idle" | "loading" | "ready" | "error"
  >("idle");

  const loadInventory = useCallback(() => {
    if (!token) return;
    const params = new URLSearchParams();
    if (filterMedicineId) params.set("medicamento_id", filterMedicineId);
    if (filterCenterId) params.set("centro_salud_id", filterCenterId);
    if (filterPeriod) params.set("periodo", filterPeriod);
    if (filterDate) params.set("fecha", filterDate);
    if (filterState) params.set("estado", filterState);
    const query = params.toString();
    fetch(`${apiUrl}/api/v1/inventory${query ? `?${query}` : ""}`, {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((response) => {
        if (!response.ok) throw new Error("No se pudo consultar inventario");
        return response.json() as Promise<InventoryItem[]>;
      })
      .then((data) => {
        setItems(data);
        setState("ready");
      })
      .catch(() => setState("error"));
  }, [
    filterCenterId,
    filterDate,
    filterMedicineId,
    filterPeriod,
    filterState,
    token,
  ]);

  useEffect(() => {
    loadInventory();
    if (!token) return;
    Promise.all([
      fetch(`${apiUrl}/api/v1/catalog/medicamentos`).then((response) => response.json()),
      fetch(`${apiUrl}/api/v1/catalog/centros-salud`).then((response) => response.json()),
      fetch(`${apiUrl}/api/v1/alerts`, {
        headers: { Authorization: `Bearer ${token}` },
      }).then((response) => response.json()),
      fetch(`${apiUrl}/api/v1/predictions`, {
        headers: { Authorization: `Bearer ${token}` },
      }).then((response) => response.json()),
    ])
      .then(
        ([medicineData, centerData, alertData, predictionData]: [
          CatalogItem[],
          CatalogItem[],
          AlertItem[],
          PredictionItem[],
        ]) => {
        setMedicamentos(medicineData);
        setCentros(centerData);
         setAlerts(alertData);
         setPredictions(predictionData);
        setMedicamentoId(String(medicineData[0]?.id ?? ""));
        setCentroSaludId(String(centerData[0]?.id ?? ""));
        },
      )
      .catch(() => setState("error"));
  }, [loadInventory, token]);

  async function login(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const body = new URLSearchParams({ username, password });
    const response = await fetch(`${apiUrl}/token`, {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body,
    });
    if (!response.ok) {
      setAuthMessage("Credenciales inválidas.");
      return;
    }
    const data = (await response.json()) as { access_token: string };
    setToken(data.access_token);
    setAuthMessage("");
    setState("loading");
  }

  async function submitUpdate(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormMessage("");

    const response = await fetch(`${apiUrl}/api/v1/inventory`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        medicamento_id: Number(medicamentoId),
        centro_salud_id: Number(centroSaludId),
        stock_actual: Number(stockActual),
      }),
    });

    if (!response.ok) {
      setFormMessage("No se pudo registrar la actualización.");
      return;
    }

    setStockActual("");
    setFormMessage("Actualización registrada.");
    await fetch(`${apiUrl}/api/v1/risk/evaluate`, {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
    });
    const predictionsResponse = await fetch(`${apiUrl}/api/v1/predictions`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    if (predictionsResponse.ok) {
      setPredictions((await predictionsResponse.json()) as PredictionItem[]);
    }
    const alertsResponse = await fetch(`${apiUrl}/api/v1/alerts`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    if (alertsResponse.ok) {
      setAlerts((await alertsResponse.json()) as AlertItem[]);
    }
    loadInventory();
  }

  async function acknowledgeAlert(alertId: number) {
    const response = await fetch(`${apiUrl}/api/v1/alerts/${alertId}`, {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        estado: "RECONOCIDA",
        comentario: "Reconocida desde el dashboard",
      }),
    });
    if (response.ok) {
      setAlerts((current) =>
        current.map((alert) =>
          alert.id === alertId ? { ...alert, estado: "RECONOCIDA" } : alert,
        ),
      );
    }
  }

  async function loadHistory(inventoryId: number) {
    setSelectedInventoryId(inventoryId);
    setHistoryState("loading");
    const response = await fetch(
      `${apiUrl}/api/v1/inventory/${inventoryId}/history`,
      { headers: { Authorization: `Bearer ${token}` } },
    );
    if (!response.ok) {
      setHistoryState("error");
      return;
    }
    setHistory((await response.json()) as InventoryHistoryItem[]);
    setHistoryState("ready");
  }

  if (!token) {
    return (
      <form className="login-form" onSubmit={login}>
        <label>
          Usuario
          <input required value={username} onChange={(event) => setUsername(event.target.value)} />
        </label>
        <label>
          Contraseña
          <input
            required
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
        </label>
        <button type="submit">Iniciar sesión</button>
        {authMessage && <p role="alert">{authMessage}</p>}
      </form>
    );
  }
  if (state === "loading") return <p>Consultando inventario…</p>;
  if (state === "error") return <p role="alert">No se pudo cargar el inventario.</p>;
  return (
    <>
      <form className="inventory-filters" onSubmit={(event) => event.preventDefault()}>
        <fieldset>
          <legend>Filtros de inventario</legend>
          <label>
            Medicamento
            <select value={filterMedicineId} onChange={(event) => setFilterMedicineId(event.target.value)}>
              <option value="">Todos</option>
              {medicamentos.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.nombre}
                </option>
              ))}
            </select>
          </label>
          <label>
            Centro de salud
            <select value={filterCenterId} onChange={(event) => setFilterCenterId(event.target.value)}>
              <option value="">Todos</option>
              {centros.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.nombre}
                </option>
              ))}
            </select>
          </label>
          <label>
            Periodo
            <input value={filterPeriod} onChange={(event) => setFilterPeriod(event.target.value)} />
          </label>
          <label>
            Fecha de actualización
            <input type="date" value={filterDate} onChange={(event) => setFilterDate(event.target.value)} />
          </label>
          <label>
            Estado
            <select value={filterState} onChange={(event) => setFilterState(event.target.value)}>
              <option value="">Todos</option>
              <option value="ACTUAL">Actual</option>
              <option value="DESACTUALIZADO">Desactualizado</option>
            </select>
          </label>
        </fieldset>
      </form>
      <form className="inventory-form" onSubmit={submitUpdate}>
        <label>
          Medicamento
          <select
            required
            value={medicamentoId}
            onChange={(event) => setMedicamentoId(event.target.value)}
          >
            <option value="">Seleccionar medicamento</option>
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
            <option value="">Seleccionar centro</option>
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
        <button type="submit">Registrar actualización</button>
      </form>
      {formMessage && <p role="status">{formMessage}</p>}
      {alerts.length > 0 && (
        <aside className="alert-panel" aria-labelledby="alerts-title">
          <h3 id="alerts-title">Alertas activas</h3>
          <ul className="inventory-list">
            {alerts.map((alert) => (
              <li key={alert.id}>
                <strong>{alert.nivel}</strong> · Inventario {alert.inventario_id} ·{" "}
                {alert.estado}
                {alert.estado === "NUEVA" && (
                  <button
                    className="alert-action"
                    type="button"
                    onClick={() => acknowledgeAlert(alert.id)}
                  >
                    Reconocer
                  </button>
                )}
              </li>
            ))}
          </ul>
        </aside>
      )}
      {predictions.length > 0 && (
        <section className="risk-panel" aria-labelledby="risk-title">
          <h3 id="risk-title">Riesgo operativo</h3>
          <p className="risk-disclaimer">
            Este baseline determinista apoya la revisión de inventario. No es una
            predicción clínica ni representa una verdad institucional.
          </p>
          <ul className="inventory-list">
            {predictions.map((prediction) => (
              <li key={prediction.id}>
                <span aria-label={`Nivel ${prediction.nivel}`}>
                  Estado: {prediction.nivel}
                </span>{" "}
                · Origen: {prediction.origen} · Modelo:{" "}
                {prediction.modelo_version} · Cobertura:{" "}
                {prediction.dias_cobertura === null
                  ? "Indeterminada"
                  : `${prediction.dias_cobertura.toFixed(1)} días`}
              </li>
            ))}
          </ul>
        </section>
      )}
      {items.length === 0 ? (
        <p>No hay inventario registrado todavía.</p>
      ) : (
        <ul className="inventory-list">
            {items.map((item) => (
              <li key={item.id}>
                Medicamento{" "}
                {medicamentos.find((medicine) => medicine.id === item.medicamento_id)
                  ?.nombre ?? item.medicamento_id}{" "}
                · Centro{" "}
                {centros.find((center) => center.id === item.centro_salud_id)?.nombre ??
                  item.centro_salud_id}{" "}
                · <strong>{item.stock_actual} unidades</strong> ·{" "}
                 <small>
                   Periodo: {item.periodo ?? "Sin periodo"} · v{item.version} ·{" "}
                   {item.provenance?.fuente ?? "Sin procedencia"} · {item.estado} ·{" "}
                   Actualizado: {item.actualizado_en} · Integridad:{" "}
                   {item.provenance?.integrity_hash ?? "Sin hash"} · Previo:{" "}
                   {item.provenance?.previous_hash ?? "Sin hash"}
                 </small>
                 <button type="button" onClick={() => loadHistory(item.id)}>
                   Ver historial
                 </button>
               </li>
           ))}
         </ul>
       )}
      {selectedInventoryId !== null && (
        <section aria-labelledby="history-title">
          <h3 id="history-title">
            Historial del inventario {selectedInventoryId}
          </h3>
          {historyState === "loading" && <p>Cargando historial…</p>}
          {historyState === "error" && (
            <p role="alert">No se pudo cargar el historial.</p>
          )}
          {historyState === "ready" && (
            <ul>
              {history.map((entry) => (
                <li key={entry.id}>
                  {entry.registrado_en}: {entry.stock_anterior} →{" "}
                  {entry.stock_nuevo} · {entry.fuente} · {entry.estado} ·{" "}
                  Periodo: {entry.periodo ?? "Sin periodo"} · v{entry.version} ·{" "}
                  Actualizado: {entry.actualizado_en} · Integridad:{" "}
                  {entry.integrity_hash ?? "Sin hash"} · Previo:{" "}
                  {entry.previous_hash ?? "Sin hash"}
                </li>
              ))}
            </ul>
          )}
        </section>
      )}
    </>
  );
}
