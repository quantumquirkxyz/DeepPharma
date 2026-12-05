"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { InventoryPanel } from "./InventoryPanel";
import { RunsPanel } from "./RunsPanel";
import { WorkspacePanel } from "./WorkspacePanels";
import { Empty, formatDate } from "./ui";

type Level = "CRITICO" | "MEDIO" | "OK" | "INDETERMINADO";
type AlertState =
  "NUEVA" | "RECONOCIDA" | "EN_REVISION" | "RESUELTA" | "DESCARTADA";
type View =
  | "seguimiento"
  | "configuracion"
  | "alertas"
  | "inventario"
  | "predicciones"
  | "datasets"
  | "corridas"
  | "reportes"
  | "usuarios"
  | "integraciones"
  | "drift";
type LoadState =
  | "loading"
  | "ready"
  | "empty"
  | "error"
  | "permission"
  | "stale";
type Alert = {
  id: number;
  inventario_id: number;
  prediccion_id: number;
  nivel: string;
  risk_level?: Level;
  estado: AlertState;
  creada_en: string;
  medicamento?: string | null;
  centro_salud?: string | null;
  probabilidad?: number | null;
  dias_cobertura?: number | null;
  risk_origin?: string | null;
  risk_result_state?: string | null;
  inventory_state?: string | null;
  vigencia?: string | null;
  limitaciones?: string[];
  accion_sugerida?: string | null;
};
type Revision = {
  id: number;
  alerta_id: number;
  estado_anterior: string;
  estado_nuevo: string;
  actor: string;
  observacion: string | null;
  fecha: string;
  traceId?: string | null;
};
type Dashboard = {
  estado: "DATOS" | "VACIO";
  criterio_prioridad: string;
  items: Alert[];
};
type RiskRun = {
  run_id: string;
  trace_id: string;
  origin: string;
  run_state: string;
  fecha_corte?: string | null;
  horizonte_dias: number;
  modelo_version: string;
  procesados: number;
  indeterminados: number;
  limitaciones: string[];
  resultados: Array<Record<string, unknown>>;
};
const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const nav: Array<{ id: View; label: string }> = [
  { id: "seguimiento", label: "Seguimiento" },
  { id: "configuracion", label: "Configurar CU03" },
  { id: "alertas", label: "Alertas" },
  { id: "inventario", label: "Inventario" },
  { id: "predicciones", label: "Predicciones" },
  { id: "datasets", label: "Datasets" },
  { id: "corridas", label: "Corridas/Modelos" },
  { id: "reportes", label: "Reportes" },
  { id: "usuarios", label: "Usuarios/roles" },
  { id: "integraciones", label: "Integraciones" },
  { id: "drift", label: "Drift/registry" },
];
const level = (alert: Alert) => (alert.risk_level ?? alert.nivel) as Level;
class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}
const errorMessage = (value: unknown) =>
  value instanceof Error ? value.message : "No se pudo completar la solicitud.";

