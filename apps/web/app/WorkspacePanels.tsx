"use client";

import { useCallback, useEffect, useState } from "react";

type LoadState = "loading" | "ready" | "empty" | "error";
type Request = <T>(path: string, init?: RequestInit) => Promise<T>;
type Props = {
  request: Request;
  download: (path: string, filename: string) => Promise<void>;
  view: string;
  onNotice: (message: string) => void;
};
type RecordValue = Record<string, unknown>;

const labels: Record<string, string> = {
  predicciones: "Predicciones",
  datasets: "Datasets",
  reportes: "Reportes y exportación",
  usuarios: "Usuarios y roles",
  integraciones: "Integraciones",
  drift: "Drift / Model registry",
};
const errorText = (value: unknown) =>
  value instanceof Error ? value.message : "No se pudo completar la solicitud.";
const rowsOf = (value: unknown): RecordValue[] => {
  if (Array.isArray(value))
    return value.filter(
      (item): item is RecordValue => typeof item === "object" && item !== null,
    );
  if (typeof value !== "object" || value === null) return [];
  const object = value as RecordValue;
  const items = object.items ?? (object.data as RecordValue | undefined)?.items;
  return Array.isArray(items)
    ? items.filter(
        (item): item is RecordValue =>
          typeof item === "object" && item !== null,
      )
    : [];
};

export function WorkspacePanel({ request, download, view, onNotice }: Props) {
  if (view === "datasets")
    return <DatasetsPanel request={request} onNotice={onNotice} />;
  if (view === "reportes")
    return (
      <ReportsPanel request={request} download={download} onNotice={onNotice} />
    );
  if (view === "usuarios") return <AdminPanel request={request} />;
  if (view === "integraciones") return <IntegrationsPanel request={request} />;
  if (view === "drift")
    return (
      <UnavailablePanel
        title={labels[view]}
        detail="La API no publica endpoints de drift ni de model registry en este contrato."
      />
    );
  return (
    <DataListPanel
      request={request}
      path="/api/v1/predictions/query"
      title={labels[view] ?? view}
    />
  );
}

function State({
  state,
  title,
  error,
  children,
}: {
  state: LoadState;
  title: string;
  error?: string;
  children?: React.ReactNode;
}) {
  if (state === "loading")
    return (
      <div className="state-card">
        <span className="placeholder-icon">◌</span>
        <h2>Consultando {title}</h2>
        <p>Se muestra únicamente información devuelta por la API.</p>
      </div>
    );
  if (state === "error")
    return (
      <div className="error-card" role="alert">
        <strong>No se pudo consultar {title}</strong>
        <p>{error}</p>
      </div>
    );
  if (state === "empty")
    return (
      <div className="state-card">
        <span className="placeholder-icon">◇</span>
        <h2>Sin datos disponibles</h2>
        <p>La API no devolvió registros para esta vista.</p>
        <span className="data-badge">VACIO · API REAL</span>
      </div>
    );
  return <>{children}</>;
}

function DataListPanel({
  request,
  path,
  title,
}: {
  request: Request;
  path: string;
  title: string;
}) {
  const [state, setState] = useState<LoadState>("loading");
  const [rows, setRows] = useState<RecordValue[]>([]);
  const [error, setError] = useState("");
  const load = useCallback(async () => {
    setState("loading");
    try {
      const data = await request<unknown>(path);
      const next = rowsOf(data);
      setRows(next);
      setState(next.length ? "ready" : "empty");
    } catch (value) {
      setError(errorText(value));
      setState("error");
    }
  }, [path, request]);
  useEffect(() => {
    const timer = window.setTimeout(() => void load(), 0);
    return () => window.clearTimeout(timer);
  }, [load]);
  return (
    <State state={state} title={title} error={error}>
      <Rows title={title} rows={rows} onRefresh={load} />
    </State>
  );
}

