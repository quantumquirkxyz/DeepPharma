"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Card } from "./PresentationPrimitives";
import { AuthPanel } from "../features/auth/AuthPanel";
import { CatalogFilterBar } from "../features/catalog/CatalogFilterBar";
import { InventoryFeature } from "../features/inventory/InventoryFeature";
import { RiskAlertsFeature } from "../features/risk-alerts/RiskAlertsFeature";
import { label } from "../features/shared/labels";
import type {
  AlertItem,
  AlertState,
  DashboardFilters,
  InventoryHistoryItem,
  InventoryItem,
  PredictionItem,
  RequestError,
  Revision,
  CatalogItem,
} from "../features/shared/types";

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
    typeof error === "object" &&
    error !== null &&
    "name" in error &&
    error.name === "AbortError"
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
  const [selectedInventoryId, setSelectedInventoryId] = useState<number | null>(
    null,
  );
  const [selectedAlertId, setSelectedAlertId] = useState<number | null>(null);
  const [selectedAlertSnapshot, setSelectedAlertSnapshot] =
    useState<AlertItem | null>(null);
  const [history, setHistory] = useState<InventoryHistoryItem[]>([]);
  const [alertHistory, setAlertHistory] = useState<Revision[]>([]);
  const [historyState, setHistoryState] = useState<
    "idle" | "loading" | "ready" | "error"
  >("idle");
  const [alertHistoryState, setAlertHistoryState] = useState<
    "idle" | "loading" | "ready" | "error"
  >("idle");
  const [reviewState, setReviewState] = useState<AlertState>("RECONOCIDA");
  const [reviewNote, setReviewNote] = useState("");
  const [reviewMessage, setReviewMessage] = useState("");
  const [reviewConfirmation, setReviewConfirmation] = useState<Revision | null>(
    null,
  );
  const [exportMessage, setExportMessage] = useState("");
  const dashboardAbortController = useRef<AbortController | null>(null);
  const historyAbortController = useRef<AbortController | null>(null);
  const alertHistoryAbortController = useRef<AbortController | null>(null);

  const headers = useMemo(
    () => ({ Authorization: `Bearer ${token}` }),
    [token],
  );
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
    ? (validTransitions[selectedAlert.estado] ?? [])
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
      const [inventory, medicine, center, alert, prediction] =
        await Promise.all([
          fetch(
            `${apiUrl}/api/v1/inventory${new URLSearchParams({
              ...(appliedFilters.medicineId
                ? { medicamento_id: appliedFilters.medicineId }
                : {}),
              ...(appliedFilters.centerId
                ? { centro_salud_id: appliedFilters.centerId }
                : {}),
              ...(appliedFilters.period
                ? { periodo: appliedFilters.period }
                : {}),
              ...(appliedFilters.date ? { fecha: appliedFilters.date } : {}),
              ...(appliedFilters.inventoryState
                ? { estado: appliedFilters.inventoryState }
                : {}),
            })}`,
            { headers, signal: controller.signal },
          ).then(readResponse<InventoryItem[]>),
          fetch(`${apiUrl}/api/v1/catalog/medicamentos`, {
            headers,
            signal: controller.signal,
          }).then(readResponse<CatalogItem[]>),
          fetch(`${apiUrl}/api/v1/catalog/centros-salud`, {
            headers,
            signal: controller.signal,
          }).then(readResponse<CatalogItem[]>),
          fetch(`${apiUrl}/api/v1/alerts`, {
            headers,
            signal: controller.signal,
          }).then(readResponse<AlertItem[]>),
          fetch(`${apiUrl}/api/v1/predictions`, {
            headers,
            signal: controller.signal,
          }).then(readResponse<PredictionItem[]>),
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
  }, [appliedFilters]);

  useEffect(
    () => () => {
      dashboardAbortController.current?.abort();
      historyAbortController.current?.abort();
      alertHistoryAbortController.current?.abort();
    },
    [],
  );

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
        await fetch(
          `${apiUrl}/api/v1/inventory?${new URLSearchParams({
            medicamento_id: medicamentoId,
            centro_salud_id: centroSaludId,
          })}`,
          { headers },
        ),
      );
      const selectedInventory = currentInventory[0];
      await readResponse(
        await fetch(`${apiUrl}/api/v1/inventory`, {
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
        }),
      );
      setStockActual("");
      setFormMessage("Actualización registrada; se conserva su procedencia.");
      await readResponse(
        await fetch(`${apiUrl}/api/v1/risk/evaluate`, {
          method: "POST",
          headers,
        }),
      );
      await loadDashboard();
    } catch (error) {
      const requestError = error as RequestError;
      if (requestError.status === 409) {
        await loadDashboard();
        setFormMessage(
          "El inventario cambió antes de guardar. Se recargó la versión actual; revise el stock e inténtelo de nuevo.",
        );
      } else {
        setFormMessage(
          `No se pudo completar la actualización: ${requestError.message}`,
        );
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
      setHistory(
        await readResponse(
          await fetch(`${apiUrl}/api/v1/inventory/${inventoryId}/history`, {
            headers,
            signal: controller.signal,
          }),
        ),
      );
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

  async function loadAlertHistory(alertId: number, snapshot?: AlertItem) {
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
      setAlertHistory(
        await readResponse(
          await fetch(`${apiUrl}/api/v1/alerts/${alertId}/history`, {
            headers,
            signal: controller.signal,
          }),
        ),
      );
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
      const updatedAlert = await readResponse<AlertItem>(
        await fetch(`${apiUrl}/api/v1/alerts/${selectedAlertId}`, {
          method: "PATCH",
          headers: { ...headers, "Content-Type": "application/json" },
          body: JSON.stringify({
            estado: reviewState,
            observacion: reviewNote,
            correlation_id: correlationId,
          }),
        }),
      );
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
      setReviewMessage(
        `La transición no se registró: ${(error as RequestError).message}`,
      );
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
        <AuthPanel
          username={username}
          password={password}
          authMessage={authMessage}
          onUsernameChange={setUsername}
          onPasswordChange={setPassword}
          onSubmit={login}
        />
      </Card>
    );
  }

  if (state === "loading") {
    return (
      <>
        <CatalogFilterBar
          filters={draftFilters}
          medicines={medicamentos}
          centers={centros}
          onChange={updateFilter}
          onSubmit={submitFilters}
          onClear={clearFilters}
        />
        <p className="state-panel" role="status" aria-live="polite">
          Consultando inventario, riesgo y alertas…
        </p>
      </>
    );
  }

  if (state === "error") {
    return (
      <>
        <CatalogFilterBar
          filters={draftFilters}
          medicines={medicamentos}
          centers={centros}
          onChange={updateFilter}
          onSubmit={submitFilters}
          onClear={clearFilters}
        />
        <section
          className="state-panel error-state"
          role="alert"
          aria-labelledby="load-error-title"
        >
          <h3 id="load-error-title">No se pudo consultar la información</h3>
          <p>
            {requestError?.message ?? "El servicio no respondió."} La lista no
            se presenta como válida; los filtros se conservan.
          </p>
          {requestError?.traceId && (
            <small>Traza: {requestError.traceId}</small>
          )}
          <button type="button" onClick={() => void loadDashboard()}>
            Reintentar consulta
          </button>
        </section>
      </>
    );
  }

  return (
    <>
      <section
        className="summary-grid"
        aria-label="Resumen del ámbito autorizado"
      >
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
          <strong>
            {items.filter((item) => item.estado === "DESACTUALIZADO").length}
          </strong>
          <span>No se presenta como vigente</span>
        </article>
      </section>
      <section className="state-legend" aria-labelledby="state-title">
        <div>
          <h3 id="state-title">Lectura transparente</h3>
          <p>
            La prioridad ayuda a revisar; no es una regla institucional
            aprobada, una orden de compra ni una decisión clínica.
          </p>
        </div>
        <ul>
          <li>
            <strong>Origen:</strong> Modelo ML y baseline determinista se
            muestran por separado.
          </li>
          <li>
            <strong>Vigencia:</strong> Desactualizado no se presenta como
            actual.
          </li>
          <li>
            <strong>Datos:</strong> Indeterminado no se convierte en OK.
          </li>
        </ul>
      </section>
      <CatalogFilterBar
        filters={draftFilters}
        medicines={medicamentos}
        centers={centros}
        onChange={updateFilter}
        onSubmit={submitFilters}
        onClear={clearFilters}
      />
      <p className="applied-filter-summary">
        Consulta aplicada:{" "}
        {appliedFilters.centerId
          ? centros.find(
              (center) => String(center.id) === appliedFilters.centerId,
            )?.nombre
          : "Todos los centros"}
        {" · "}
        {appliedFilters.level
          ? label(appliedFilters.level)
          : "Todos los niveles"}
      </p>
      <RiskAlertsFeature
        visibleAlerts={visibleAlerts}
        visiblePredictions={visiblePredictions}
        medicines={medicamentos}
        centers={centros}
        inventoryById={inventoryById}
        predictionById={predictionById}
        appliedFilters={appliedFilters}
        riskCounts={riskCounts}
        hasMediumAlerts={hasMediumAlerts}
        hasStaleInventory={items.some(
          (item) => item.estado === "DESACTUALIZADO",
        )}
        selectedAlertId={selectedAlertId}
        selectedAlert={selectedAlert}
        selectedPrediction={selectedPrediction}
        selectedInventory={selectedInventory}
        availableTransitions={availableTransitions}
        alertHistory={alertHistory}
        alertHistoryState={alertHistoryState}
        reviewState={reviewState}
        reviewNote={reviewNote}
        reviewMessage={reviewMessage}
        reviewConfirmation={reviewConfirmation}
        exportMessage={exportMessage}
        onQueryMediumAlerts={queryMediumAlerts}
        onLoadAlertHistory={loadAlertHistory}
        onCloseAlert={() => {
          setSelectedAlertId(null);
          setSelectedAlertSnapshot(null);
        }}
        onReviewStateChange={setReviewState}
        onReviewNoteChange={setReviewNote}
        onSubmitReview={submitReview}
        onExportAlerts={exportAlerts}
      />
      <InventoryFeature
        items={items}
        medicines={medicamentos}
        centers={centros}
        medicamentoId={medicamentoId}
        centroSaludId={centroSaludId}
        stockActual={stockActual}
        formMessage={formMessage}
        selectedInventoryId={selectedInventoryId}
        history={history}
        historyState={historyState}
        onMedicineChange={setMedicamentoId}
        onCenterChange={setCentroSaludId}
        onStockChange={setStockActual}
        onSubmitUpdate={submitUpdate}
        onLoadHistory={loadHistory}
      />
    </>
  );
}
