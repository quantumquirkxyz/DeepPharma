"use client";

import { useCallback, useEffect, useId, useMemo, useRef, useState } from "react";
import { OperationalCharts, SimpleOperationalChart } from "./OperationalCharts";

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
    trace_id?: string;
  } | null;
};
type InventoryHistoryItem = {
  id: number;
  inventario_id: number;
  stock_anterior: number;
  stock_nuevo: number;
  fuente: string;
  actor: string;
  registrado_en: string;
  periodo: string | null;
  version: number | null;
  estado: string | null;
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
  probabilidad: number;
  nivel: string;
  horizonte_dias: number;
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
type View =
  | "alerts"
  | "inventory"
  | "sync"
  | "predictions"
  | "history"
  | "reports"
  | "admin";
type Filters = {
  centerId: string;
  medicineId: string;
  level: string;
  dateRange: string;
  alertState: string;
};
type InventoryFilters = {
  centerId: string;
  medicineId: string;
  period: string;
  date: string;
  state: string;
};
type LoadOptions = {
  silent?: boolean;
};

const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const labels: Record<string, string> = {
  ACTUAL: "Vigente",
  DESACTUALIZADO: "Stale",
  INDETERMINADO: "Undetermined",
  CRITICA: "Crítico",
  MEDIA: "Medio",
  BAJA: "Bajo",
  NUEVA: "Pendiente",
  RECONOCIDA: "Reconocida",
  EN_REVISION: "En revisión",
  RESUELTA: "Resolved",
  DESCARTADA: "Descartada",
  MODELO_ML: "Modelo ML",
  FALLBACK_DETERMINISTA: "Baseline determinista",
  BASELINE_DETERMINISTA: "Baseline determinista",
};
const transitions: Record<AlertState, AlertState[]> = {
  NUEVA: ["RECONOCIDA", "EN_REVISION", "DESCARTADA"],
  RECONOCIDA: ["EN_REVISION", "DESCARTADA"],
  EN_REVISION: ["RESUELTA", "DESCARTADA"],
  RESUELTA: [],
  DESCARTADA: [],
};
const viewTitles: Record<View, string> = {
  alerts: "Dashboard de Alertas de Desabastecimiento",
  inventory: "Inventario",
  sync: "Inventory synchronization",
  predictions: "Predicciones de riesgo",
  history: "Historial de inventario",
  reports: "Reportes de riesgo",
  admin: "Administración",
};
const navItems: { id: View; label: string }[] = [
  { id: "alerts", label: "Alertas" },
  { id: "inventory", label: "Inventario" },
  { id: "sync", label: "Sincronización de inventario" },
  { id: "predictions", label: "Predicciones" },
  { id: "history", label: "Historial" },
  { id: "reports", label: "Reportes" },
  { id: "admin", label: "Administración" },
];

const blankFilters: Filters = {
  centerId: "",
  medicineId: "",
  level: "",
  dateRange: "30",
  alertState: "",
};
const blankInventoryFilters: InventoryFilters = {
  centerId: "",
  medicineId: "",
  period: "",
  date: "",
  state: "",
};

function label(value: string | null | undefined) {
  return value ? labels[value] ?? value.replaceAll("_", " ") : "No disponible";
}

function dateLabel(value: string | null | undefined) {
  if (!value) return "No disponible";
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return "No disponible";
  return new Intl.DateTimeFormat("es", {
    dateStyle: "short",
    timeStyle: "short",
  }).format(parsed);
}

async function readResponse<T>(response: Response): Promise<T> {
  if (response.ok) return response.json() as Promise<T>;
  let body: { detail?: string; message?: string; traceId?: string } = {};
  try {
    body = (await response.json()) as typeof body;
  } catch {
    // Unknown response bodies are intentionally not rendered.
  }
  throw {
    message:
      body.message ??
      body.detail ??
      `The request could not be completed (${response.status}).`,
    traceId: body.traceId,
    status: response.status,
  } satisfies RequestError;
}

function Metric({
  label: title,
  value,
  tone,
}: {
  label: string;
  value: string | number;
  tone?: "critical" | "warning" | "success";
}) {
  return (
    <article className={`metric${tone ? ` metric--${tone}` : ""}`}>
      <span>{title}</span>
      <strong>{value}</strong>
    </article>
  );
}

function StateNotice({
  title,
  children,
  tone = "info",
}: {
  title: string;
  children: React.ReactNode;
  tone?: "info" | "warning" | "error" | "success";
}) {
  const titleId = useId();
  return (
    <section className={`notice notice--${tone}`} aria-labelledby={titleId}>
      <h3 id={titleId}>{title}</h3>
      <div>{children}</div>
    </section>
  );
}

export function InventoryPanel() {
  const [token, setToken] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [authError, setAuthError] = useState("");
  const [authBusy, setAuthBusy] = useState(false);
  const [view, setView] = useState<View>("alerts");
  const [inventory, setInventory] = useState<InventoryItem[]>([]);
  const [inventoryViewData, setInventoryViewData] = useState<InventoryItem[]>([]);
  const [medicines, setMedicamentos] = useState<CatalogItem[]>([]);
  const [centers, setCenters] = useState<CatalogItem[]>([]);
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [predictions, setPredictions] = useState<PredictionItem[]>([]);
  const [dataState, setDataState] = useState<"idle" | "loading" | "ready" | "error">("idle");
  const [dataError, setDataError] = useState<RequestError | null>(null);
  const [refreshMessage, setRefreshMessage] = useState("");
  const [draftFilters, setDraftFilters] = useState<Filters>(blankFilters);
  const [filters, setFilters] = useState<Filters>(blankFilters);
  const [filterNow, setFilterNow] = useState(0);
  const [inventoryDraftFilters, setInventoryDraftFilters] =
    useState<InventoryFilters>(blankInventoryFilters);
  const [inventoryFilters, setInventoryFilters] =
    useState<InventoryFilters>(blankInventoryFilters);
  const [inventoryFilterBusy, setInventoryFilterBusy] = useState(false);
  const [inventoryFilterMessage, setInventoryFilterMessage] = useState("");
  const [selectedAlertId, setSelectedAlertId] = useState<number | null>(null);
  const [selectedAlertSnapshot, setSelectedAlertSnapshot] = useState<AlertItem | null>(null);
  const [alertHistory, setAlertHistory] = useState<Revision[]>([]);
  const [historyState, setHistoryState] = useState<"idle" | "loading" | "ready" | "error">("idle");
  const [selectedInventoryId, setSelectedInventoryId] = useState<number | null>(null);
  const [inventoryHistory, setInventoryHistory] = useState<InventoryHistoryItem[]>([]);
  const [inventoryHistoryState, setInventoryHistoryState] = useState<"idle" | "loading" | "ready" | "error">("idle");
  const [reviewState, setReviewState] = useState<AlertState>("RECONOCIDA");
  const [reviewNote, setReviewNote] = useState("");
  const [pendingReview, setPendingReview] = useState(false);
  const [reviewMessage, setReviewMessage] = useState("");
  const [reviewConfirmation, setReviewConfirmation] = useState<Revision | null>(null);
  const [mutationBusy, setMutationBusy] = useState(false);
  const [predictionMessage, setPredictionMessage] = useState("");
  const [predictionBusy, setPredictionBusy] = useState(false);
  const [syncState, setSyncState] = useState<"idle" | "loading" | "ready" | "error">("idle");
  const [apiHealth, setApiHealth] = useState<string | null>(null);
  const [syncError, setSyncError] = useState("");
  const [inventoryMessage, setInventoryMessage] = useState("");
  const [editingInventory, setEditingInventory] = useState<InventoryItem | null>(null);
  const [formMedicamento, setFormMedicamento] = useState("");
  const [formCenter, setFormCenter] = useState("");
  const [formStock, setFormStock] = useState("");
  const [formPeriod, setFormPeriod] = useState("");
  const workspaceRequestId = useRef(0);
  const alertHistoryRequestId = useRef(0);
  const inventoryHistoryRequestId = useRef(0);
  const inventoryFilterRequestId = useRef(0);
  const sessionGeneration = useRef(0);

  const headers = useMemo(
    () => ({ Authorization: `Bearer ${token}` }),
    [token],
  );
  const inventoryById = useMemo(
    () => new Map(inventory.map((item) => [item.id, item])),
    [inventory],
  );
  const medicineById = useMemo(
    () => new Map(medicines.map((item) => [item.id, item])),
    [medicines],
  );
  const centerById = useMemo(
    () => new Map(centers.map((item) => [item.id, item])),
    [centers],
  );
  const predictionById = useMemo(
    () => new Map(predictions.map((item) => [item.id, item])),
    [predictions],
  );
  const selectedAlert =
    alerts.find((item) => item.id === selectedAlertId) ?? selectedAlertSnapshot;
  const selectedInventory = selectedAlert
    ? inventoryById.get(selectedAlert.inventario_id)
    : undefined;
  const selectedPrediction = selectedAlert
    ? predictionById.get(selectedAlert.prediccion_id)
    : undefined;
  const validNextStates = selectedAlert ? transitions[selectedAlert.estado] : [];
  const unmatchedAlertCount = alerts.filter(
    (alert) => !inventoryById.has(alert.inventario_id),
  ).length;
  const stockByMedicamento = medicines.map((medicine) => {
    const items = inventoryViewData.filter((item) => item.medicamento_id === medicine.id);
    return {
      label: medicine.nombre,
      value: items.length ? Math.round(items.reduce((sum, item) => sum + item.stock_actual, 0) / items.length) : 0,
    };
  }).filter((item) => item.value > 0);
  const predictionByMedicamento = medicines.map((medicine) => {
    const items = predictions.filter((prediction) => inventoryById.get(prediction.inventario_id)?.medicamento_id === medicine.id);
    return {
      label: medicine.nombre,
      value: items.length ? Math.round((items.reduce((sum, item) => sum + item.probabilidad, 0) / items.length) * 100) : 0,
    };
  }).filter((item) => item.value > 0);
  const coverageByMedicamento = medicines.map((medicine) => {
    const items = predictions.filter((prediction) => inventoryById.get(prediction.inventario_id)?.medicamento_id === medicine.id);
    const coverage = items.filter((item) => item.dias_cobertura !== null);
    return {
      label: medicine.nombre,
      value: coverage.length ? Math.round(coverage.reduce((sum, item) => sum + (item.dias_cobertura ?? 0), 0) / coverage.length) : 0,
    };
  }).filter((item) => item.value > 0);

  const loadWorkspace = useCallback(async (
    accessToken = token,
    options: LoadOptions = {},
  ) => {
    if (!accessToken) return;
    const requestId = ++workspaceRequestId.current;
    inventoryFilterRequestId.current += 1;
    setInventoryFilterBusy(false);
    const silent = options.silent ?? false;
    const currentInventoryFilters = inventoryFilters;
    if (!silent) {
      setDataState("loading");
      setDataError(null);
    }
    setRefreshMessage("");
    const requestHeaders = { Authorization: `Bearer ${accessToken}` };
    const filteredQuery = new URLSearchParams({ limit: "100" });
    if (currentInventoryFilters.medicineId) {
      filteredQuery.set("medicamento_id", currentInventoryFilters.medicineId);
    }
    if (currentInventoryFilters.centerId) {
      filteredQuery.set("centro_salud_id", currentInventoryFilters.centerId);
    }
    if (currentInventoryFilters.period) {
      filteredQuery.set("periodo", currentInventoryFilters.period);
    }
    if (currentInventoryFilters.date) {
      filteredQuery.set("fecha", currentInventoryFilters.date);
    }
    if (currentInventoryFilters.state) {
      filteredQuery.set("estado", currentInventoryFilters.state);
    }
    const allInventoryRequest = fetch(`${apiUrl}/api/v1/inventory?limit=100`, {
      headers: requestHeaders,
    }).then(readResponse<InventoryItem[]>);
    const filteredInventoryRequest =
      filteredQuery.toString() === "limit=100"
        ? allInventoryRequest
        : fetch(`${apiUrl}/api/v1/inventory?${filteredQuery}`, {
            headers: requestHeaders,
          }).then(readResponse<InventoryItem[]>);
    try {
      const [
        inventoryData,
        inventoryView,
        medicineData,
        centerData,
        alertData,
        predictionData,
      ] = await Promise.all([
          allInventoryRequest,
          filteredInventoryRequest,
          fetch(`${apiUrl}/api/v1/catalog/medicamentos`, { headers: requestHeaders }).then(readResponse<CatalogItem[]>),
          fetch(`${apiUrl}/api/v1/catalog/centros-salud`, { headers: requestHeaders }).then(readResponse<CatalogItem[]>),
          fetch(`${apiUrl}/api/v1/alerts`, { headers: requestHeaders }).then(readResponse<AlertItem[]>),
          fetch(`${apiUrl}/api/v1/predictions`, { headers: requestHeaders }).then(readResponse<PredictionItem[]>),
        ]);
      if (requestId !== workspaceRequestId.current) return;
      setInventory(inventoryData);
      setInventoryViewData(inventoryView);
      setMedicamentos(medicineData);
      setCenters(centerData);
      setAlerts(alertData);
      setPredictions(predictionData);
      setFormMedicamento((current) => current || String(medicineData[0]?.id ?? ""));
      setFormCenter((current) => current || String(centerData[0]?.id ?? ""));
      setInventoryFilterMessage("");
      setDataState("ready");
    } catch (error) {
      if (requestId !== workspaceRequestId.current) return;
      const requestError = error as RequestError;
      if (silent) {
        setRefreshMessage(
          `Operation completed, but the view could not be refreshed: ${requestError.message}`,
        );
      } else {
        setDataError(requestError);
        setDataState("error");
      }
      if (requestError.status === 401) {
        setToken("");
        setAuthError("Your session expired. Sign in again.");
      }
    }
  }, [inventoryFilters, token]);

  useEffect(() => {
    if (view !== "sync" || !token) return;
    let cancelled = false;
    fetch(`${apiUrl}/api/v1/health`)
      .then(readResponse<{ status: string; service?: string }>)
      .then((health) => {
        if (cancelled) return;
        setApiHealth(health.status);
        setSyncState("ready");
      })
      .catch(() => {
        if (cancelled) return;
        setApiHealth(null);
        setSyncError("Could not query API status.");
        setSyncState("error");
      });
    return () => {
      cancelled = true;
    };
  }, [token, view]);

  const filteredAlerts = useMemo(() => {
    const cutoff =
      filters.dateRange === "all" || filterNow === 0
        ? null
        : filterNow - Number(filters.dateRange) * 24 * 60 * 60 * 1000;
    const order: Record<string, number> = {
      CRITICA: 0,
      MEDIA: 1,
      BAJA: 2,
      INDETERMINADO: 3,
    };
    return alerts
      .filter((alert) => {
        const record = inventoryById.get(alert.inventario_id);
        if (!record) return false;
        if (filters.centerId && String(record.centro_salud_id) !== filters.centerId) return false;
        if (filters.medicineId && String(record.medicamento_id) !== filters.medicineId) return false;
        if (filters.level && alert.nivel !== filters.level) return false;
        if (filters.alertState && alert.estado !== filters.alertState) return false;
        if (cutoff && new Date(alert.creada_en).getTime() < cutoff) return false;
        return true;
      })
      .sort((left, right) => (order[left.nivel] ?? 4) - (order[right.nivel] ?? 4));
  }, [alerts, filterNow, filters, inventoryById]);
  const criticalCount = filteredAlerts.filter((item) => item.nivel === "CRITICA").length;
  const mediumCount = filteredAlerts.filter((item) => item.nivel === "MEDIA").length;
  const reviewedCount = filteredAlerts.filter((item) =>
    ["RECONOCIDA", "EN_REVISION"].includes(item.estado),
  ).length;
  const pendingCount = filteredAlerts.filter((item) => item.estado === "NUEVA").length;
  const hasMediumAlerts = useMemo(() => {
    const cutoff =
      filters.dateRange === "all" || filterNow === 0
        ? null
        : filterNow - Number(filters.dateRange) * 24 * 60 * 60 * 1000;
    return alerts.some((alert) => {
      if (alert.nivel !== "MEDIA") return false;
      const item = inventoryById.get(alert.inventario_id);
      if (!item) return false;
      if (filters.centerId && String(item.centro_salud_id) !== filters.centerId) return false;
      if (filters.medicineId && String(item.medicamento_id) !== filters.medicineId) return false;
      if (filters.alertState && alert.estado !== filters.alertState) return false;
      return !cutoff || new Date(alert.creada_en).getTime() >= cutoff;
    });
  }, [alerts, filterNow, filters, inventoryById]);

  async function signIn(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setAuthBusy(true);
    setAuthError("");
    try {
      const response = await fetch(`${apiUrl}/api/v1/token`, {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: new URLSearchParams({ username, password }),
      });
      const result = await readResponse<{ access_token: string }>(response);
      sessionGeneration.current += 1;
      setToken(result.access_token);
      setPassword("");
      setFilterNow(Date.now());
      void loadWorkspace(result.access_token);
    } catch {
      setAuthError("Sign-in failed. Check your credentials and connection.");
    } finally {
      setAuthBusy(false);
    }
  }

  function signOut() {
    sessionGeneration.current += 1;
    workspaceRequestId.current += 1;
    alertHistoryRequestId.current += 1;
    inventoryHistoryRequestId.current += 1;
    inventoryFilterRequestId.current += 1;
    setInventoryFilterBusy(false);
    setToken("");
    setPassword("");
    setInventory([]);
    setInventoryViewData([]);
    setAlerts([]);
    setPredictions([]);
    setSelectedAlertId(null);
    setSelectedAlertSnapshot(null);
    setSelectedInventoryId(null);
    setDataState("idle");
    setFilterNow(0);
    setInventoryDraftFilters(blankInventoryFilters);
    setInventoryFilters(blankInventoryFilters);
    setView("alerts");
  }

  function applyFilters(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFilters(draftFilters);
    setFilterNow(Date.now());
    setSelectedAlertId(null);
    setSelectedAlertSnapshot(null);
    alertHistoryRequestId.current += 1;
    setReviewConfirmation(null);
    setReviewMessage("");
  }

  function clearFilters() {
    setDraftFilters(blankFilters);
    setFilters(blankFilters);
    setFilterNow(Date.now());
    setSelectedAlertId(null);
    setSelectedAlertSnapshot(null);
    alertHistoryRequestId.current += 1;
  }

  async function requestInventoryView(filtersToApply: InventoryFilters) {
    const requestId = ++inventoryFilterRequestId.current;
    setInventoryFilterBusy(true);
    setInventoryFilterMessage("");
    const query = new URLSearchParams({ limit: "100" });
    if (filtersToApply.medicineId) query.set("medicamento_id", filtersToApply.medicineId);
    if (filtersToApply.centerId) query.set("centro_salud_id", filtersToApply.centerId);
    if (filtersToApply.period) query.set("periodo", filtersToApply.period);
    if (filtersToApply.date) query.set("fecha", filtersToApply.date);
    if (filtersToApply.state) query.set("estado", filtersToApply.state);
    try {
      const result = await readResponse<InventoryItem[]>(
        await fetch(`${apiUrl}/api/v1/inventory?${query}`, { headers }),
      );
      if (requestId !== inventoryFilterRequestId.current) return;
      setInventoryViewData(result);
      setInventoryFilters(filtersToApply);
    } catch (error) {
      if (requestId !== inventoryFilterRequestId.current) return;
      setInventoryFilterMessage(
        `Filters were not applied; the previous query is preserved. ${(error as RequestError).message}`,
      );
    } finally {
      if (requestId === inventoryFilterRequestId.current) setInventoryFilterBusy(false);
    }
  }

  function applyInventoryFilters(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void requestInventoryView(inventoryDraftFilters);
  }

  function clearInventoryFilters() {
    setInventoryDraftFilters(blankInventoryFilters);
    void requestInventoryView(blankInventoryFilters);
  }

  async function openAlert(alert: AlertItem) {
    const requestId = ++alertHistoryRequestId.current;
    setSelectedAlertId(alert.id);
    setSelectedAlertSnapshot(alert);
    setReviewMessage("");
    setReviewConfirmation(null);
    setPendingReview(false);
    setReviewNote("");
    setHistoryState("loading");
    try {
      const revisions = await readResponse<Revision[]>(
        await fetch(`${apiUrl}/api/v1/alerts/${alert.id}/history`, { headers }),
      );
      if (requestId !== alertHistoryRequestId.current) return;
      setAlertHistory(revisions);
      setHistoryState("ready");
      const next = transitions[alert.estado][0];
      setReviewState(next ?? "RECONOCIDA");
    } catch {
      if (requestId !== alertHistoryRequestId.current) return;
      setAlertHistory([]);
      setHistoryState("error");
    }
  }

  async function submitReview(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedAlert) return;
    if (!pendingReview) {
      setPendingReview(true);
      return;
    }
    setMutationBusy(true);
    setReviewMessage("");
    const generation = sessionGeneration.current;
    const selectionRequestId = alertHistoryRequestId.current;
    const correlationId = crypto.randomUUID();
    const previousMaxId = Math.max(0, ...alertHistory.map((revision) => revision.id));
    try {
      const updatedAlert = await readResponse<AlertItem>(
        await fetch(`${apiUrl}/api/v1/alerts/${selectedAlert.id}`, {
          method: "PATCH",
          headers: { ...headers, "Content-Type": "application/json" },
          body: JSON.stringify({
            estado: reviewState,
            observacion: reviewNote.trim(),
            correlation_id: correlationId,
          }),
        }),
      );
      if (generation !== sessionGeneration.current) return;
      if (selectionRequestId !== alertHistoryRequestId.current) {
        await loadWorkspace(token, { silent: true });
        return;
      }
      setSelectedAlertSnapshot(updatedAlert);
      setReviewState(transitions[updatedAlert.estado][0] ?? "RECONOCIDA");
      setPendingReview(false);
      setReviewNote("");
      let revisions: Revision[];
      try {
        revisions = await readResponse<Revision[]>(
          await fetch(`${apiUrl}/api/v1/alerts/${selectedAlert.id}/history`, { headers }),
        );
      } catch {
        setReviewConfirmation(null);
        setHistoryState("error");
        setReviewMessage(
          "The API accepted the transition, but its history could not be verified.",
        );
        await loadWorkspace(token, { silent: true });
        return;
      }
      if (generation !== sessionGeneration.current) return;
      if (selectionRequestId !== alertHistoryRequestId.current) {
        await loadWorkspace(token, { silent: true });
        return;
      }
      const confirmation =
        revisions.find(
          (revision) =>
            revision.id > previousMaxId &&
            revision.estado_nuevo === reviewState &&
            revision.correlationId === correlationId,
        ) ?? null;
      setAlertHistory(revisions);
      setReviewConfirmation(confirmation);
      setReviewMessage(
        confirmation
          ? "The transition was persisted and verified in history."
          : "The API accepted the request, but the new revision could not be verified.",
      );
      await loadWorkspace(token, { silent: true });
    } catch (error) {
      setReviewMessage(
        `Transition was not confirmed: ${(error as RequestError).message}`,
      );
    } finally {
      setMutationBusy(false);
    }
  }

  async function openInventoryHistory(item: InventoryItem) {
    const requestId = ++inventoryHistoryRequestId.current;
    setSelectedInventoryId(item.id);
    setInventoryHistoryState("loading");
    setInventoryHistory([]);
    setView("history");
    try {
      const history = await readResponse<InventoryHistoryItem[]>(
        await fetch(`${apiUrl}/api/v1/inventory/${item.id}/history`, { headers }),
      );
      if (requestId !== inventoryHistoryRequestId.current) return;
      setInventoryHistory(history);
      setInventoryHistoryState("ready");
    } catch {
      if (requestId !== inventoryHistoryRequestId.current) return;
      setInventoryHistoryState("error");
    }
  }

  async function runPredictions() {
    setPredictionBusy(true);
    setPredictionMessage("");
    const generation = sessionGeneration.current;
    try {
      const result = await readResponse<PredictionItem[]>(
        await fetch(`${apiUrl}/api/v1/risk/evaluate`, {
          method: "POST",
          headers: {
            ...headers,
            "Idempotency-Key": `risk-ui:${crypto.randomUUID()}`,
            "X-Correlation-Id": crypto.randomUUID(),
          },
        }),
      );
      if (generation !== sessionGeneration.current) return;
      setPredictionMessage(
        `The API recorded ${result.length} result${result.length === 1 ? "" : "s"}. Visible information comes from the authorized service.`,
      );
      await loadWorkspace(token, { silent: true });
    } catch (error) {
      setPredictionMessage(
        `Analysis could not be executed: ${(error as RequestError).message}`,
      );
    } finally {
      setPredictionBusy(false);
    }
  }

  async function saveInventory(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setInventoryMessage("");
    if (!formMedicamento || !formCenter) {
      setInventoryMessage("No authorized medicine or center is available to record inventory.");
      return;
    }
    if (
      editingInventory &&
      (Number(formMedicamento) !== editingInventory.medicamento_id ||
        Number(formCenter) !== editingInventory.centro_salud_id)
    ) {
      setInventoryMessage("The medicine or center cannot be changed for an existing record.");
      return;
    }
    const payload: Record<string, number | string> = {
      medicamento_id: Number(formMedicamento),
      centro_salud_id: Number(formCenter),
      stock_actual: Number(formStock),
    };
    if (formPeriod.trim()) payload.periodo = formPeriod.trim();
    if (editingInventory) payload.expected_version = editingInventory.version;
    setMutationBusy(true);
    const generation = sessionGeneration.current;
    try {
      await readResponse<InventoryItem>(
        // The API upserts the unique medicine/center pair and requires expected_version on edits.
        await fetch(`${apiUrl}/api/v1/inventory`, {
          method: "POST",
          headers: {
            ...headers,
            "Content-Type": "application/json",
            "Idempotency-Key": `inventory-ui:${crypto.randomUUID()}`,
          },
          body: JSON.stringify(payload),
        }),
      );
      if (generation !== sessionGeneration.current) return;
      setInventoryMessage("The update was recorded in the authorized inventory.");
      setFormStock("");
      setEditingInventory(null);
      await loadWorkspace(token, { silent: true });
    } catch (error) {
      setInventoryMessage(
        `Inventory could not be saved: ${(error as RequestError).message}`,
      );
    } finally {
      setMutationBusy(false);
    }
  }

  function editItem(item: InventoryItem) {
    setEditingInventory(item);
    setFormMedicamento(String(item.medicamento_id));
    setFormCenter(String(item.centro_salud_id));
    setFormStock(String(item.stock_actual));
    setFormPeriod(item.periodo ?? "");
    setView("inventory");
    window.setTimeout(() => document.getElementById("inventory-form-title")?.focus(), 0);
  }

  if (!token) {
    return (
      <div className="app-frame app-frame--login">
        <header className="topbar">
          <strong>Acceso al sistema</strong>
          <span>DeepPharma</span>
        </header>
        <main className="login-stage">
          <form className="login-card" onSubmit={signIn}>
            <h1>Sign in</h1>
            <label htmlFor="username">Usuario</label>
            <input
              autoComplete="username"
              id="username"
              name="username"
              required
              value={username}
              onChange={(event) => setUsername(event.target.value)}
            />
            <label htmlFor="password">Contraseña</label>
            <input
              autoComplete="current-password"
              id="password"
              name="password"
              required
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
            />
            {authError && <p className="form-error" role="alert">{authError}</p>}
            <button className="button button--primary" disabled={authBusy} type="submit">
              {authBusy ? "Ingresando…" : "Iniciar sesión"}
            </button>
            <p className="login-help">
              Si no puedes acceder, contacta al administrador del sistema.
            </p>
            <p className="data-boundary">
              Academic and experimental tool. Not a clinical decision system.
            </p>
          </form>
        </main>
      </div>
    );
  }

  return (
    <div className="app-frame">
      <header className="topbar">
        <div className="topbar__identity">
          <strong>{viewTitles[view]}</strong>
          <span className="topbar__role">Session: {username || "authenticated user"}</span>
        </div>
        <div className="topbar__actions">
          <span>DeepPharma</span>
          <button className="button button--quiet" onClick={signOut} type="button">
            Sign out
          </button>
        </div>
      </header>
      <a className="skip-link" href="#main-content">Saltar al contenido principal</a>
      <nav className="workspace-nav" aria-label="Secciones del sistema">
        {navItems.map((item) => (
          <button
            aria-current={view === item.id ? "page" : undefined}
            className={view === item.id ? "workspace-nav__item is-active" : "workspace-nav__item"}
            key={item.id}
            onClick={() => {
              if (item.id === "sync") {
                setSyncState("loading");
                setSyncError("");
              }
              alertHistoryRequestId.current += 1;
              inventoryHistoryRequestId.current += 1;
              setView(item.id);
              setSelectedAlertId(null);
              setReviewMessage("");
            }}
            type="button"
          >
            {item.label}
          </button>
        ))}
      </nav>
      <main className="workspace" id="main-content">
        <div className="workspace__heading">
          <div>
            <p className="eyebrow">DeepPharma · inventory operations</p>
            <h1>{viewTitles[view]}</h1>
          </div>
          <p className="scope-note">
            The server limits every query to this account’s authorized scope.
          </p>
        </div>
        <div className="boundary-banner" role="note">
          Operational risk baseline for human review. It is not a clinical prediction,
          a purchase order, or an institutional claim.
        </div>
        {dataState === "loading" && (
          <p className="state-line" role="status">Loading authorized inventory and alerts…</p>
        )}
        {dataState === "error" && (
          <StateNotice title="Information could not be loaded" tone="error">
            <p>{dataError?.message ?? "The service did not respond."}</p>
            {dataError?.traceId && <small>Traza: {dataError.traceId}</small>}
            <button className="button" onClick={() => void loadWorkspace()} type="button">
              Retry
            </button>
          </StateNotice>
        )}
        {refreshMessage && (
          <StateNotice title="The view is preserving previous data" tone="warning">
            <p>{refreshMessage}</p>
            <button
              className="button"
              onClick={() => void loadWorkspace(token, { silent: true })}
              type="button"
            >
              Retry refresh
            </button>
          </StateNotice>
        )}
        {dataState === "ready" && (
          <>
            {view === "alerts" && (
              <section aria-labelledby="alerts-view-title">
                <h2 className="visually-hidden" id="alerts-view-title">Alert panel</h2>
                <form className="filters" onSubmit={applyFilters}>
                  <label>
                    Centro de salud
                    <select
                      value={draftFilters.centerId}
                      onChange={(event) => setDraftFilters({ ...draftFilters, centerId: event.target.value })}
                    >
                      <option value="">All los centros</option>
                      {centers.map((center) => <option key={center.id} value={center.id}>{center.nombre}</option>)}
                    </select>
                  </label>
                  <label>
                    Medicamento
                    <select
                      value={draftFilters.medicineId}
                      onChange={(event) => setDraftFilters({ ...draftFilters, medicineId: event.target.value })}
                    >
                      <option value="">All</option>
                      {medicines.map((medicine) => <option key={medicine.id} value={medicine.id}>{medicine.nombre}</option>)}
                    </select>
                  </label>
                  <label>
                    Nivel de riesgo
                    <select
                      value={draftFilters.level}
                      onChange={(event) => setDraftFilters({ ...draftFilters, level: event.target.value })}
                    >
                      <option value="">All</option>
                      <option value="CRITICA">Critical</option>
                      <option value="MEDIA">Medium</option>
                      <option value="BAJA">Low</option>
                      <option value="INDETERMINADO">Undetermined</option>
                    </select>
                  </label>
                  <label>
                    Date
                    <select
                      value={draftFilters.dateRange}
                      onChange={(event) => setDraftFilters({ ...draftFilters, dateRange: event.target.value })}
                    >
                      <option value="30">Últimos 30 días</option>
                      <option value="7">Últimos 7 días</option>
                      <option value="all">Todo el periodo</option>
                    </select>
                  </label>
                  <label>
                    Estado de revisión
                    <select
                      value={draftFilters.alertState}
                      onChange={(event) => setDraftFilters({ ...draftFilters, alertState: event.target.value })}
                    >
                      <option value="">All</option>
                      <option value="NUEVA">Pending</option>
                      <option value="RECONOCIDA">Acknowledged</option>
                      <option value="EN_REVISION">Under review</option>
                      <option value="DESCARTADA">Dismissed</option>
                    </select>
                  </label>
                  <div className="filter-actions">
                    <button className="button button--dark" type="submit">Aplicar</button>
                    <button className="button" onClick={clearFilters} type="button">Limpiar</button>
                  </div>
                </form>

                <div className="metrics" aria-label="Alert summary">
                  <Metric label="Active alerts" value={filteredAlerts.length} />
                  <Metric label="Crítico" value={criticalCount} tone="critical" />
                  <Metric label="Medio" value={mediumCount} tone="warning" />
                  <Metric label="Acknowledged / under review" value={reviewedCount} tone="success" />
                  <Metric label="Pendings" value={pendingCount} tone="warning" />
                </div>
                <OperationalCharts
                  alerts={filteredAlerts}
                  inventory={inventory}
                  predictions={predictions}
                />
                {unmatchedAlertCount > 0 && (
                  <StateNotice title="Resumen parcial" tone="warning">
                    <p>
                      {unmatchedAlertCount} alert(s) refer to inventory records that are not present
                      in the available query. They are excluded from the table and totals; the API
                      limita cada lista a 100 registros.
                    </p>
                  </StateNotice>
                )}

                {filteredAlerts.length === 0 ? (
                  <StateNotice title="Sin coincidencias">
                    <p>
                      There are no active alerts for the selected scope and filters. This empty state
                      does not indicate an error or absence of risk.
                    </p>
                    {filters.level === "CRITICA" && hasMediumAlerts && (
                      <button
                        className="button button--dark"
                        onClick={() => {
                          const next = { ...filters, level: "MEDIA" };
                          setFilters(next);
                          setDraftFilters(next);
                        }}
                        type="button"
                      >
                        Switch to medium risk
                      </button>
                    )}
                  </StateNotice>
                ) : (
                  <div className="table-wrap">
                    <table>
                      <thead>
                        <tr>
                          <th scope="col">Medicamento</th>
                          <th scope="col">Centro de salud</th>
                          <th scope="col">Riesgo</th>
                          <th scope="col">Stock actual</th>
                          <th scope="col">Cobertura</th>
                          <th scope="col">Predicción</th>
                          <th scope="col">Estado</th>
                          <th scope="col">Acción</th>
                        </tr>
                      </thead>
                      <tbody>
                        {filteredAlerts.map((alert) => {
                          const item = inventoryById.get(alert.inventario_id);
                          const prediction = predictionById.get(alert.prediccion_id);
                          return (
                            <tr key={alert.id}>
                              <td>{item ? medicineById.get(item.medicamento_id)?.nombre ?? "No disponible" : "No disponible"}</td>
                              <td>{item ? centerById.get(item.centro_salud_id)?.nombre ?? "No disponible" : "No disponible"}</td>
                              <td><span className={`risk-tag risk-tag--${alert.nivel.toLowerCase()}`}>{label(alert.nivel)}</span></td>
                              <td>{item ? `${item.stock_actual} units` : "No disponible"}</td>
                              <td>{prediction?.dias_cobertura == null ? "Undetermined" : `${prediction.dias_cobertura.toFixed(1)} days`}</td>
                              <td>{prediction ? dateLabel(prediction.generado_en) : "No disponible"}</td>
                              <td>{label(alert.estado)}{item?.estado === "DESACTUALIZADO" && <span className="badge badge--warning"> · Stale</span>}</td>
                              <td><button className="button button--link" onClick={() => void openAlert(alert)} type="button">Ver detalle</button></td>
                            </tr>
                          );
                        })}
                      </tbody>
                    </table>
                  </div>
                )}
                {selectedAlert && (
                  <section className="detail-card" aria-labelledby="alert-detail-title">
                    <div className="section-heading">
                      <div>
                        <p className="eyebrow">Alert detail · {label(selectedAlert.nivel)}</p>
                        <h2 id="alert-detail-title">
                          {selectedInventory ? medicineById.get(selectedInventory.medicamento_id)?.nombre : "Alerta"}
                          {" · "}
                          {selectedInventory ? centerById.get(selectedInventory.centro_salud_id)?.nombre : "Center unavailable"}
                        </h2>
                      </div>
                      <button className="button" onClick={() => setSelectedAlertId(null)} type="button">
                        Volver al dashboard
                      </button>
                    </div>
                    <dl className="detail-grid">
                      <dt>Stock actual</dt><dd>{selectedInventory ? `${selectedInventory.stock_actual} units` : "No disponible"}</dd>
                      <dt>Cobertura estimada</dt><dd>{selectedPrediction?.dias_cobertura == null ? "Undetermined" : `${selectedPrediction.dias_cobertura.toFixed(1)} days`}</dd>
                      <dt>Fecha de predicción</dt><dd>{dateLabel(selectedPrediction?.generado_en)}</dd>
                      <dt>Origen y versión</dt><dd>{selectedPrediction ? `${label(selectedPrediction.origen)} · ${selectedPrediction.modelo_version}` : "No disponible"}</dd>
                      <dt>Inventory status</dt><dd>{label(selectedInventory?.estado)}</dd>
                      <dt>Projected stock</dt><dd>No disponible in the current contract</dd>
                      <dt>Limitaciones</dt><dd>{selectedPrediction?.limitaciones.length ? selectedPrediction.limitaciones.join("; ") : "Not declared by the API"}</dd>
                      <dt>Informational action</dt><dd>Review inventory and record an authorized transition. This is not a purchase order.</dd>
                    </dl>
                    {historyState === "loading" && <p className="state-line" role="status">Loading review history…</p>}
                    {historyState === "error" && <p className="form-error" role="alert">Could not load this alert history.</p>}
                    {historyState === "ready" && (
                      <>
                        <h3>Historial de revisión</h3>
                        {alertHistory.length === 0 ? (
                          <p className="muted">No hay transiciones anteriores registradas.</p>
                        ) : (
                          <ol className="audit-list">
                            {alertHistory.map((revision) => (
                              <li key={revision.id}>
                                <strong>{label(revision.estado_anterior)} → {label(revision.estado_nuevo)}</strong>
                                <span>{revision.actor} · {dateLabel(revision.fecha)}</span>
                                <span>{revision.observacion ?? "No note"}</span>
                              </li>
                            ))}
                          </ol>
                        )}
                        {validNextStates.length > 0 && (
                          <form className="review-form" onSubmit={submitReview}>
                            <h3>Registrar transición</h3>
                            <label>
                              Estado siguiente
                              <select
                                value={reviewState}
                                onChange={(event) => setReviewState(event.target.value as AlertState)}
                              >
                                {validNextStates.map((state) => <option key={state} value={state}>{label(state)}</option>)}
                              </select>
                            </label>
                            <label>
                              Note
                              <textarea
                                maxLength={500}
                                required
                                value={reviewNote}
                                onChange={(event) => setReviewNote(event.target.value)}
                              />
                            </label>
                            {pendingReview ? (
                              <div className="confirm-row" role="group" aria-label="Confirmar transición">
                                <p>Confirm the change to <strong>{label(reviewState)}</strong>. The API will validate permission and transition.</p>
                                <button className="button button--primary" disabled={mutationBusy} type="submit">
                                  {mutationBusy ? "Saving…" : "Confirmar transición"}
                                </button>
                                <button className="button" onClick={() => setPendingReview(false)} type="button">Cancelar</button>
                              </div>
                            ) : (
                              <button className="button button--primary" type="submit">Revisar transición</button>
                            )}
                          </form>
                        )}
                        {reviewMessage && <p className="state-line" role="status">{reviewMessage}</p>}
                        {reviewConfirmation && (
                          <StateNotice title="Transition verified" tone="success">
                            <p>
                              {label(reviewConfirmation.estado_anterior)} → {label(reviewConfirmation.estado_nuevo)}
                              {" · "}{reviewConfirmation.actor} · {dateLabel(reviewConfirmation.fecha)}
                            </p>
                            <p>{reviewConfirmation.observacion ?? "No note"}</p>
                          </StateNotice>
                        )}
                      </>
                    )}
                  </section>
                )}
                <p className="footnote">
                  Display priority: Critical → Medium → Low → Undetermined.
                  This is a review order, not an institutional rule. The API returns
                  up to 100 alerts per query and omits resolved alerts.
                </p>
              </section>
            )}

            {view === "inventory" && (
              <section aria-labelledby="inventory-view-title">
                <div className="section-heading">
                  <div>
                    <p className="eyebrow">Query within authorized scope</p>
                    <h2 id="inventory-view-title">Inventario actual</h2>
                  </div>
                  <span className="scope-note">{centers.length} center(s) available according to the API</span>
                </div>
                <form className="filters inventory-filters" onSubmit={applyInventoryFilters}>
                  <label>
                    Centro de salud
                    <select
                      value={inventoryDraftFilters.centerId}
                      onChange={(event) =>
                        setInventoryDraftFilters({
                          ...inventoryDraftFilters,
                          centerId: event.target.value,
                        })
                      }
                    >
                      <option value="">All los centros</option>
                      {centers.map((center) => (
                        <option key={center.id} value={center.id}>{center.nombre}</option>
                      ))}
                    </select>
                  </label>
                  <label>
                    Medicamento
                    <select
                      value={inventoryDraftFilters.medicineId}
                      onChange={(event) =>
                        setInventoryDraftFilters({
                          ...inventoryDraftFilters,
                          medicineId: event.target.value,
                        })
                      }
                    >
                      <option value="">All</option>
                      {medicines.map((medicine) => (
                        <option key={medicine.id} value={medicine.id}>{medicine.nombre}</option>
                      ))}
                    </select>
                  </label>
                  <label>
                    Period
                    <input
                      maxLength={80}
                      placeholder="AAAA-MM"
                      value={inventoryDraftFilters.period}
                      onChange={(event) =>
                        setInventoryDraftFilters({
                          ...inventoryDraftFilters,
                          period: event.target.value,
                        })
                      }
                    />
                  </label>
                  <label>
                    Last updated
                    <input
                      type="date"
                      value={inventoryDraftFilters.date}
                      onChange={(event) =>
                        setInventoryDraftFilters({
                          ...inventoryDraftFilters,
                          date: event.target.value,
                        })
                      }
                    />
                  </label>
                  <label>
                    Freshness
                    <select
                      value={inventoryDraftFilters.state}
                      onChange={(event) =>
                        setInventoryDraftFilters({
                          ...inventoryDraftFilters,
                          state: event.target.value,
                        })
                      }
                    >
                      <option value="">Todas</option>
                      <option value="ACTUAL">Vigente</option>
                      <option value="DESACTUALIZADO">Stale</option>
                    </select>
                  </label>
                  <div className="filter-actions">
                    <button className="button button--dark" disabled={inventoryFilterBusy} type="submit">
                      {inventoryFilterBusy ? "Aplicando…" : "Apply"}
                    </button>
                    <button className="button" disabled={inventoryFilterBusy} onClick={clearInventoryFilters} type="button">
                      Clear
                    </button>
                  </div>
                </form>
                {inventoryFilterMessage && (
                  <p className="form-error" role="alert">{inventoryFilterMessage}</p>
                )}
                <p className="footnote">Filtros aplicados: {[
                  inventoryFilters.centerId && "centro",
                  inventoryFilters.medicineId && "medicamento",
                  inventoryFilters.period && "periodo",
                  inventoryFilters.date && "fecha",
                  inventoryFilters.state && "vigencia",
                ].filter(Boolean).join(", ") || "none"}. The general inventory query and filtered view remain separate; the API limits each list to 100 records.</p>
                <SimpleOperationalChart
                  eyebrow="Inventory reading"
                  kind="inventory"
                  items={stockByMedicamento}
                  title="Stock by medicine"
                />
                <form className="inventory-form" onSubmit={saveInventory}>
                  <h3 id="inventory-form-title" tabIndex={-1}>
                    {editingInventory ? `Update inventory · version ${editingInventory.version}` : "Record inventory"}
                  </h3>
                  {centers.length === 0 || medicines.length === 0 ? (
                    <p className="form-help">
                      No authorized centers or medicines are available. Inventory cannot be recorded.
                    </p>
                  ) : null}
                  {editingInventory && (
                    <p className="form-help">
                      The API identifies the record by medicine and center and validates the current version before saving.
                    </p>
                  )}
                  <label>
                    Medicamento
                    <select disabled={Boolean(editingInventory)} required value={formMedicamento} onChange={(event) => setFormMedicamento(event.target.value)}>
                      {medicines.map((medicine) => <option key={medicine.id} value={medicine.id}>{medicine.nombre}</option>)}
                    </select>
                  </label>
                  <label>
                    Centro de salud
                    <select disabled={Boolean(editingInventory)} required value={formCenter} onChange={(event) => setFormCenter(event.target.value)}>
                      {centers.map((center) => <option key={center.id} value={center.id}>{center.nombre}</option>)}
                    </select>
                  </label>
                  <label>
                    Stock actual
                    <input min="0" required type="number" value={formStock} onChange={(event) => setFormStock(event.target.value)} />
                  </label>
                  <label>
                    Period
                    <input maxLength={80} placeholder="AAAA-MM (opcional)" value={formPeriod} onChange={(event) => setFormPeriod(event.target.value)} />
                  </label>
                  <div className="form-actions">
                    <button className="button button--primary" disabled={mutationBusy || centers.length === 0 || medicines.length === 0} type="submit">
                      {mutationBusy ? "Saving…" : editingInventory ? "Save update" : "Record"}
                    </button>
                    {editingInventory && (
                      <button className="button" onClick={() => setEditingInventory(null)} type="button">Cancel edit</button>
                    )}
                  </div>
                </form>
                {inventoryMessage && <p className="state-line" role="status">{inventoryMessage}</p>}
                {inventoryViewData.length === 0 ? (
                  <StateNotice title="No inventory available">
                    No records are available for the authorized scope. An empty result does not mean stock is sufficient.
                  </StateNotice>
                ) : (
                  <div className="table-wrap">
                    <table>
                      <thead><tr><th scope="col">Medicamento</th><th scope="col">Center</th><th scope="col">Stock</th><th scope="col">Vigencia</th><th scope="col">Source</th><th scope="col">Última actualización</th><th scope="col">Acción</th></tr></thead>
                      <tbody>
                        {inventoryViewData.map((item) => (
                          <tr key={item.id}>
                            <td>{medicineById.get(item.medicamento_id)?.nombre ?? "No disponible"}</td>
                            <td>{centerById.get(item.centro_salud_id)?.nombre ?? "No disponible"}</td>
                            <td>{item.stock_actual} units</td>
                            <td>{label(item.estado)}</td>
                            <td>{item.provenance?.fuente ?? "No disponible"}</td>
                            <td>{dateLabel(item.actualizado_en)}</td>
                            <td className="table-actions">
                              <button className="button button--link" onClick={() => editItem(item)} type="button">Editar</button>
                              <button className="button button--link" onClick={() => void openInventoryHistory(item)} type="button">Historial</button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </section>
            )}

            {view === "sync" && (
              <section aria-labelledby="sync-title">
                <h2 id="sync-title">Connectivity status</h2>
                <div className="metrics metrics--sync">
                  <Metric label="API" value={syncState === "loading" ? "Consultando…" : apiHealth === "ok" ? "Available" : syncState === "error" ? "Sin respuesta" : "—"} tone={apiHealth === "ok" ? "success" : syncState === "error" ? "critical" : undefined} />
                  <Metric label="Visible authorized centers" value={centers.length} />
                  <Metric label="Last external synchronization" value="No disponible" />
                  <Metric label="Records received" value="No disponible" />
                </div>
                <SimpleOperationalChart
                  eyebrow="Connectivity scope"
                  kind="sync"
                  items={[
                    { label: "API", value: apiHealth === "ok" ? 1 : 0 },
                    { label: "SALMI", value: 0 },
                  ]}
                  title="Available data sources"
                />
                {syncState === "error" && <StateNotice title="Could not query the API" tone="error">{syncError}</StateNotice>}
                <StateNotice title="SALMI connection not configured" tone="warning">
                  <p>
                    The API may be available, but this project has no verified
                    SALMI integration. No simulated synchronization will be started.
                  </p>
                  <button className="button" disabled type="button">Sync now · unavailable</button>
                </StateNotice>
                <div className="table-wrap">
                  <table>
                    <thead><tr><th scope="col">Centro de salud autorizado</th><th scope="col">Resultado de sincronización</th><th scope="col">Evidencia</th></tr></thead>
                    <tbody>
                      {centers.length === 0 ? (
                        <tr><td colSpan={3}>No assigned centers are visible in the API.</td></tr>
                      ) : centers.map((center) => (
                        <tr key={center.id}><td>{center.nombre}</td><td>No disponible</td><td>No source adapter configured</td></tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <p className="footnote">API health does not establish synchronization, freshness, or institutional validity of the data.</p>
              </section>
            )}

            {view === "predictions" && (
              <section aria-labelledby="prediction-title">
                <div className="section-heading">
                  <div>
                    <p className="eyebrow">Operational review · API-defined horizon</p>
                    <h2 id="prediction-title">Risk runs</h2>
                  </div>
                  <button className="button button--primary" disabled={predictionBusy} onClick={() => void runPredictions()} type="button">
                    {predictionBusy ? "Running…" : "Run analysis"}
                  </button>
                </div>
                <div className="metrics">
                  <Metric label="Available results" value={predictions.length} />
                  <Metric label="Criticals" value={predictions.filter((item) => item.nivel === "CRITICA").length} tone="critical" />
                  <Metric label="Mediums" value={predictions.filter((item) => item.nivel === "MEDIA").length} tone="warning" />
                  <Metric label="Undetermineds" value={predictions.filter((item) => item.nivel === "INDETERMINADO" || item.dias_cobertura == null).length} />
                </div>
                <SimpleOperationalChart
                  eyebrow="30-day operating horizon"
                  kind="prediction"
                  items={predictionByMedicamento}
                  title="Stockout probability curve"
                />
                <SimpleOperationalChart
                  eyebrow="Projected inventory runway"
                  kind="history"
                  items={coverageByMedicamento}
                  title="Average coverage by medicine"
                />
                {predictionBusy && (
                  <div className="progress-state">
                    <label htmlFor="prediction-progress">Solicitud en curso</label>
                    <progress id="prediction-progress" />
                    <span role="status">Waiting for the authorized API result…</span>
                  </div>
                )}
                {predictionMessage && <p className="state-line" role="status">{predictionMessage}</p>}
                <StateNotice title="Result scope">
                  <p>
                    Each result includes its source, version, coverage, and limitations. Missing values
                    remain undetermined; they are not converted into low risk or “OK”.
                  </p>
                </StateNotice>
                {predictions.length === 0 ? (
                  <StateNotice title="No risk results available">
                    Run the authorized analysis to request results for accessible inventory.
                  </StateNotice>
                ) : (
                  <div className="table-wrap">
                    <table>
                      <thead><tr><th scope="col">Medicamento</th><th scope="col">Center</th><th scope="col">Nivel</th><th scope="col">Cobertura</th><th scope="col">Source / version</th><th scope="col">Fecha</th><th scope="col">Limitaciones</th></tr></thead>
                      <tbody>
                        {predictions.map((prediction) => {
                          const item = inventoryById.get(prediction.inventario_id);
                          return (
                            <tr key={prediction.id}>
                              <td>{item ? medicineById.get(item.medicamento_id)?.nombre ?? "No disponible" : "No disponible"}</td>
                              <td>{item ? centerById.get(item.centro_salud_id)?.nombre ?? "No disponible" : "No disponible"}</td>
                              <td><span className={`risk-tag risk-tag--${prediction.nivel.toLowerCase()}`}>{label(prediction.nivel)}</span></td>
                              <td>{prediction.dias_cobertura == null ? "Undetermined" : `${prediction.dias_cobertura.toFixed(1)} days`}</td>
                              <td>{label(prediction.origen)} · {prediction.modelo_version}</td>
                              <td>{dateLabel(prediction.generado_en)}</td>
                              <td>{prediction.limitaciones.length ? prediction.limitaciones.join("; ") : "Not declared"}</td>
                            </tr>
                          );
                        })}
                      </tbody>
                    </table>
                  </div>
                )}
                <p className="footnote">Execution history is not exposed by the current API; this list contains only accessible results (maximum 100 per query).</p>
              </section>
            )}

            {view === "history" && (
              <section aria-labelledby="history-title">
                <h2 id="history-title">Inventory history</h2>
                {selectedInventoryId === null ? (
                  <div className="table-wrap">
                    <table>
                      <thead><tr><th scope="col">Medicamento</th><th scope="col">Center</th><th scope="col">Stock actual</th><th scope="col">Acción</th></tr></thead>
                      <tbody>
                        {inventory.map((item) => (
                          <tr key={item.id}>
                            <td>{medicineById.get(item.medicamento_id)?.nombre ?? "No disponible"}</td>
                            <td>{centerById.get(item.centro_salud_id)?.nombre ?? "No disponible"}</td>
                            <td>{item.stock_actual} units</td>
                            <td><button className="button button--link" onClick={() => void openInventoryHistory(item)} type="button">Ver historial</button></td>
                          </tr>
                        ))}
                        {inventory.length === 0 && <tr><td colSpan={4}>No inventory records.</td></tr>}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <>
                    <button className="button" onClick={() => setSelectedInventoryId(null)} type="button">Back to inventory</button>
                    <h3>
                      {(() => {
                        const item = inventoryById.get(selectedInventoryId);
                        return item
                          ? `${medicineById.get(item.medicamento_id)?.nombre ?? "Medicamento"} · ${centerById.get(item.centro_salud_id)?.nombre ?? "Center"}`
                          : `Inventario ${selectedInventoryId}`;
                      })()}
                    </h3>
                    {inventoryHistoryState === "loading" && <p className="state-line" role="status">Loading history…</p>}
                    {inventoryHistoryState === "error" && <StateNotice title="Could not load history" tone="error">Retry from the inventory list.</StateNotice>}
                    {inventoryHistoryState === "ready" && (
                      inventoryHistory.length === 0 ? (
                        <StateNotice title="No movements recorded">No transitions are available for this record.</StateNotice>
                      ) : (
                        <>
                          <SimpleOperationalChart
                            eyebrow="Change traceability"
                            kind="history"
                            items={inventoryHistory.map((entry) => ({
                              label: dateLabel(entry.registrado_en),
                              value: entry.stock_nuevo,
                            }))}
                            title="Stock evolution"
                          />
                          <div className="table-wrap">
                            <table>
                              <thead><tr><th scope="col">Fecha</th><th scope="col">Previous stock</th><th scope="col">New stock</th><th scope="col">Source</th><th scope="col">Actor</th><th scope="col">Version</th></tr></thead>
                              <tbody>{inventoryHistory.map((entry) => (
                                <tr key={entry.id}><td>{dateLabel(entry.registrado_en)}</td><td>{entry.stock_anterior}</td><td>{entry.stock_nuevo}</td><td>{entry.fuente}</td><td>{entry.actor}</td><td>{entry.version ?? "No disponible"}</td></tr>
                              ))}</tbody>
                            </table>
                          </div>
                        </>
                      )
                    )}
                  </>
                )}
              </section>
            )}

            {view === "reports" && (
              <section aria-labelledby="reports-title">
                <h2 id="reports-title">Generate risk report</h2>
                <form className="filters" onSubmit={applyFilters}>
                  <label>
                    Centro de salud
                    <select value={draftFilters.centerId} onChange={(event) => setDraftFilters({ ...draftFilters, centerId: event.target.value })}>
                      <option value="">All los centros autorizados</option>
                      {centers.map((center) => <option key={center.id} value={center.id}>{center.nombre}</option>)}
                    </select>
                  </label>
                  <label>
                    Nivel de riesgo
                    <select value={draftFilters.level} onChange={(event) => setDraftFilters({ ...draftFilters, level: event.target.value })}>
                      <option value="">All</option><option value="CRITICA">Critical</option><option value="MEDIA">Medium</option><option value="BAJA">Low</option><option value="INDETERMINADO">Undetermined</option>
                    </select>
                  </label>
                  <label>
                    Medicamento
                    <select value={draftFilters.medicineId} onChange={(event) => setDraftFilters({ ...draftFilters, medicineId: event.target.value })}>
                      <option value="">All</option>
                      {medicines.map((medicine) => <option key={medicine.id} value={medicine.id}>{medicine.nombre}</option>)}
                    </select>
                  </label>
                  <label>
                    Period
                    <select
                      value={draftFilters.dateRange}
                      onChange={(event) => setDraftFilters({ ...draftFilters, dateRange: event.target.value })}
                    >
                      <option value="30">Últimos 30 días</option>
                      <option value="7">Últimos 7 días</option>
                      <option value="all">Todo el periodo</option>
                    </select>
                  </label>
                  <button className="button button--dark" type="submit">Update preview</button>
                </form>
                <h3>Preview · data within authorized scope</h3>
                <OperationalCharts
                  alerts={filteredAlerts}
                  inventory={inventory}
                  predictions={predictions}
                />
                <div className="table-wrap">
                  <table>
                    <thead><tr><th scope="col">Medicamento</th><th scope="col">Center</th><th scope="col">Risk</th><th scope="col">Cobertura</th><th scope="col">Source</th><th scope="col">Fecha</th></tr></thead>
                    <tbody>
                      {filteredAlerts.map((alert) => {
                        const item = inventoryById.get(alert.inventario_id);
                        const prediction = predictionById.get(alert.prediccion_id);
                        return <tr key={alert.id}><td>{item ? medicineById.get(item.medicamento_id)?.nombre ?? "No disponible" : "No disponible"}</td><td>{item ? centerById.get(item.centro_salud_id)?.nombre ?? "No disponible" : "No disponible"}</td><td>{label(alert.nivel)}</td><td>{prediction?.dias_cobertura == null ? "Undetermined" : `${prediction.dias_cobertura.toFixed(1)} days`}</td><td>{prediction ? label(prediction.origen) : "No disponible"}</td><td>{dateLabel(alert.creada_en)}</td></tr>;
                      })}
                      {filteredAlerts.length === 0 && <tr><td colSpan={6}>No results for the applied filters.</td></tr>}
                    </tbody>
                  </table>
                </div>
                <StateNotice title="Export unavailable" tone="warning">
                  <p>
                    This preview uses data returned by the API within the authorized scope.
                    The API does not yet provide an export that records filters, actor, and evidence;
                    no file will be generated without that control.
                  </p>
                  <button className="button" disabled type="button">Export · unavailable</button>
                </StateNotice>
              </section>
            )}

            {view === "admin" && (
              <section aria-labelledby="admin-title">
                <h2 id="admin-title">User and parameter administration</h2>
                <StateNotice title="Administration unavailable" tone="warning">
                  <p>
                    The current API does not expose operations to manage users, roles,
                    center assignments, or thresholds. Accounts and values will not be shown
                    as illustrative real configuration.
                  </p>
                  <p>
                    Permissions and request scope are validated by the server.
                    Contact the system administrator for access changes.
                  </p>
                </StateNotice>
              </section>
            )}
          </>
        )}
      </main>
    </div>
  );
}
