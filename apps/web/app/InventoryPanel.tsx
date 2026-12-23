"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Badge, Card } from "./PresentationPrimitives";
import RiskSummaryChart from "./RiskSummaryChart";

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
type RequestError = { message: string; traceId?: string; status?: number };
type DashboardFilters = {
  medicineId: string;
  centerId: string;
  period: string;
  date: string;
  inventoryState: string;
  level: string;
  alertState: string;
};

const initialFilters: DashboardFilters = {
  medicineId: "",
  centerId: "",
  period: "",
  date: "",
  inventoryState: "",
  level: "",
  alertState: "",
};

const validTransitions: Record<AlertState, AlertState[]> = {
  NUEVA: ["RECONOCIDA", "EN_REVISION", "DESCARTADA"],
  RECONOCIDA: ["EN_REVISION", "DESCARTADA"],
  EN_REVISION: ["RESUELTA", "DESCARTADA"],
  RESUELTA: [],
  DESCARTADA: [],
};

const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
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
  let body: { detail?: string; message?: string; traceId?: string } = {};
  try {
    body = (await response.json()) as typeof body;
  } catch {
    // Keep the response generic; never render an unknown payload.
  }
  const error: RequestError = {
    message:
      body.detail ??
      body.message ??
      `La consulta no pudo completarse (${response.status}).`,
    traceId: body.traceId,
    status: response.status,
  };
  throw error;
}

function isIntentionalAbort(error: unknown): boolean {
  return (
    (typeof error === "object" &&
      error !== null &&
      "name" in error &&
      error.name === "AbortError")
  );
}

type FilterBarProps = {
  filters: DashboardFilters;
  medicines: CatalogItem[];
  centers: CatalogItem[];
  onChange: (field: keyof DashboardFilters, value: string) => void;
  onSubmit: (event: React.FormEvent<HTMLFormElement>) => void;
  onClear: () => void;
};