export function PromotionDashboard() {
  const [token, setToken] = useState(() =>
    typeof window === "undefined"
      ? ""
      : window.sessionStorage.getItem("access_token") ?? "",
  );
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [authError, setAuthError] = useState("");
  const [view, setView] = useState<View>("seguimiento");
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [selected, setSelected] = useState<Alert | null>(null);
  const [history, setHistory] = useState<Revision[]>([]);
  const [filter, setFilter] = useState("TODAS");
  const [state, setState] = useState<LoadState>("loading");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [observation, setObservation] = useState("");
  const [transition, setTransition] = useState<AlertState | "">("");
  const [busy, setBusy] = useState(false);
  const [runBusy, setRunBusy] = useState(false);
  const [runResult, setRunResult] = useState<RiskRun | null>(null);
  const [runForm, setRunForm] = useState({
    centro_salud_id: "",
    medicamento_id: "",
    unidades_consumidas: "",
    dias_validos: "",
    ventana_dias: "30",
    horizonte_dias: "30",
    motivo: "",
    fallback_approved: false,
  });
  const request = useCallback(
    async <T,>(path: string, init?: RequestInit) => {
      const response = await fetch(`${apiUrl}${path}`, {
        ...init,
        cache: "no-store",
        headers: {
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
          ...(init?.headers ?? {}),
        },
      });
      if (!response.ok) {
        const body = (await response.json().catch(() => null)) as {
          message?: string;
          detail?: string;
          traceId?: string;
        } | null;
        throw new ApiError(
          [
            body?.message ?? body?.detail ?? `Error ${response.status}`,
            body?.traceId ? `traza ${body.traceId}` : "",
          ]
            .filter(Boolean)
            .join(" · "),
          response.status,
        );
      }
      return response.json() as Promise<T>;
    },
    [token],
  );
  const loadAlerts = useCallback(async () => {
    if (!token) return;
    setState("loading");
    setError("");
    try {
      const query =
        filter === "TODAS" ? "" : `?nivel=${encodeURIComponent(filter)}`;
      const data = await request<Dashboard>(`/api/v1/alerts/dashboard${query}`);
      setAlerts(data.items);
      const hasStale = data.items.some(
        (item) => item.vigencia === "DESACTUALIZADO" || item.inventory_state === "DESACTUALIZADO",
      );
      setState(data.estado === "VACIO" ? "empty" : hasStale ? "stale" : "ready");
    } catch (value) {
      setError(errorMessage(value));
      setState(value instanceof ApiError && [401, 403].includes(value.status) ? "permission" : "error");
    }
  }, [filter, request, token]);
  useEffect(() => {
    void Promise.resolve().then(() => loadAlerts());
  }, [loadAlerts]);
  const download = useCallback(
    async (path: string, filename: string) => {
      const response = await fetch(`${apiUrl}${path}`, {
        cache: "no-store",
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (!response.ok) {
        const body = (await response.json().catch(() => null)) as {
          message?: string;
          detail?: string;
        } | null;
        throw new Error(
          body?.message ?? body?.detail ?? `Error ${response.status}`,
        );
      }
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = filename;
      anchor.click();
      URL.revokeObjectURL(url);
    },
    [token],
  );
  async function login(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setAuthError("");
    try {
      const response = await fetch(`${apiUrl}/token`, {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: new URLSearchParams({ username, password }),
      });
      if (!response.ok) throw new Error("Credenciales inválidas.");
      const data = (await response.json()) as { access_token: string };
      window.sessionStorage.setItem("access_token", data.access_token);
      setToken(data.access_token);
    } catch (value) {
      setAuthError(errorMessage(value));
    }
  }
  function logout() {
    window.sessionStorage.removeItem("access_token");
    setToken("");
    setAlerts([]);
    setSelected(null);
  }
  async function openAlert(alert: Alert) {
    setSelected(alert);
    setObservation("");
    setTransition("");
    setHistory([]);
    try {
      const [detail, revisions] = await Promise.all([
        request<Alert>(`/api/v1/alerts/${alert.id}`),
        request<Revision[]>(`/api/v1/alerts/${alert.id}/history`),
      ]);
      setSelected(detail);
      setHistory(revisions);
    } catch (value) {
      setNotice(`Detalle no disponible: ${errorMessage(value)}`);
    }
  }
  async function updateAlert() {
    if (!selected || !transition || !observation.trim()) {
      setNotice(
        "Selecciona una transición y escribe una observación obligatoria.",
      );
      return;
    }
    setBusy(true);
    setNotice("");
    try {
      const updated = await request<Alert>(`/api/v1/alerts/${selected.id}`, {
        method: "PATCH",
        headers: {
          "Content-Type": "application/json",
          "X-Trace-Id": crypto.randomUUID(),
        },
        body: JSON.stringify({
          estado: transition,
          observacion: observation.trim(),
          correlation_id: `web-alert-${selected.id}-${Date.now()}`,
        }),
      });
      const revisions = await request<Revision[]>(
        `/api/v1/alerts/${selected.id}/history`,
      );
      setSelected(updated);
      setHistory(revisions);
      setAlerts((items) =>
        items.map((item) => (item.id === updated.id ? updated : item)),
      );
      setObservation("");
      setTransition("");
      setNotice(
        `Resultado registrado: ${updated.estado}. La transición quedó trazada.`,
      );
    } catch (value) {
      const prefix = value instanceof ApiError && value.status === 409
        ? `Conflicto: ${errorMessage(value)}. Actualiza el detalle y vuelve a confirmar.`
        : value instanceof ApiError && [401, 403].includes(value.status)
          ? "Sin permiso: tu sesión no puede confirmar esta transición."
          : `Error separado: ${errorMessage(value)}`;
      setNotice(prefix);
    } finally {
      setBusy(false);
    }
  }
  async function runRisk(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setRunBusy(true);
    setNotice("");
    try {
      const payload = {
        origin: "MANUAL",
        centro_salud_id: runForm.centro_salud_id ? Number(runForm.centro_salud_id) : undefined,
        medicamento_id: runForm.medicamento_id ? Number(runForm.medicamento_id) : undefined,
        unidades_consumidas: runForm.unidades_consumidas ? Number(runForm.unidades_consumidas) : undefined,
        dias_validos: runForm.dias_validos ? Number(runForm.dias_validos) : undefined,
        ventana_dias: Number(runForm.ventana_dias),
        horizonte_dias: Number(runForm.horizonte_dias),
        motivo: runForm.motivo.trim() || undefined,
        fallback_enabled: runForm.fallback_approved,
        fallback_approved: runForm.fallback_approved,
        model_available: true,
      };
      const result = await request<RiskRun>("/api/v1/risk/runs", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Trace-Id": crypto.randomUUID() },
        body: JSON.stringify(payload),
      });
      setRunResult(result);
      setNotice(`CU03 completado: ${result.run_state}. ${result.procesados} registros procesados.`);
      setView("seguimiento");
      await loadAlerts();
    } catch (value) {
      setNotice(`CU03 no aplicado: ${errorMessage(value)}`);
    } finally {
      setRunBusy(false);
    }
  }
  const activeAlerts = useMemo(
    () =>
      alerts.filter(
        (item) => !["RESUELTA", "DESCARTADA"].includes(item.estado),
      ),
    [alerts],
  );
  const critical = activeAlerts.filter(
    (item) => level(item) === "CRITICO",
  ).length;
  const transitions = selected
    ? ((
        {
          NUEVA: ["RECONOCIDA", "EN_REVISION", "DESCARTADA"],
          RECONOCIDA: ["EN_REVISION", "DESCARTADA"],
          EN_REVISION: ["RESUELTA", "DESCARTADA"],
        } as Record<string, AlertState[]>
      )[selected.estado] ?? [])
    : [];
  if (!token)
    return (
      <main className="auth-page">
        <div className="auth-card">
          <div className="brand">
            <span className="brand-mark">D</span>
            <strong>
              DeepPharma <span>/ Seguimiento</span>
            </strong>
          </div>
          <p className="eyebrow">Acceso operativo</p>
          <h1>Revisa señales antes de decidir.</h1>
          <p className="subtitle">
            Consulta alertas reales y documenta cada transición con una
            observación.
          </p>
          <form onSubmit={login}>
            <label>
              Usuario
              <input
                required
                value={username}
                onChange={(event) => setUsername(event.target.value)}
                autoComplete="username"
              />
            </label>
            <label>
              Contraseña
              <input
                required
                type="password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                autoComplete="current-password"
              />
            </label>
            <button className="primary-button full" type="submit">
              Iniciar sesión
            </button>
            {authError && (
              <p className="error-text" role="alert">
                {authError}
              </p>
            )}
          </form>
          <p className="demo-caption">
            Sin credenciales demo: la API debe autorizar la sesión.
          </p>
        </div>
      </main>
    );
  const title = nav.find((item) => item.id === view)?.label ?? "Seguimiento";
  return (
    <main className="app-shell">
      <header className="topbar">
        <button
          className="brand brand-button"
          onClick={() => setView("seguimiento")}
        >
          <span className="brand-mark">D</span>
          <strong>
            DeepPharma <span>/ Seguimiento</span>
          </strong>
        </button>
        <div className="topbar-actions">
          <span className="connection">
            <i className={state === "error" || state === "permission" ? "warn-dot" : "api-dot"} />
            {state === "error" ? "API con error" : state === "permission" ? "Permiso requerido" : state === "stale" ? "API con datos desactualizados" : "API conectada"}
          </span>
          <button className="avatar" onClick={logout} title="Cerrar sesión">
            MR
          </button>
        </div>
      </header>
      <div className="app-layout">
        <aside className="sidebar" aria-label="Navegación principal">
          <div className="workspace">
            <span className="workspace-icon">DS</span>
            <div>
              <strong>Data Science</strong>
              <small>Plataforma central</small>
            </div>
          </div>
          <nav>
            {nav.map((item) => (
              <button
                key={item.id}
                className={`nav-item ${view === item.id ? "active" : ""}`}
                aria-current={view === item.id ? "page" : undefined}
                onClick={() => setView(item.id)}
              >
                <span aria-hidden="true">
                  {item.id === "alertas" ? "!" : "◈"}
                </span>
                {item.label}
                {item.id === "alertas" && critical > 0 && <b>{critical}</b>}
              </button>
            ))}
          </nav>
          <div className="sidebar-footer">
            <span className={state === "error" || state === "permission" ? "warn-dot" : "api-dot"} />
            {state === "error" ? "Error de consulta" : state === "permission" ? "Permiso requerido" : state === "stale" ? "Datos desactualizados" : "Sesión compartida"}
            <small>{apiUrl.replace(/^https?:\/\//, "")}</small>
          </div>
        </aside>
        <section className="content">
          <div className="page-heading">
            <div>
              <p className="eyebrow">
                Operaciones clínicas <span>/</span> {title}
              </p>
              <h1>
                {view === "seguimiento" ? "Seguimiento de alertas" : title}
              </h1>
              <p className="subtitle">
                Prioridad CRITICO → MEDIO → OK. INDETERMINADO se muestra
                separado.
              </p>
            </div>
            <button
              className="secondary-button"
              onClick={() => void loadAlerts()}
              disabled={state === "loading"}
            >
              ↻ Actualizar
            </button>
          </div>
          {notice && (
            <div className="notice" role="status">
              <span>●</span>
              {notice}
              <button onClick={() => setNotice("")} aria-label="Cerrar aviso">
                ×
              </button>
            </div>
          )}
          {view === "configuracion" ? (
            <RiskConfiguration
              form={runForm}
              setForm={setRunForm}
              submit={runRisk}
              busy={runBusy}
              result={runResult}
            />
          ) : view === "seguimiento" || view === "alertas" ? (
            <AlertDashboard
              alerts={alerts}
              activeAlerts={activeAlerts}
              critical={critical}
              state={state}
              error={error}
              filter={filter}
              setFilter={setFilter}
              openAlert={openAlert}
              selected={selected}
              history={history}
              observation={observation}
              setObservation={setObservation}
              transition={transition}
              setTransition={setTransition}
              transitions={transitions}
              updateAlert={updateAlert}
              busy={busy}
              runResult={runResult}
              onConfigure={() => setView("configuracion")}
            />
          ) : view === "inventario" ? (
            <InventoryPanel token={token} />
          ) : view === "corridas" ? (
            <RunsPanel request={request} onNotice={setNotice} />
          ) : (
            <WorkspacePanel
              request={request}
              download={download}
              view={view}
              onNotice={setNotice}
            />
          )}
        </section>
      </div>
    </main>
  );
}

type DashboardProps = {
  alerts: Alert[];
  activeAlerts: Alert[];
  critical: number;
  state: LoadState;
  error: string;
  filter: string;
  setFilter: (value: string) => void;
  openAlert: (alert: Alert) => void;
  selected: Alert | null;
  history: Revision[];
  observation: string;
  setObservation: (value: string) => void;
  transition: AlertState | "";
  setTransition: (value: AlertState | "") => void;
  transitions: AlertState[];
  updateAlert: () => void;
  busy: boolean;
  runResult: RiskRun | null;
  onConfigure: () => void;
};
type RiskConfigurationProps = {
  form: {
    centro_salud_id: string;
    medicamento_id: string;
    unidades_consumidas: string;
    dias_validos: string;
    ventana_dias: string;
    horizonte_dias: string;
    motivo: string;
    fallback_approved: boolean;
  };
  setForm: React.Dispatch<React.SetStateAction<RiskConfigurationProps["form"]>>;
  submit: (event: React.FormEvent<HTMLFormElement>) => void;
  busy: boolean;
  result: RiskRun | null;
};
function RiskConfiguration({ form, setForm, submit, busy, result }: RiskConfigurationProps) {
  const update = (key: keyof RiskConfigurationProps["form"], value: string | boolean) =>
    setForm((current) => ({ ...current, [key]: value }));
  return (
    <div className="cu03-layout">
      <section className="panel cu03-intro">
        <p className="card-kicker">CU03 · configuración y ejecución</p>
        <h2>Calcula el riesgo operativo del ámbito autorizado</h2>
        <p>Los parámetros se envían al API real. Una corrida sin datos suficientes permanece como INDETERMINADO; no se completa con datos sintéticos.</p>
        <div className="stepper" aria-label="Progreso del flujo">
          <span className="current">1 <b>Configurar</b></span><span>→</span><span>2 <b>Resultados</b></span><span>→</span><span>3 <b>Revisar alertas</b></span>
        </div>
      </section>
      <form className="panel cu03-form" onSubmit={submit}>
        <div className="panel-heading"><div><h2>Parámetros de la corrida</h2><p>Los campos numéricos aceptan valores del contrato CU03.</p></div><span className="data-badge">API REAL</span></div>
        <div className="form-grid">
          <label>Centro de salud<input inputMode="numeric" value={form.centro_salud_id} onChange={(e) => update("centro_salud_id", e.target.value)} placeholder="Todos los autorizados" /></label>
          <label>Medicamento<input inputMode="numeric" value={form.medicamento_id} onChange={(e) => update("medicamento_id", e.target.value)} placeholder="Todos" /></label>
          <label>Unidades consumidas<input type="number" min="0" value={form.unidades_consumidas} onChange={(e) => update("unidades_consumidas", e.target.value)} placeholder="Opcional" /></label>
          <label>Días válidos<input type="number" min="1" max="365" value={form.dias_validos} onChange={(e) => update("dias_validos", e.target.value)} placeholder="Opcional" /></label>
          <label>Ventana (días)<input required type="number" min="1" max="365" value={form.ventana_dias} onChange={(e) => update("ventana_dias", e.target.value)} /></label>
          <label>Horizonte (días)<input required type="number" min="1" max="365" value={form.horizonte_dias} onChange={(e) => update("horizonte_dias", e.target.value)} /></label>
          <label className="wide-field">Motivo de ejecución<textarea rows={2} maxLength={500} value={form.motivo} onChange={(e) => update("motivo", e.target.value)} placeholder="Qué se quiere comprobar (opcional)" /></label>
          <label className="check-field"><input type="checkbox" checked={form.fallback_approved} onChange={(e) => update("fallback_approved", e.target.checked)} /> Autorizar fallback determinista si el modelo no está disponible</label>
          <button className="primary-button" disabled={busy} type="submit">{busy ? "Ejecutando CU03…" : "Ejecutar corrida"}</button>
        </div>
      </form>
      {result && <section className="panel run-result" aria-live="polite"><div><p className="card-kicker">Resultado más reciente</p><h2>{result.run_state} · {result.procesados} procesados</h2><p>Corrida <code>{result.run_id}</code> · horizonte {result.horizonte_dias} días · {result.indeterminados} indeterminados.</p></div><button className="secondary-button" onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}>Volver a configurar</button>{result.limitaciones.length > 0 && <ul>{result.limitaciones.map((item) => <li key={item}>{item}</li>)}</ul>}</section>}
    </div>
  );
}
function AlertDashboard(p: DashboardProps) {
  return (
    <>
      {p.runResult && (
        <section className="run-summary" aria-live="polite">
          <div>
            <p className="card-kicker">Resultado CU03 · API real</p>
            <strong>{p.runResult.run_state}</strong>
            <span>{p.runResult.procesados} procesados · {p.runResult.indeterminados} indeterminados · horizonte {p.runResult.horizonte_dias} días</span>
          </div>
          <button className="secondary-button" onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}>Ver arriba</button>
        </section>
      )}
      <div className="hero-grid">
        <div className="hero-card">
          <span className="card-kicker">
            Seguimiento-1/2 · bandeja priorizada
          </span>
          <h2>
            {p.critical
              ? `${p.critical} alertas CRITICO requieren atención`
              : "No hay alertas CRITICO activas"}
          </h2>
          <p>
            {p.critical
              ? "Abre el detalle, registra una observación y ejecuta una transición permitida."
              : "Vacío CRITICO confirmado por el endpoint de dashboard. No se inventan señales."}
          </p>
          <button className="secondary-button hero-action" onClick={p.onConfigure}>Configurar una corrida CU03</button>
        </div>
        <div className="signal-card">
          <span className="card-kicker">Estado de consulta</span>
          <strong>
            {p.state === "error"
              ? "Error separado"
              : p.state === "permission"
                ? "Permiso requerido"
                : p.state === "stale"
                  ? "Datos desactualizados"
                  : p.state === "empty"
                    ? "Resultado vacío"
                    : "Datos recibidos"}
          </strong>
          <p>
            {p.state === "error"
              ? p.error
              : p.state === "permission"
                ? "La sesión no tiene alcance para consultar este centro."
                : p.state === "stale"
                  ? "Hay resultados conservados de una corrida anterior. Ejecuta CU03 para actualizar."
                  : `${p.activeAlerts.length} alertas activas en el ámbito autorizado.`}
          </p>
          <span className="signal-line" />
        </div>
      </div>
      <div className="metrics">
        <Metric
          label="CRITICO activo"
          value={String(p.critical)}
          tone="danger"
          note="sin cerrar"
        />
        <Metric
          label="Alertas visibles"
          value={String(p.alerts.length)}
          tone="neutral"
          note="filtro aplicado"
        />
        <Metric
          label="Acción MEDIO"
          value={
            p.alerts.some((item) => level(item) === "MEDIO") ? "Requerida" : "—"
          }
          tone="warn"
          note="observación + transición"
        />
        <Metric
          label="Trazabilidad"
          value="API"
          tone="good"
          note="historial por alerta"
        />
      </div>
      <div className="filter-row">
        <label>
          Nivel
          <select
            value={p.filter}
            onChange={(event) => p.setFilter(event.target.value)}
          >
            <option value="TODAS">Todos los niveles</option>
            <option value="CRITICO">CRITICO</option>
            <option value="MEDIO">MEDIO</option>
            <option value="OK">OK</option>
            <option value="INDETERMINADO">INDETERMINADO</option>
          </select>
        </label>
        <span className="data-badge">API REAL · filtros server-side</span>
      </div>
      {p.state === "error" || p.state === "permission" ? (
        <div className="error-card" role="alert">
          <strong>{p.state === "permission" ? "No tienes permiso para este ámbito" : "No se pudo consultar el dashboard"}</strong>
          <p>{p.state === "permission" ? "Solicita inventory:read o revisa el centro autorizado." : p.error}</p>
          <small>Contrato: GET /api/v1/alerts/dashboard.</small>
        </div>
      ) : (
        <section className="panel">
          <div className="panel-heading">
            <div>
              <h2>Dashboard de alertas</h2>
              <p>Datos ordenados por prioridad del backend.</p>
            </div>
          </div>
          {p.state === "empty" ? (
            <Empty
              text={
                p.filter === "CRITICO"
                  ? "Vacío CRITICO: no existen alertas para este filtro."
                  : "No hay alertas para los filtros seleccionados."
              }
            />
          ) : (
            <div className="alert-list">
              {p.alerts.map((alert) => (
                <AlertRow
                  key={alert.id}
                  alert={alert}
                  openAlert={p.openAlert}
                />
              ))}
            </div>
          )}
        </section>
      )}
      {p.selected && <AlertDetail {...p} />}
    </>
  );
}
function AlertRow({
  alert,
  openAlert,
}: {
  alert: Alert;
  openAlert: (alert: Alert) => void;
}) {
  const current = level(alert);
  return (
    <article className="alert-row">
      <span className={`severity ${current.toLowerCase()}`}>
        {current === "CRITICO" ? "!" : "•"}
      </span>
      <div>
        <strong>
          {alert.medicamento ?? `Inventario ${alert.inventario_id}`}
        </strong>
        <small>
          {alert.centro_salud ?? "Centro no informado"} · {alert.estado} ·{" "}
          {formatDate(alert.creada_en)}
        </small>
      </div>
      <span className={`level ${current.toLowerCase()}`}>{current}</span>
      <button className="small-button" onClick={() => openAlert(alert)}>
        Revisar
      </button>
    </article>
  );
}
function AlertDetail(p: DashboardProps) {
  const alert = p.selected;
  if (!alert) return null;
  const current = level(alert);
  return (
    <section className="detail-card" aria-labelledby="alert-detail-title">
      <div className="detail-header">
        <div>
          <p className="card-kicker">Detalle trazable · alerta #{alert.id}</p>
          <h2 id="alert-detail-title">
            {alert.medicamento ?? `Inventario ${alert.inventario_id}`}
          </h2>
          <p>
            {alert.centro_salud ?? "Centro no informado"} · creada{" "}
            {formatDate(alert.creada_en)}
          </p>
        </div>
        <span className={`level ${current.toLowerCase()}`}>{current}</span>
      </div>
      {(alert.vigencia === "DESACTUALIZADO" || alert.inventory_state === "DESACTUALIZADO") && (
        <div className="stale-banner" role="status">Este resultado está desactualizado. Confirma el contexto antes de ejecutar una acción.</div>
      )}
      <div className="detail-grid">
        <div>
          <span>Estado actual</span>
          <strong>{alert.estado}</strong>
        </div>
        <div>
          <span>Probabilidad</span>
          <strong>
            {alert.probabilidad == null
              ? "No disponible"
              : `${(alert.probabilidad * 100).toFixed(1)}%`}
          </strong>
        </div>
        <div>
          <span>Cobertura</span>
          <strong>
            {alert.dias_cobertura == null
              ? "No disponible"
              : `${alert.dias_cobertura} días`}
          </strong>
        </div>
        <div>
          <span>Origen / resultado</span>
          <strong>
            {alert.risk_origin ?? "No informado"} ·{" "}
            {alert.risk_result_state ?? "No informado"}
          </strong>
        </div>
      </div>
      <div className="inline-notice">
        <strong>Acción sugerida:</strong>{" "}
        {alert.accion_sugerida ?? "No hay acción sugerida en el contrato."}
      </div>
      <div className="review-box">
        <span className="card-kicker">Revisión y transición</span>
        <h3>Documenta antes de cambiar el estado</h3>
        <label>
          Observación obligatoria
          <textarea
            value={p.observation}
            onChange={(event) => p.setObservation(event.target.value)}
            rows={3}
            placeholder="Qué se verificó y por qué corresponde la transición…"
          />
        </label>
        <div className="button-row">
          <label className="transition-field">
            Transición permitida
            <select
              aria-label="Transición permitida"
              value={p.transition}
              onChange={(event) =>
                p.setTransition(event.target.value as AlertState | "")
              }
              disabled={p.busy}
            >
              <option value="">Seleccionar transición</option>
              {p.transitions.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </label>
          <button
            className="primary-button"
            onClick={p.updateAlert}
            disabled={p.busy}
          >
            {p.busy ? "Guardando…" : "Registrar transición"}
          </button>
        </div>
      </div>
      <div className="timeline">
        <h3>Trazabilidad</h3>
        {p.history.length ? (
          p.history.map((item) => (
            <div className="timeline-row" key={item.id}>
              <span className="timeline-dot good" />
              <time>{formatDate(item.fecha)}</time>
              <div>
                <strong>
                  {item.estado_anterior} → {item.estado_nuevo}
                </strong>
                <small>
                  {item.actor} · {item.observacion ?? "Sin observación"}
                  {item.traceId ? ` · traza ${item.traceId}` : ""}
                </small>
              </div>
            </div>
          ))
        ) : (
          <p className="muted">Sin revisiones registradas para esta alerta.</p>
        )}
      </div>
    </section>
  );
}
function Metric({
  label,
  value,
  tone,
  note,
}: {
  label: string;
  value: string;
  tone: string;
  note: string;
}) {
  return (
    <article className={`metric ${tone}`}>
      <span>{label}</span>
      <strong>{value}</strong>
      <small>{note}</small>
    </article>
  );
}
