"use client";

import { useCallback, useEffect, useState } from "react";
import { formatDate } from "./ui";

type Run = {
  run_id: string;
  trace_id?: string | null;
  model_version: string;
  dataset_version: string;
  status: string;
  origin?: string | null;
  actor?: string | null;
  reason?: string | null;
  result?: {
    metrics?: Record<string, number>;
    validation_errors?: string[];
  } | null;
  created_at?: string | null;
  updated_at?: string | null;
};

type Props = {
  request: <T>(path: string, init?: RequestInit) => Promise<T>;
  onNotice: (message: string) => void;
};
export function RunsPanel({ request, onNotice }: Props) {
  const [runs, setRuns] = useState<Run[]>([]);
  const [state, setState] = useState<"loading" | "ready" | "empty" | "error">(
    "loading",
  );
  const [error, setError] = useState("");
  const [busy, setBusy] = useState("");

  const load = useCallback(async () => {
    setState("loading");
    setError("");
    try {
      const data = await request<Run[]>("/api/v1/promotions/runs");
      setRuns(data);
      setState(data.length ? "ready" : "empty");
    } catch (value) {
      setError(
        value instanceof Error
          ? value.message
          : "No se pudieron consultar las corridas.",
      );
      setState("error");
    }
  }, [request]);

  useEffect(() => {
    const timer = window.setTimeout(() => void load(), 0);
    return () => window.clearTimeout(timer);
  }, [load]);

  async function action(
    run: Run,
    operation: "approve" | "publish" | "promote" | "rollback",
  ) {
    const reason = window.prompt("Motivo obligatorio para esta acción:");
    if (!reason?.trim()) return;
    setBusy(`${operation}:${run.run_id}`);
    try {
      const payload =
        operation === "approve"
          ? { approved: true, reason: reason.trim() }
          : { reason: reason.trim() };
      const updated = await request<Run>(
        `/api/v1/promotions/runs/${encodeURIComponent(run.run_id)}/${operation}`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Idempotency-Key": `web-${operation}-${run.run_id}-${crypto.randomUUID()}`,
          },
          body: JSON.stringify(payload),
        },
      );
      setRuns((current) =>
        current.map((item) =>
          item.run_id === updated.run_id ? updated : item,
        ),
      );
      onNotice(`Corrida ${updated.run_id}: ${updated.status}.`);
    } catch (value) {
      onNotice(
        `Acción no aplicada: ${value instanceof Error ? value.message : "error de API"}`,
      );
    } finally {
      setBusy("");
    }
  }

  if (state === "loading")
    return (
      <div className="state-card">
        <span className="placeholder-icon">◌</span>
        <h2>Consultando corridas</h2>
        <p>Se consulta GET /api/v1/promotions/runs.</p>
      </div>
    );
  if (state === "error")
    return (
      <div className="error-card" role="alert">
        <strong>No se pudieron consultar Corridas/Modelos</strong>
        <p>{error}</p>
        <small>Contrato: GET /api/v1/promotions/runs.</small>
      </div>
    );
  if (state === "empty")
    return (
      <div className="state-card">
        <span className="placeholder-icon">◇</span>
        <h2>Sin corridas autorizadas</h2>
        <p>La API no devolvió corridas para el ámbito de la sesión.</p>
        <span className="data-badge">VACIO · API REAL</span>
      </div>
    );

  return (
    <section className="panel" aria-labelledby="runs-title">
      <div className="panel-heading">
        <div>
          <h2 id="runs-title">Corridas de promoción</h2>
          <p>Modelos y datasets con decisión trazable.</p>
        </div>
        <button className="secondary-button" onClick={() => void load()}>
          ↻ Actualizar
        </button>
      </div>
      <div className="table-wrap">
        <table>
          <caption className="sr-only">
            Corridas y acciones de promoción
          </caption>
          <thead>
            <tr>
              <th>Corrida</th>
              <th>Modelo / dataset</th>
              <th>Estado</th>
              <th>Creada</th>
              <th>Acciones</th>
            </tr>
          </thead>
          <tbody>
            {runs.map((run) => (
              <tr key={run.run_id}>
                <td>
                  <strong>{run.run_id}</strong>
                  <small>{run.actor ?? "Actor no informado"}</small>
                </td>
                <td>
                  {run.model_version}
                  <small>{run.dataset_version}</small>
                </td>
                <td>
                  <span className={`status-chip ${run.status.toLowerCase()}`}>
                    {run.status}
                  </span>
                  {run.reason && <small>{run.reason}</small>}
                </td>
                <td>{formatDate(run.created_at)}</td>
                <td>
                  <div className="action-group">
                    {run.status === "PENDIENTE_REVISION" && (
                      <button
                        className="small-button"
                        disabled={busy !== ""}
                        onClick={() => void action(run, "approve")}
                      >
                        Aprobar
                      </button>
                    )}
                    {run.status === "APROBADO" && (
                      <>
                        <button
                          className="small-button"
                          disabled={busy !== ""}
                          onClick={() => void action(run, "publish")}
                        >
                          Publicar
                        </button>
                        <button
                          className="small-button"
                          disabled={busy !== ""}
                          onClick={() => void action(run, "promote")}
                        >
                          Promover
                        </button>
                      </>
                    )}
                    {["APROBADO", "PROMOVIDO"].includes(run.status) && (
                      <button
                        className="small-button danger-button"
                        disabled={busy !== ""}
                        onClick={() => void action(run, "rollback")}
                      >
                        Rollback
                      </button>
                    )}{" "}
                    {!["PENDIENTE_REVISION", "APROBADO", "PROMOVIDO"].includes(
                      run.status,
                    ) && <span className="muted">Sin acciones</span>}
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
