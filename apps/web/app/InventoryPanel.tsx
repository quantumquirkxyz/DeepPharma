"use client";

import { useCallback, useEffect, useMemo, useState } from "react";

type InventoryItem = {
  id: number;
  medicamento_id: number;
  centro_salud_id: number;
  stock_actual: number;
  periodo: string | null;
  actualizado_en: string;
  version: number;
  estado: "ACTUAL" | "DESACTUALIZADO" | string;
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
  actor: string;
  registrado_en: string;
  periodo: string | null;
  version: number;
  estado: string;
  actualizado_en: string;
  previous_hash: string | null;
  integrity_hash: string | null;
};
type CatalogItem = { id: number; nombre: string };
type AlertState =
  | "NUEVA"
  | "RECONOCIDA"
  | "EN_REVISION"
  | "RESUELTA"
  | "DESCARTADA";
type AlertItem = {
  id: number;
  inventario_id: number;
  prediccion_id: number;
  nivel: string;
  estado: AlertState;
  creada_en: string;
};
type PredictionItem = {
  id: number;
  inventario_id: number;
  nivel: string;
  modelo_version: string;
  origen: string;
  generado_en: string;
  dias_cobertura: number | null;
  limitaciones: string[];
  traceId?: string;
};
type Revision = {
  id: number;
  estado_anterior: string;
  estado_nuevo: string;
  actor: string;
  observacion: string | null;
  fecha: string;
  traceId?: string;
  correlationId?: string | null;
};
type RequestError = { message: string; traceId?: string };

const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const stateLabel: Record<string, string> = {
  ACTUAL: "Vigente",
  DESACTUALIZADO: "Desactualizado",
  INDETERMINADO: "Indeterminado",
  CRITICA: "Crítica",
  MEDIA: "Media",
  BAJA: "Baja",
  MODELO_ML: "Modelo ML",
  FALLBACK_DETERMINISTA: "Baseline determinista",
  BASELINE_DETERMINISTA: "Baseline determinista",
};

function label(value: string | null | undefined) {
  return value ? stateLabel[value] ?? value.replaceAll("_", " ") : "No disponible";
}

function ageLabel(timestamp: string | null | undefined) {
  if (!timestamp) return "Edad no disponible";
  const ageDays = Math.max(
    0,
    Math.floor((Date.now() - new Date(timestamp).getTime()) / 86400000),
  );
  return `${ageDays} ${ageDays === 1 ? "día" : "días"} de antigüedad`;
}