function FilterBar({
  filters,
  medicines,
  centers,
  onChange,
  onSubmit,
  onClear,
}: FilterBarProps) {
  return (
    <form className="inventory-filters" onSubmit={onSubmit}>
      <fieldset>
        <legend>Filtros de consulta</legend>
        <label>Medicamento<select value={filters.medicineId} onChange={(event) => onChange("medicineId", event.target.value)}><option value="">Todos</option>{medicines.map((item) => <option key={item.id} value={item.id}>{item.nombre}</option>)}</select></label>
        <label>Centro de salud<select value={filters.centerId} onChange={(event) => onChange("centerId", event.target.value)}><option value="">Todos</option>{centers.map((item) => <option key={item.id} value={item.id}>{item.nombre}</option>)}</select></label>
        <label>Periodo<input value={filters.period} onChange={(event) => onChange("period", event.target.value)} /></label>
        <label>Fecha de actualización<input type="date" value={filters.date} onChange={(event) => onChange("date", event.target.value)} /></label>
        <label>Vigencia<select value={filters.inventoryState} onChange={(event) => onChange("inventoryState", event.target.value)}><option value="">Todos</option><option value="ACTUAL">Vigente</option><option value="DESACTUALIZADO">Desactualizado</option></select></label>
        <label>Nivel de riesgo<select value={filters.level} onChange={(event) => onChange("level", event.target.value)}><option value="">Todos</option><option value="CRITICA">Crítica</option><option value="MEDIA">Media</option><option value="BAJA">Baja</option><option value="INDETERMINADO">Indeterminado</option></select></label>
        <label>Estado de alerta<select value={filters.alertState} onChange={(event) => onChange("alertState", event.target.value)}><option value="">Todos</option><option value="NUEVA">Nueva</option><option value="RECONOCIDA">Reconocida</option><option value="EN_REVISION">En revisión</option><option value="RESUELTA">Resuelta</option><option value="DESCARTADA">Descartada</option></select></label>
      </fieldset>
      <div className="filter-actions">
        <button type="submit">Consultar</button>
        <button className="button-secondary" type="button" onClick={onClear}>Limpiar filtros</button>
      </div>
    </form>
  );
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
  const [appliedFilters, setAppliedFilters] =
    useState<DashboardFilters>(initialFilters);
  const draftFilters: DashboardFilters = {
    medicineId: filterMedicineId,
    centerId: filterCenterId,
    period: filterPeriod,
    date: filterDate,
    inventoryState: filterState,
    level: filterLevel,
    alertState: filterAlertState,
  };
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
  const dashboardAbortController = useRef<AbortController | null>(null);
  const historyAbortController = useRef<AbortController | null>(null);
  const alertHistoryAbortController = useRef<AbortController | null>(null);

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
          (!appliedFilters.level || prediction.nivel === appliedFilters.level),
      ),
    [appliedFilters.level, predictions, visibleInventoryIds],
  );
  const visibleAlerts = useMemo(() => {
    const priority = { CRITICA: 0, MEDIA: 1, BAJA: 2, INDETERMINADO: 3 };
    return alerts
      .filter(
        (alert) =>
          visibleInventoryIds.has(alert.inventario_id) &&
          (!appliedFilters.level || alert.nivel === appliedFilters.level) &&
          (!appliedFilters.alertState ||
            alert.estado === appliedFilters.alertState),
      )
      .sort(
        (left, right) =>
          (priority[left.nivel as keyof typeof priority] ?? 4) -
          (priority[right.nivel as keyof typeof priority] ?? 4),
      );
  }, [
    alerts,
    appliedFilters.alertState,
    appliedFilters.level,
    visibleInventoryIds,
  ]);
  const hasMediumAlerts = alerts.some(
    (alert) =>
      visibleInventoryIds.has(alert.inventario_id) &&
      alert.nivel === "MEDIA" &&
      (!appliedFilters.alertState ||
        alert.estado === appliedFilters.alertState),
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
  const availableTransitions = selectedAlert
    ? validTransitions[selectedAlert.estado] ?? []
    : [];
  const riskCounts = useMemo(() => {
    const categories = {
      CRITICA: 0,
      MEDIA: 0,
      BAJA: 0,
      INDETERMINADO: 0,
    };
    for (const alert of alerts) {
      if (
        visibleInventoryIds.has(alert.inventario_id) &&
        (!appliedFilters.alertState ||
          alert.estado === appliedFilters.alertState) &&
        alert.nivel in categories
      ) {
        categories[alert.nivel as keyof typeof categories] += 1;
      }
    }
    return categories;
  }, [alerts, appliedFilters.alertState, visibleInventoryIds]);

  const loadDashboard = useCallback(async () => {
    if (!token) return;
    dashboardAbortController.current?.abort();
    const controller = new AbortController();
    dashboardAbortController.current = controller;
    setState("loading");
    setRequestError(null);
    try {
      const [inventory, medicine, center, alert, prediction] = await Promise.all([
        fetch(`${apiUrl}/api/v1/inventory${new URLSearchParams({
          ...(appliedFilters.medicineId
            ? { medicamento_id: appliedFilters.medicineId }
            : {}),
          ...(appliedFilters.centerId
            ? { centro_salud_id: appliedFilters.centerId }
            : {}),
          ...(appliedFilters.period ? { periodo: appliedFilters.period } : {}),
          ...(appliedFilters.date ? { fecha: appliedFilters.date } : {}),
          ...(appliedFilters.inventoryState
            ? { estado: appliedFilters.inventoryState }
            : {}),
        })}`, { headers, signal: controller.signal }).then(readResponse<InventoryItem[]>),
        fetch(`${apiUrl}/api/v1/catalog/medicamentos`, { headers, signal: controller.signal }).then(
          readResponse<CatalogItem[]>,
        ),
        fetch(`${apiUrl}/api/v1/catalog/centros-salud`, { headers, signal: controller.signal }).then(
          readResponse<CatalogItem[]>,
        ),
        fetch(`${apiUrl}/api/v1/alerts`, { headers, signal: controller.signal }).then(readResponse<AlertItem[]>),
        fetch(`${apiUrl}/api/v1/predictions`, { headers, signal: controller.signal }).then(readResponse<PredictionItem[]>),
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
      if (isIntentionalAbort(error)) return;
      setRequestError(error as RequestError);
      setState("error");
    } finally {
      if (dashboardAbortController.current === controller) {
        dashboardAbortController.current = null;
      }
    }
  }, [appliedFilters, headers, token]);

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
    appliedFilters,
  ]);

  useEffect(() => () => {
    dashboardAbortController.current?.abort();
    historyAbortController.current?.abort();
    alertHistoryAbortController.current?.abort();
  }, []);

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

  function submitFilters(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setAppliedFilters(draftFilters);
  }

  function updateFilter(field: keyof DashboardFilters, value: string) {
    const setters: Record<keyof DashboardFilters, (value: string) => void> = {
      medicineId: setFilterMedicineId,
      centerId: setFilterCenterId,
      period: setFilterPeriod,
      date: setFilterDate,
      inventoryState: setFilterState,
      level: setFilterLevel,
      alertState: setFilterAlertState,
    };
    setters[field](value);
  }

  function clearFilters() {
    setFilterMedicineId("");
    setFilterCenterId("");
    setFilterPeriod("");
    setFilterDate("");
    setFilterState("");
    setFilterLevel("");
    setFilterAlertState("");
    setAppliedFilters(initialFilters);
  }

  function queryMediumAlerts() {
    setFilterLevel("MEDIA");
    setAppliedFilters((current) => ({ ...current, level: "MEDIA" }));
  }

  async function submitUpdate(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormMessage("");
    try {
      const currentInventory = await readResponse<InventoryItem[]>(
        await fetch(`${apiUrl}/api/v1/inventory?${new URLSearchParams({
          medicamento_id: medicamentoId,
          centro_salud_id: centroSaludId,
        })}`, { headers }),
      );
      const selectedInventory = currentInventory[0];
      await readResponse(await fetch(`${apiUrl}/api/v1/inventory`, {
        method: "POST",
        headers: { ...headers, "Content-Type": "application/json" },
        body: JSON.stringify({
          medicamento_id: Number(medicamentoId),
          centro_salud_id: Number(centroSaludId),
          stock_actual: Number(stockActual),
          ...(selectedInventory?.version !== undefined
            ? { expected_version: selectedInventory.version }
            : {}),
        }),
      }));
      setStockActual("");
      setFormMessage("Actualización registrada; se conserva su procedencia.");
      await readResponse(await fetch(`${apiUrl}/api/v1/risk/evaluate`, { method: "POST", headers }));
      await loadDashboard();
    } catch (error) {
      const requestError = error as RequestError;
      if (requestError.status === 409) {
        await loadDashboard();
        setFormMessage(
          "El inventario cambió antes de guardar. Se recargó la versión actual; revise el stock e inténtelo de nuevo.",
        );
      } else {
        setFormMessage(`No se pudo completar la actualización: ${requestError.message}`);
      }
    }
  }

  async function loadHistory(inventoryId: number) {
    historyAbortController.current?.abort();
    const controller = new AbortController();
    historyAbortController.current = controller;
    setSelectedInventoryId(inventoryId);
    setHistoryState("loading");
    try {
      setHistory(await readResponse(await fetch(`${apiUrl}/api/v1/inventory/${inventoryId}/history`, {
        headers,
        signal: controller.signal,
      })));
      setHistoryState("ready");
    } catch (error) {
      if (isIntentionalAbort(error)) return;
      setHistoryState("error");
    } finally {
      if (historyAbortController.current === controller) {
        historyAbortController.current = null;
      }
    }
  }

  async function loadAlertHistory(
    alertId: number,
    snapshot?: AlertItem,
  ) {
    const alert =
      snapshot ?? alerts.find((item) => item.id === alertId) ?? null;
    setSelectedAlertId(alertId);
    setSelectedAlertSnapshot(alert);
    if (alert) {
      setReviewState(validTransitions[alert.estado]?.[0] ?? "RECONOCIDA");
    }
    alertHistoryAbortController.current?.abort();
    const controller = new AbortController();
    alertHistoryAbortController.current = controller;
    setAlertHistoryState("loading");
    setReviewMessage("");
    setReviewConfirmation(null);
    try {
      setAlertHistory(await readResponse(await fetch(`${apiUrl}/api/v1/alerts/${alertId}/history`, {
        headers,
        signal: controller.signal,
      })));
      setAlertHistoryState("ready");
    } catch (error) {
      if (isIntentionalAbort(error)) return;
      setAlertHistoryState("error");
    } finally {
      if (alertHistoryAbortController.current === controller) {
        alertHistoryAbortController.current = null;
      }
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
    let verificationController: AbortController | null = null;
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
      verificationController = new AbortController();
      alertHistoryAbortController.current?.abort();
      alertHistoryAbortController.current = verificationController;
      const historyResponse = await fetch(
        `${apiUrl}/api/v1/alerts/${selectedAlertId}/history`,
        { headers, signal: verificationController.signal },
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
      if (isIntentionalAbort(error)) return;
      setReviewMessage(`La transición no se registró: ${(error as RequestError).message}`);
    } finally {
      if (alertHistoryAbortController.current === verificationController) {
        alertHistoryAbortController.current = null;
      }
    }
  }

  function exportAlerts() {
    setExportMessage(
      "La exportación auditada no está disponible: requiere un endpoint que revalide el ámbito y registre actor, filtros y resultado. No se generó ningún archivo.",
    );
  }

  if (!token) {
    return (
      <Card className="login-card">
        <form className="login-form" onSubmit={login}>
          <label htmlFor="username">Usuario</label>
          <input id="username" required value={username} onChange={(event) => setUsername(event.target.value)} />
          <label htmlFor="password">Contraseña</label>
          <input id="password" required type="password" value={password} onChange={(event) => setPassword(event.target.value)} />
          <button type="submit">Iniciar sesión</button>
          {authMessage && <p role="alert">{authMessage}</p>}
        </form>
      </Card>
    );
  }
  if (state === "loading") {
    return (
      <>
        <FilterBar filters={draftFilters} medicines={medicamentos} centers={centros} onChange={updateFilter} onSubmit={submitFilters} onClear={clearFilters} />
        <p className="state-panel" role="status" aria-live="polite">Consultando inventario, riesgo y alertas…</p>
      </>
    );
  }
  if (state === "error") {
    return (
      <>
        <FilterBar filters={draftFilters} medicines={medicamentos} centers={centros} onChange={updateFilter} onSubmit={submitFilters} onClear={clearFilters} />
        <section className="state-panel error-state" role="alert" aria-labelledby="load-error-title">
          <h3 id="load-error-title">No se pudo consultar la información</h3>
          <p>{requestError?.message ?? "El servicio no respondió."} La lista no se presenta como válida; los filtros se conservan.</p>
          {requestError?.traceId && <small>Traza: {requestError.traceId}</small>}
          <button type="button" onClick={() => void loadDashboard()}>Reintentar consulta</button>
        </section>
      </>
    );
  }

  return (
    <>
      <section className="summary-grid" aria-label="Resumen del ámbito autorizado">
        <article className="summary-card">
          <span className="summary-card__label">Alertas visibles</span>
          <strong>{visibleAlerts.length}</strong>
          <span>Según los filtros aplicados</span>
        </article>
        <article className="summary-card summary-card--critical">
          <span className="summary-card__label">Alertas críticas</span>
          <strong>{riskCounts.CRITICA}</strong>
          <span>En el conjunto autorizado</span>
        </article>
        <article className="summary-card summary-card--stale">
          <span className="summary-card__label">Inventario desactualizado</span>
          <strong>{items.filter((item) => item.estado === "DESACTUALIZADO").length}</strong>
          <span>No se presenta como vigente</span>
        </article>
      </section>
      <section className="state-legend" aria-labelledby="state-title">
        <div>
          <h3 id="state-title">Lectura transparente</h3>
          <p>La prioridad ayuda a revisar; no es una regla institucional aprobada, una orden de compra ni una decisión clínica.</p>
        </div>
        <ul>
          <li><strong>Origen:</strong> Modelo ML y baseline determinista se muestran por separado.</li>
          <li><strong>Vigencia:</strong> Desactualizado no se presenta como actual.</li>
          <li><strong>Datos:</strong> Indeterminado no se convierte en OK.</li>
        </ul>
      </section>
      <FilterBar filters={draftFilters} medicines={medicamentos} centers={centros} onChange={updateFilter} onSubmit={submitFilters} onClear={clearFilters} />
      <p className="applied-filter-summary">
        Consulta aplicada: {appliedFilters.centerId ? centros.find((center) => String(center.id) === appliedFilters.centerId)?.nombre : "Todos los centros"}
        {" · "}{appliedFilters.level ? label(appliedFilters.level) : "Todos los niveles"}
      </p>
      <RiskSummaryChart
        counts={riskCounts}
        status={items.some((item) => item.estado === "DESACTUALIZADO") ? "stale" : "ready"}
      />
      {visibleAlerts.length === 0 ? <div className="state-panel empty-state"><p>{appliedFilters.level === "CRITICA" ? "No hay alertas críticas para los filtros seleccionados." : "No hay alertas dentro del ámbito y filtros seleccionados."} Esto es un estado vacío, no un error.</p>{appliedFilters.level === "CRITICA" && hasMediumAlerts && <button type="button" onClick={queryMediumAlerts}>Consultar alertas MEDIA</button>}</div> : (
        <section className="alert-panel" aria-labelledby="alerts-title">
          <div className="section-heading">
            <div>
              <p className="eyebrow">CU-04 · ESC-CU04-01</p>
              <h3 id="alerts-title">Alertas priorizadas para revisión</h3>
            </div>
            <span className="result-count">{visibleAlerts.length} resultados</span>
          </div>
          <p>Orden candidato: Crítica → Media → Baja → Indeterminado. Criterio bajo validación, no regla institucional.</p>
          <ul className="inventory-list">{visibleAlerts.map((alert) => {
            const prediction = predictionById.get(alert.prediccion_id);
            const inventory = inventoryById.get(alert.inventario_id);
            const medicine = medicamentos.find((item) => item.id === inventory?.medicamento_id);
            const center = centros.find((item) => item.id === inventory?.centro_salud_id);
            return <li className="alert-row" key={alert.id}>
              <span className={`risk-tag risk-tag--${alert.nivel.toLowerCase()}`}>{label(alert.nivel)}</span>
              <div className="alert-row__main">
                <strong>{medicine?.nombre ?? `Medicamento ${inventory?.medicamento_id ?? ""}`}</strong>
                <span>{center?.nombre ?? `Centro ${inventory?.centro_salud_id ?? ""}`}</span>
              </div>
              <div className="alert-row__meta">
                <span>Origen: {label(prediction?.origen)}</span>
                <span>Cobertura: {prediction?.dias_cobertura == null ? "Indeterminada" : `${prediction.dias_cobertura.toFixed(1)} días`}</span>
                <span>Estado: {label(alert.estado)}</span>
                {inventory?.estado === "DESACTUALIZADO" && <Badge tone="warning">DESACTUALIZADO</Badge>}
              </div>
              <button className="button-secondary" type="button" onClick={() => void loadAlertHistory(alert.id)}>Ver detalle</button>
            </li>;
          })}</ul>
        </section>
      )}
      <div className="export-row">
        <button className="button-secondary" type="button" onClick={exportAlerts}>Consultar disponibilidad de exportación</button>
        {exportMessage && <p role="status" aria-live="polite">{exportMessage}</p>}
      </div>
      <section className="risk-panel" aria-labelledby="risk-title">
        <h3 id="risk-title">Riesgo operativo</h3>
        <p className="risk-disclaimer">Baseline operativa para apoyar la revisión de inventario. No es una predicción clínica ni representa una verdad institucional.</p>
        {visiblePredictions.length === 0 ? <p className="state-panel empty-state">No hay resultados de riesgo disponibles.</p> : <ul className="inventory-list">{visiblePredictions.map((prediction) => { const inventory = inventoryById.get(prediction.inventario_id); return <li key={prediction.id}><strong>{label(prediction.nivel)}</strong> · Origen: {label(prediction.origen)} · Modelo/versión: {prediction.modelo_version} · Cobertura: {prediction.dias_cobertura == null ? "Indeterminada" : `${prediction.dias_cobertura.toFixed(1)} días`} · Generado: {prediction.generado_en} · Vigencia: {inventory?.estado ? label(inventory.estado) : "No declarada"}{inventory?.estado === "DESACTUALIZADO" && <Badge tone="warning"> DESACTUALIZADO</Badge>}{prediction.nivel === "INDETERMINADO" && <p className="state-note">Resultado indeterminado: faltan datos suficientes para calcular un nivel.</p>}{prediction.limitaciones.length > 0 && <small>Limitaciones: {prediction.limitaciones.join("; ")}</small>}</li>; })}</ul>}
      </section>
      <section aria-labelledby="inventory-list-title">
        <h3 id="inventory-list-title">Inventario dentro del ámbito</h3>
        {items.length === 0 ? <p className="state-panel empty-state">No hay inventario registrado para estos filtros.</p> : <ul className="inventory-list">{items.map((item) => <li key={item.id}><strong>{item.stock_actual} unidades</strong> · {medicamentos.find((medicine) => medicine.id === item.medicamento_id)?.nombre ?? `Medicamento ${item.medicamento_id}`} · {centros.find((center) => center.id === item.centro_salud_id)?.nombre ?? `Centro ${item.centro_salud_id}`}<br /><small><span className={item.estado === "DESACTUALIZADO" ? "badge warning" : "badge"}>{label(item.estado)}</span> · Periodo: {item.periodo ?? "No disponible"} · v{item.version} · Fuente: {item.provenance?.fuente ?? "No disponible"} · Actor: {item.provenance?.actor ?? "No disponible"} · Actualizado: {item.actualizado_en}</small> <button type="button" onClick={() => void loadHistory(item.id)}>Ver historial</button></li>)}</ul>}
      </section>
      <details className="secondary-workflow">
        <summary>Registrar actualización de inventario</summary>
        <p>Registra un ajuste autorizado de existencias. Cada cambio conserva su procedencia.</p>
        <form className="inventory-form" onSubmit={submitUpdate}>
          <label>Medicamento<select required value={medicamentoId} onChange={(event) => setMedicamentoId(event.target.value)}><option value="">Seleccionar medicamento</option>{medicamentos.map((item) => <option key={item.id} value={item.id}>{item.nombre}</option>)}</select></label>
          <label>Centro de salud<select required value={centroSaludId} onChange={(event) => setCentroSaludId(event.target.value)}><option value="">Seleccionar centro</option>{centros.map((item) => <option key={item.id} value={item.id}>{item.nombre}</option>)}</select></label>
          <label>Stock actual<input min="0" required type="number" value={stockActual} onChange={(event) => setStockActual(event.target.value)} /></label>
          <button type="submit">Registrar actualización</button>
        </form>
        {formMessage && <p role="status" aria-live="polite">{formMessage}</p>}
      </details>
      {selectedInventoryId !== null && <section aria-labelledby="history-title"><h3 id="history-title">Historial del inventario {selectedInventoryId}</h3>{historyState === "loading" && <p role="status">Cargando historial…</p>}{historyState === "error" && <p role="alert">No se pudo cargar el historial.</p>}{historyState === "ready" && (history.length === 0 ? <p className="state-panel empty-state">No hay transiciones registradas.</p> : <ul>{history.map((entry) => <li key={entry.id}>{entry.registrado_en}: {entry.stock_anterior} → {entry.stock_nuevo} · {entry.fuente} · {label(entry.estado)} · Actor: {entry.actor}</li>)}</ul>)}</section>}
      {selectedAlertId !== null && (
        <section className="review-panel" aria-labelledby="review-title">
          <div className="section-heading">
            <div>
              <p className="eyebrow">ESC-CU04-03 · ESC-CU04-04</p>
              <h3 id="review-title">Detalle y revisión de alerta</h3>
            </div>
            <button className="button-secondary" type="button" onClick={() => { setSelectedAlertId(null); setSelectedAlertSnapshot(null); }}>Cerrar detalle</button>
          </div>
          {alertHistoryState === "loading" && <p role="status">Cargando detalle…</p>}
          {alertHistoryState === "error" && <p role="alert">No se pudo cargar el detalle.</p>}
          {selectedAlert && selectedInventory && (
            <dl className="detail-grid">
              <dt>Medicamento</dt>
              <dd>{medicamentos.find((item) => item.id === selectedInventory.medicamento_id)?.nombre ?? selectedInventory.medicamento_id}</dd>
              <dt>Centro</dt>
              <dd>{centros.find((item) => item.id === selectedInventory.centro_salud_id)?.nombre ?? selectedInventory.centro_salud_id}</dd>
              <dt>Nivel / estado de alerta</dt>
              <dd>{label(selectedAlert.nivel)} / {label(selectedAlert.estado)}</dd>
              <dt>Origen</dt>
              <dd>{selectedPrediction ? label(selectedPrediction.origen) : "No disponible en el contrato API"}</dd>
              <dt>Modelo / versión</dt>
              <dd>{selectedPrediction?.modelo_version ?? "No disponible en el contrato API"}</dd>
              <dt>Resultado</dt>
              <dd>{selectedPrediction?.nivel ? label(selectedPrediction.nivel) : "Estado de resultado no disponible en la API"}</dd>
              <dt>Cobertura</dt>
              <dd>{selectedPrediction?.dias_cobertura == null ? "Indeterminada" : `${selectedPrediction.dias_cobertura.toFixed(1)} días`}</dd>
              <dt>Fecha de corte</dt>
              <dd>No disponible en el contrato API</dd>
              <dt>Vigencia y edad</dt>
              <dd><Badge tone={selectedInventory.estado === "DESACTUALIZADO" ? "warning" : "neutral"}>{label(selectedInventory.estado)}</Badge> · {ageLabel(selectedInventory.actualizado_en)}</dd>
              <dt>Explicación</dt>
              <dd>No disponible en el contrato API; no se inventa una explicación.</dd>
              <dt>Limitaciones</dt>
              <dd>{selectedPrediction?.limitaciones.length ? selectedPrediction.limitaciones.join("; ") : "No declaradas por la API"}</dd>
              <dt>Acción sugerida</dt>
              <dd>Revisar inventario y registrar una transición autorizada; no es una orden de compra.</dd>
            </dl>
          )}
          <p>El detalle conserva estados canónicos y no usa REVISADA. La acción sugerida es informativa.</p>
          {alertHistoryState === "ready" && (
            <>
              {alertHistory.length === 0 ? <p>No hay revisiones anteriores.</p> : <ul>{alertHistory.map((revision) => <li key={revision.id}>{revision.fecha}: {label(revision.estado_anterior)} → {label(revision.estado_nuevo)} · {revision.actor} · {revision.observacion ?? "Sin observación"}</li>)}</ul>}
              {availableTransitions.length > 0 ? <form onSubmit={submitReview}>
                <p className="transition-preview">{label(selectedAlert?.estado)} <span aria-hidden="true">→</span> <strong>{label(reviewState)}</strong></p>
                <label>Estado objetivo<select value={reviewState} onChange={(event) => setReviewState(event.target.value as AlertState)}>{availableTransitions.map((transition) => <option key={transition} value={transition}>{label(transition)}</option>)}</select></label>
                <label>Observación<textarea required value={reviewNote} onChange={(event) => setReviewNote(event.target.value)} /></label>
                <button type="submit">Confirmar transición</button>
              </form> : <p className="state-panel">Esta alerta está cerrada y no admite más transiciones.</p>}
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