function Rows({
  title,
  rows,
  onRefresh,
}: {
  title: string;
  rows: RecordValue[];
  onRefresh: () => void;
}) {
  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <h2>{title}</h2>
          <p>{rows.length} registros devueltos por API.</p>
        </div>
        <button className="secondary-button" onClick={onRefresh}>
          ↻ Actualizar
        </button>
      </div>
      <div className="simple-list">
        {rows.map((row, index) => (
          <div
            className="simple-row"
            key={String(row.id ?? row.run_id ?? index)}
          >
            <div>
              <strong>
                {String(
                  row.id ??
                    row.run_id ??
                    row.datasetId ??
                    `Registro ${index + 1}`,
                )}
              </strong>
              <small>{JSON.stringify(row)}</small>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}

function DatasetsPanel({
  request,
  onNotice,
}: {
  request: Request;
  onNotice: (message: string) => void;
}) {
  const [rows, setRows] = useState<RecordValue[]>([]);
  const [state, setState] = useState<LoadState>("loading");
  const [error, setError] = useState("");
  const [version, setVersion] = useState("");
  const [source, setSource] = useState("");
  const [records, setRecords] = useState("[]");
  const [busy, setBusy] = useState(false);
  const load = useCallback(async () => {
    setState("loading");
    try {
      const data = await request<unknown>("/api/v1/datasets");
      const next = rowsOf(data);
      setRows(next);
      setState(next.length ? "ready" : "empty");
    } catch (value) {
      setError(errorText(value));
      setState("error");
    }
  }, [request]);
  useEffect(() => {
    const timer = window.setTimeout(() => void load(), 0);
    return () => window.clearTimeout(timer);
  }, [load]);
  async function validate(event: React.FormEvent) {
    event.preventDefault();
    setBusy(true);
    try {
      const parsed = JSON.parse(records);
      if (!Array.isArray(parsed))
        throw new Error("Registros debe ser un arreglo JSON.");
      const result = await request<RecordValue>("/api/v1/datasets/validate", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Trace-Id": crypto.randomUUID(),
          "Idempotency-Key": `web-dataset-${crypto.randomUUID()}`,
        },
        body: JSON.stringify({ version, fuente: source, registros: parsed }),
      });
      onNotice(`Validación ${String(result.estado ?? "recibida")}.`);
      await load();
    } catch (value) {
      onNotice(`Validación no aplicada: ${errorText(value)}`);
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      <State state={state} title="datasets" error={error}>
        <Rows title="Datasets registrados" rows={rows} onRefresh={load} />
      </State>
      <section className="panel">
        <div className="panel-heading">
          <div>
            <h2>Validar dataset</h2>
            <p>La API valida esquema, referencias, duplicados y alcance.</p>
          </div>
        </div>
        <form className="dataset-form" onSubmit={validate}>
          <label>
            Versión
            <input
              required
              value={version}
              onChange={(event) => setVersion(event.target.value)}
            />
          </label>
          <label>
            Fuente
            <input
              required
              value={source}
              onChange={(event) => setSource(event.target.value)}
            />
          </label>
          <label>
            Registros JSON
            <textarea
              required
              rows={6}
              value={records}
              onChange={(event) => setRecords(event.target.value)}
            />
          </label>
          <button className="primary-button" disabled={busy}>
            {busy ? "Validando…" : "Validar dataset"}
          </button>
        </form>
      </section>
    </>
  );
}

function ReportsPanel({
  request,
  download,
  onNotice,
}: {
  request: Request;
  download: (path: string, filename: string) => Promise<void>;
  onNotice: (message: string) => void;
}) {
  const [kind, setKind] = useState("alerts");
  const exportReport = async (format: "csv" | "json") => {
    try {
      await download(
        `/api/v1/reports/${kind}/export?format=${format}`,
        `${kind}.${format}`,
      );
      onNotice(`Exportación ${format.toUpperCase()} preparada.`);
    } catch (value) {
      onNotice(`Exportación no disponible: ${errorText(value)}`);
    }
  };
  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <h2>Reportes y exportación</h2>
          <p>Consulta y descarga las proyecciones publicadas por la API.</p>
        </div>
      </div>
      <div className="report-actions">
        <label>
          Reporte
          <select
            value={kind}
            onChange={(event) => setKind(event.target.value)}
          >
            <option value="alerts">Alertas</option>
            <option value="predictions">Predicciones</option>
          </select>
        </label>
        <button
          className="secondary-button"
          onClick={() => void exportReport("csv")}
        >
          Exportar CSV
        </button>
        <button
          className="secondary-button"
          onClick={() => void exportReport("json")}
        >
          Exportar JSON
        </button>
      </div>
      <DataListPanel
        request={request}
        path={`/api/v1/reports/${kind}`}
        title={`Reporte de ${kind}`}
      />
    </section>
  );
}

function AdminPanel({ request }: { request: Request }) {
  const [users, setUsers] = useState<RecordValue[]>([]);
  const [roles, setRoles] = useState<RecordValue[]>([]);
  const [state, setState] = useState<LoadState>("loading");
  const [error, setError] = useState("");
  useEffect(() => {
    void Promise.all([
      request<unknown>("/api/v1/admin/users"),
      request<unknown>("/api/v1/admin/roles"),
    ])
      .then(([userData, roleData]) => {
        setUsers(rowsOf(userData));
        setRoles(rowsOf(roleData));
        setState("ready");
      })
      .catch((value) => {
        setError(errorText(value));
        setState("error");
      });
  }, [request]);
  return (
    <State state={state} title="usuarios y roles" error={error}>
      <div className="two-column">
        <Rows title="Usuarios" rows={users} onRefresh={() => undefined} />
        <Rows
          title="Roles y permisos"
          rows={roles}
          onRefresh={() => undefined}
        />
      </div>
    </State>
  );
}

function IntegrationsPanel({ request }: { request: Request }) {
  const [name, setName] = useState("");
  const [state, setState] = useState<LoadState>("empty");
  const [config, setConfig] = useState<RecordValue | null>(null);
  const [error, setError] = useState("");
  async function lookup(event: React.FormEvent) {
    event.preventDefault();
    setState("loading");
    setError("");
    try {
      setConfig(
        await request<RecordValue>(
          `/api/v1/integrations/${encodeURIComponent(name.trim())}/public`,
        ),
      );
      setState("ready");
    } catch (value) {
      setError(errorText(value));
      setState("error");
    }
  }
  return (
    <>
      <State state={state} title="integraciones" error={error}>
        {state === "empty" ? (
          <section className="state-card">
            <span className="placeholder-icon">◇</span>
            <h2>Sin integración seleccionada</h2>
            <p>
              El contrato solo expone la configuración pública por nombre. No se
              inventa un catálogo.
            </p>
          </section>
        ) : (
          <section className="panel">
            <h2>Configuración pública</h2>
            <pre className="json-view">{JSON.stringify(config, null, 2)}</pre>
          </section>
        )}
      </State>
      <form className="lookup-form" onSubmit={lookup}>
        <label>
          Nombre de integración
          <input
            required
            value={name}
            onChange={(event) => setName(event.target.value)}
            placeholder="Nombre configurado por la API"
          />
        </label>
        <button className="primary-button">Consultar</button>
      </form>
    </>
  );
}

function UnavailablePanel({
  title,
  detail,
}: {
  title: string;
  detail: string;
}) {
  return (
    <section className="state-card">
      <span className="placeholder-icon">—</span>
      <p className="eyebrow">Estado no disponible</p>
      <h2>{title}</h2>
      <p>{detail}</p>
      <span className="data-badge">SIN ENDPOINT PUBLICADO</span>
    </section>
  );
}