async function readResponse<T>(response: Response): Promise<T> {
  if (response.ok) return response.json() as Promise<T>;
  let body: { detail?: string; traceId?: string } = {};
  try {
    body = (await response.json()) as typeof body;
  } catch {
    // Keep the response generic; never render an unknown payload.
  }
  const error: RequestError = {
    message: body.detail ?? `La consulta no pudo completarse (${response.status}).`,
    traceId: body.traceId,
  };
  throw error;
}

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
  const [requestError, setRequestError] = useState<RequestError | null>(null);
  const [medicamentoId, setMedicamentoId] = useState("");
  const [centroSaludId, setCentroSaludId] = useState("");
  const [stockActual, setStockActual] = useState("");
  const [formMessage, setFormMessage] = useState("");
  const [filterMedicineId, setFilterMedicineId] = useState("");
  const [filterCenterId, setFilterCenterId] = useState("");
  const [filterPeriod, setFilterPeriod] = useState("");
  const [filterDate, setFilterDate] = useState("");
  const [filterState, setFilterState] = useState("");
  const [filterLevel, setFilterLevel] = useState("");
  const [filterAlertState, setFilterAlertState] = useState("");
  const [selectedInventoryId, setSelectedInventoryId] = useState<number | null>(null);
  const [selectedAlertId, setSelectedAlertId] = useState<number | null>(null);
  const [selectedAlertSnapshot, setSelectedAlertSnapshot] = useState<AlertItem | null>(null);
  const [history, setHistory] = useState<InventoryHistoryItem[]>([]);
  const [alertHistory, setAlertHistory] = useState<Revision[]>([]);
  const [historyState, setHistoryState] = useState<"idle" | "loading" | "ready" | "error">("idle");
  const [alertHistoryState, setAlertHistoryState] = useState<"idle" | "loading" | "ready" | "error">("idle");
  const [reviewState, setReviewState] = useState<AlertState>("RECONOCIDA");
  const [reviewNote, setReviewNote] = useState("");
  const [reviewMessage, setReviewMessage] = useState("");
  const [reviewConfirmation, setReviewConfirmation] = useState<Revision | null>(null);
  const [exportMessage, setExportMessage] = useState("");

  const headers = useMemo(() => ({ Authorization: `Bearer ${token}` }), [token]);
  const visibleInventoryIds = useMemo(
    () => new Set(items.map((item) => item.id)),
    [items],
  );
  const inventoryById = useMemo(
    () => new Map(items.map((item) => [item.id, item])),
    [items],
  );
  const predictionById = useMemo(
    () => new Map(predictions.map((prediction) => [prediction.id, prediction])),
    [predictions],
  );
  const visiblePredictions = useMemo(
    () =>
      predictions.filter(
        (prediction) =>
          visibleInventoryIds.has(prediction.inventario_id) &&
          (!filterLevel || prediction.nivel === filterLevel),
      ),
    [filterLevel, predictions, visibleInventoryIds],
  );
  const visibleAlerts = useMemo(() => {
    const priority = { CRITICA: 0, MEDIA: 1, BAJA: 2, INDETERMINADO: 3 };
    return alerts
      .filter(
        (alert) =>
          visibleInventoryIds.has(alert.inventario_id) &&
          (!filterLevel || alert.nivel === filterLevel) &&
          (!filterAlertState || alert.estado === filterAlertState),
      )
      .sort(
        (left, right) =>
          (priority[left.nivel as keyof typeof priority] ?? 4) -
          (priority[right.nivel as keyof typeof priority] ?? 4),
      );
  }, [alerts, filterAlertState, filterLevel, visibleInventoryIds]);
  const hasMediumAlerts = alerts.some(
    (alert) =>
      visibleInventoryIds.has(alert.inventario_id) &&
      alert.nivel === "MEDIA" &&
      (!filterAlertState || alert.estado === filterAlertState),
  );
  const selectedAlert =
    visibleAlerts.find((alert) => alert.id === selectedAlertId) ??
    selectedAlertSnapshot;
  const selectedPrediction = selectedAlert
    ? predictionById.get(selectedAlert.prediccion_id)
    : undefined;
  const selectedInventory = selectedAlert
    ? inventoryById.get(selectedAlert.inventario_id)
    : undefined;

  const loadDashboard = useCallback(async () => {
    if (!token) return;
    setState("loading");
    setRequestError(null);
    try {
      const [inventory, medicine, center, alert, prediction] = await Promise.all([
        fetch(`${apiUrl}/api/v1/inventory${new URLSearchParams({
          ...(filterMedicineId ? { medicamento_id: filterMedicineId } : {}),
          ...(filterCenterId ? { centro_salud_id: filterCenterId } : {}),
          ...(filterPeriod ? { periodo: filterPeriod } : {}),
          ...(filterDate ? { fecha: filterDate } : {}),
          ...(filterState ? { estado: filterState } : {}),
        })}`, { headers }).then(readResponse<InventoryItem[]>),
        fetch(`${apiUrl}/api/v1/catalog/medicamentos`, { headers }).then(
          readResponse<CatalogItem[]>,
        ),
        fetch(`${apiUrl}/api/v1/catalog/centros-salud`, { headers }).then(
          readResponse<CatalogItem[]>,
        ),
        fetch(`${apiUrl}/api/v1/alerts`, { headers }).then(readResponse<AlertItem[]>),
        fetch(`${apiUrl}/api/v1/predictions`, { headers }).then(readResponse<PredictionItem[]>),
      ]);
      setItems(inventory);
      setMedicamentos(medicine);
      setCentros(center);
      setAlerts(alert);
      setPredictions(prediction);
      setMedicamentoId((current) => current || String(medicine[0]?.id ?? ""));
      setCentroSaludId((current) => current || String(center[0]?.id ?? ""));
      setState("ready");
    } catch (error) {
      setRequestError(error as RequestError);
      setState("error");
    }
  }, [filterCenterId, filterDate, filterMedicineId, filterPeriod, filterState, headers, token]);

  useEffect(() => {
    // The effect synchronizes the client view with the API after auth/filter changes.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void loadDashboard();
  }, [loadDashboard]);

  useEffect(() => {
    // A changed filter must not leave a detail from the previous result set visible.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setSelectedAlertId(null);
    setSelectedAlertSnapshot(null);
    setReviewConfirmation(null);
    setSelectedInventoryId(null);
    setHistory([]);
    setHistoryState("idle");
  }, [
    filterAlertState,
    filterCenterId,
    filterDate,
    filterLevel,
    filterMedicineId,
    filterPeriod,
    filterState,
  ]);

  async function login(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setAuthMessage("");
    try {
      const response = await fetch(`${apiUrl}/token`, {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: new URLSearchParams({ username, password }),
      });
      const data = await readResponse<{ access_token: string }>(response);
      setToken(data.access_token);
    } catch {
      setAuthMessage("Credenciales inválidas o servicio no disponible.");
    }
  }

  async function submitUpdate(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormMessage("");
    try {
      await readResponse(await fetch(`${apiUrl}/api/v1/inventory`, {
        method: "POST",
        headers: { ...headers, "Content-Type": "application/json" },
        body: JSON.stringify({
          medicamento_id: Number(medicamentoId),
          centro_salud_id: Number(centroSaludId),
          stock_actual: Number(stockActual),
        }),
      }));
      setStockActual("");
      setFormMessage("Actualización registrada; se conserva su procedencia.");
      await readResponse(await fetch(`${apiUrl}/api/v1/risk/evaluate`, { method: "POST", headers }));
      await loadDashboard();
    } catch (error) {
      setFormMessage(`No se pudo completar la actualización: ${(error as RequestError).message}`);
    }
  }

  async function loadHistory(inventoryId: number) {
    setSelectedInventoryId(inventoryId);
    setHistoryState("loading");
    try {
      setHistory(await readResponse(await fetch(`${apiUrl}/api/v1/inventory/${inventoryId}/history`, { headers })));
      setHistoryState("ready");
    } catch {
      setHistoryState("error");
    }
  }

  async function loadAlertHistory(
    alertId: number,
    snapshot?: AlertItem,
  ) {
    setSelectedAlertId(alertId);
    setSelectedAlertSnapshot(
      snapshot ?? alerts.find((alert) => alert.id === alertId) ?? null,
    );
    setAlertHistoryState("loading");
    setReviewMessage("");
    setReviewConfirmation(null);
    try {
      setAlertHistory(await readResponse(await fetch(`${apiUrl}/api/v1/alerts/${alertId}/history`, { headers })));
      setAlertHistoryState("ready");
    } catch {
      setAlertHistoryState("error");
    }
  }

  async function submitReview(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (selectedAlertId === null) return;
    setReviewMessage("");
    const previousRevisionMaxId = Math.max(
      0,
      ...alertHistory.map((revision) => revision.id),
    );
    const correlationId = crypto.randomUUID();
    try {
      const updatedAlert = await readResponse<AlertItem>(await fetch(`${apiUrl}/api/v1/alerts/${selectedAlertId}`, {
        method: "PATCH",
        headers: { ...headers, "Content-Type": "application/json" },
        body: JSON.stringify({
          estado: reviewState,
          observacion: reviewNote,
          correlation_id: correlationId,
        }),
      }));
      setSelectedAlertSnapshot((current) =>
        current ? { ...current, estado: updatedAlert.estado } : updatedAlert,
      );
      setReviewNote("");
      await loadDashboard();
      await loadAlertHistory(selectedAlertId, updatedAlert);
      const historyResponse = await fetch(
        `${apiUrl}/api/v1/alerts/${selectedAlertId}/history`,
        { headers },
      );
      const persistedHistory = await readResponse<Revision[]>(historyResponse);
      const persistedRevision =
        persistedHistory.find(
          (revision) =>
            revision.id > previousRevisionMaxId &&
            revision.estado_nuevo === reviewState &&
            revision.correlationId === correlationId,
        ) ?? null;
      setReviewConfirmation(persistedRevision);
      setReviewMessage(
        persistedRevision
          ? "Transición persistida y confirmada por una nueva revisión coincidente. No se creó un estado REVISADA."
          : "La API aceptó la transición, pero no se pudo verificar una nueva revisión coincidente.",
      );
    } catch (error) {
      setReviewMessage(`La transición no se registró: ${(error as RequestError).message}`);
    }
  }

  function exportAlerts() {
    setExportMessage(
      "La exportación auditada no está disponible: requiere un endpoint que revalide el ámbito y registre actor, filtros y resultado. No se generó ningún archivo.",
    );
  }

  if (!token) {
    return (
      <form className="login-form" onSubmit={login}>
        <label htmlFor="username">Usuario</label>
        <input id="username" required value={username} onChange={(event) => setUsername(event.target.value)} />
        <label htmlFor="password">Contraseña</label>
        <input id="password" required type="password" value={password} onChange={(event) => setPassword(event.target.value)} />
        <button type="submit">Iniciar sesión</button>
        {authMessage && <p role="alert">{authMessage}</p>}
      </form>
    );
  }
  if (state === "loading") return <p role="status" aria-live="polite">Consultando inventario, riesgo y alertas…</p>;
  if (state === "error") {
    return (
      <section className="state-panel error-state" role="alert" aria-labelledby="load-error-title">
        <h3 id="load-error-title">No se pudo consultar el estado actual</h3>
        <p>{requestError?.message ?? "El servicio no respondió."}</p>
        {requestError?.traceId && <small>Traza: {requestError.traceId}</small>}
        <button type="button" onClick={() => void loadDashboard()}>Reintentar</button>
      </section>
    );
  }

  return (
    <>
      <section className="state-legend" aria-labelledby="state-title">
        <h3 id="state-title">Lectura transparente</h3>
        <p>Los datos provienen de la API autorizada. La prioridad es un criterio de revisión, no una orden de compra ni una decisión clínica.</p>
        <ul>
          <li><strong>Origen:</strong> Modelo ML y baseline determinista se muestran por separado.</li>
          <li><strong>Vigencia:</strong> Desactualizado no se presenta como actual.</li>
          <li><strong>Indeterminado:</strong> no se convierte en OK por falta de datos.</li>
        </ul>
      </section>
      <form className="inventory-filters" onSubmit={(event) => event.preventDefault()}>
        <fieldset>
          <legend>Filtros de inventario</legend>
          <label>Medicamento<select value={filterMedicineId} onChange={(event) => setFilterMedicineId(event.target.value)}><option value="">Todos</option>{medicamentos.map((item) => <option key={item.id} value={item.id}>{item.nombre}</option>)}</select></label>
          <label>Centro de salud<select value={filterCenterId} onChange={(event) => setFilterCenterId(event.target.value)}><option value="">Todos</option>{centros.map((item) => <option key={item.id} value={item.id}>{item.nombre}</option>)}</select></label>
          <label>Periodo<input value={filterPeriod} onChange={(event) => setFilterPeriod(event.target.value)} /></label>
          <label>Fecha de actualización<input type="date" value={filterDate} onChange={(event) => setFilterDate(event.target.value)} /></label>
          <label>Vigencia<select value={filterState} onChange={(event) => setFilterState(event.target.value)}><option value="">Todos</option><option value="ACTUAL">Vigente</option><option value="DESACTUALIZADO">Desactualizado</option></select></label>
          <label>Nivel de riesgo<select value={filterLevel} onChange={(event) => setFilterLevel(event.target.value)}><option value="">Todos</option><option value="CRITICA">Crítica</option><option value="MEDIA">Media</option><option value="BAJA">Baja</option><option value="INDETERMINADO">Indeterminado</option></select></label>
          <label>Estado de alerta<select value={filterAlertState} onChange={(event) => setFilterAlertState(event.target.value)}><option value="">Todos</option><option value="NUEVA">Nueva</option><option value="RECONOCIDA">Reconocida</option><option value="EN_REVISION">En revisión</option><option value="DESCARTADA">Descartada</option></select></label>
        </fieldset>
      </form>
      <form className="inventory-form" onSubmit={submitUpdate}>
        <label>Medicamento<select required value={medicamentoId} onChange={(event) => setMedicamentoId(event.target.value)}><option value="">Seleccionar medicamento</option>{medicamentos.map((item) => <option key={item.id} value={item.id}>{item.nombre}</option>)}</select></label>
        <label>Centro de salud<select required value={centroSaludId} onChange={(event) => setCentroSaludId(event.target.value)}><option value="">Seleccionar centro</option>{centros.map((item) => <option key={item.id} value={item.id}>{item.nombre}</option>)}</select></label>
        <label>Stock actual<input min="0" required type="number" value={stockActual} onChange={(event) => setStockActual(event.target.value)} /></label>
        <button type="submit">Registrar actualización</button>
      </form>
      {formMessage && <p role="status" aria-live="polite">{formMessage}</p>}
      <div className="export-row">
        <button type="button" onClick={exportAlerts}>Consultar disponibilidad de exportación</button>
        {exportMessage && <p role="status" aria-live="polite">{exportMessage}</p>}
      </div>
      {visibleAlerts.length === 0 ? <div className="state-panel empty-state"><p>{filterLevel === "CRITICA" ? "No hay alertas críticas para los filtros seleccionados." : "No hay alertas dentro del ámbito y filtros seleccionados."} Esto es un estado vacío, no un error.</p>{filterLevel === "CRITICA" && hasMediumAlerts && <button type="button" onClick={() => setFilterLevel("MEDIA")}>Ver alertas MEDIA</button>}</div> : (
        <section className="alert-panel" aria-labelledby="alerts-title">
          <h3 id="alerts-title">Alertas priorizadas para revisión</h3>
          <p>Orden visible: Crítica → Media → Baja → Indeterminado. Es un criterio candidato bajo validación, no una regla clínica.</p>
          <ul className="inventory-list">{visibleAlerts.map((alert) => {
            const prediction = predictionById.get(alert.prediccion_id);
            const inventory = inventoryById.get(alert.inventario_id);
            return <li key={alert.id}><strong>{label(alert.nivel)}</strong> · Estado: {label(alert.estado)} · {inventory?.estado === "DESACTUALIZADO" && <span className="badge warning">DESACTUALIZADO</span>}<br /><small>Origen: {label(prediction?.origen)} · Cobertura: {prediction?.dias_cobertura == null ? "Indeterminada" : `${prediction.dias_cobertura.toFixed(1)} días`} · Creada: {alert.creada_en}</small><br /><button type="button" onClick={() => void loadAlertHistory(alert.id)}>Abrir detalle y registrar revisión</button></li>;
          })}</ul>
        </section>
      )}
      <section className="risk-panel" aria-labelledby="risk-title">
        <h3 id="risk-title">Riesgo operativo</h3>
        <p className="risk-disclaimer">Baseline operativa para apoyar la revisión de inventario. No es una predicción clínica ni representa una verdad institucional.</p>
        {visiblePredictions.length === 0 ? <p className="state-panel empty-state">No hay resultados de riesgo disponibles.</p> : <ul className="inventory-list">{visiblePredictions.map((prediction) => { const inventory = inventoryById.get(prediction.inventario_id); return <li key={prediction.id}><strong>{label(prediction.nivel)}</strong> · Origen: {label(prediction.origen)} · Modelo/versión: {prediction.modelo_version} · Cobertura: {prediction.dias_cobertura == null ? "Indeterminada" : `${prediction.dias_cobertura.toFixed(1)} días`} · Generado: {prediction.generado_en} · Vigencia: {inventory?.estado ? label(inventory.estado) : "No declarada"}{inventory?.estado === "DESACTUALIZADO" && <span className="badge warning"> DESACTUALIZADO</span>}{prediction.nivel === "INDETERMINADO" && <p className="state-note">Resultado indeterminado: faltan datos suficientes para calcular un nivel.</p>}{prediction.limitaciones.length > 0 && <small>Limitaciones: {prediction.limitaciones.join("; ")}</small>}</li>; })}</ul>}
      </section>
      <section aria-labelledby="inventory-list-title">
        <h3 id="inventory-list-title">Inventario dentro del ámbito</h3>
        {items.length === 0 ? <p className="state-panel empty-state">No hay inventario registrado para estos filtros.</p> : <ul className="inventory-list">{items.map((item) => <li key={item.id}><strong>{item.stock_actual} unidades</strong> · {medicamentos.find((medicine) => medicine.id === item.medicamento_id)?.nombre ?? `Medicamento ${item.medicamento_id}`} · {centros.find((center) => center.id === item.centro_salud_id)?.nombre ?? `Centro ${item.centro_salud_id}`}<br /><small><span className={item.estado === "DESACTUALIZADO" ? "badge warning" : "badge"}>{label(item.estado)}</span> · Periodo: {item.periodo ?? "No disponible"} · v{item.version} · Fuente: {item.provenance?.fuente ?? "No disponible"} · Actor: {item.provenance?.actor ?? "No disponible"} · Actualizado: {item.actualizado_en}</small> <button type="button" onClick={() => void loadHistory(item.id)}>Ver historial</button></li>)}</ul>}
      </section>
      {selectedInventoryId !== null && <section aria-labelledby="history-title"><h3 id="history-title">Historial del inventario {selectedInventoryId}</h3>{historyState === "loading" && <p role="status">Cargando historial…</p>}{historyState === "error" && <p role="alert">No se pudo cargar el historial.</p>}{historyState === "ready" && (history.length === 0 ? <p className="state-panel empty-state">No hay transiciones registradas.</p> : <ul>{history.map((entry) => <li key={entry.id}>{entry.registrado_en}: {entry.stock_anterior} → {entry.stock_nuevo} · {entry.fuente} · {label(entry.estado)} · Actor: {entry.actor}</li>)}</ul>)}</section>}
      {selectedAlertId !== null && (
        <section className="review-panel" aria-labelledby="review-title">
          <h3 id="review-title">Detalle y revisión de alerta {selectedAlertId}</h3>
          {alertHistoryState === "loading" && <p role="status">Cargando detalle…</p>}
          {alertHistoryState === "error" && <p role="alert">No se pudo cargar el detalle.</p>}
          {selectedAlert && selectedInventory && (
            <dl className="detail-grid">
              <dt>Medicamento</dt>
              <dd>{medicamentos.find((item) => item.id === selectedInventory.medicamento_id)?.nombre ?? selectedInventory.medicamento_id}</dd>
              <dt>Centro</dt>
              <dd>{centros.find((item) => item.id === selectedInventory.centro_salud_id)?.nombre ?? selectedInventory.centro_salud_id}</dd>
              <dt>Nivel / estado</dt>
              <dd>{label(selectedAlert.nivel)} / {label(selectedAlert.estado)}</dd>
              <dt>Origen y modelo</dt>
              <dd>{selectedPrediction ? `${label(selectedPrediction.origen)} / ${selectedPrediction.modelo_version}` : "No disponible en la API"}</dd>
              <dt>Resultado</dt>
              <dd>{selectedPrediction?.nivel ? label(selectedPrediction.nivel) : "Estado de resultado no disponible en la API"}</dd>
              <dt>Cobertura</dt>
              <dd>{selectedPrediction?.dias_cobertura == null ? "Indeterminada" : `${selectedPrediction.dias_cobertura.toFixed(1)} días`}</dd>
              <dt>Fecha de corte</dt>
              <dd>No disponible en el contrato API</dd>
              <dt>Vigencia y edad</dt>
              <dd><span className={selectedInventory.estado === "DESACTUALIZADO" ? "badge warning" : "badge"}>{label(selectedInventory.estado)}</span> · {ageLabel(selectedInventory.actualizado_en)}</dd>
              <dt>Explicación</dt>
              <dd>No disponible en el contrato API; no se inventa una explicación.</dd>
              <dt>Limitaciones</dt>
              <dd>{selectedPrediction?.limitaciones.length ? selectedPrediction.limitaciones.join("; ") : "No declaradas por la API"}</dd>
              <dt>Acción sugerida</dt>
              <dd>Revisar inventario y registrar una transición autorizada; no es una orden de compra.</dd>
            </dl>
          )}
          <p>El detalle conserva el estado canónico y no usa REVISADA. La acción sugerida es informativa.</p>
          {alertHistoryState === "ready" && (
            <>
              {alertHistory.length === 0 ? <p>No hay revisiones anteriores.</p> : <ul>{alertHistory.map((revision) => <li key={revision.id}>{revision.fecha}: {label(revision.estado_anterior)} → {label(revision.estado_nuevo)} · {revision.actor} · {revision.observacion ?? "Sin observación"}</li>)}</ul>}
              <form onSubmit={submitReview}>
                <label>Estado objetivo<select value={reviewState} onChange={(event) => setReviewState(event.target.value as AlertState)}><option value="RECONOCIDA">Reconocida</option><option value="EN_REVISION">En revisión</option><option value="RESUELTA">Resuelta</option><option value="DESCARTADA">Descartada</option></select></label>
                <label>Observación<textarea required value={reviewNote} onChange={(event) => setReviewNote(event.target.value)} /></label>
                <button type="submit">Confirmar transición</button>
              </form>
            </>
          )}
          {reviewMessage && <p role="status" aria-live="polite">{reviewMessage}</p>}
          {reviewConfirmation && (
            <dl className="confirmation-grid" aria-label="Confirmación persistida">
              <dt>Actor</dt><dd>{reviewConfirmation.actor}</dd>
              <dt>Fecha</dt><dd>{reviewConfirmation.fecha}</dd>
              <dt>Estado anterior</dt><dd>{label(reviewConfirmation.estado_anterior)}</dd>
              <dt>Estado nuevo</dt><dd>{label(reviewConfirmation.estado_nuevo)}</dd>
              <dt>Observación</dt><dd>{reviewConfirmation.observacion ?? "Sin observación"}</dd>
              <dt>Persistencia</dt><dd>Confirmada por la respuesta de historial</dd>
            </dl>
          )}
        </section>
      )}
    </>
  );
}
