import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { PromotionDashboard } from "../app/PromotionDashboard";

const alert = {
  id: 7,
  inventario_id: 12,
  prediccion_id: 4,
  nivel: "MEDIO",
  risk_level: "MEDIO" as const,
  estado: "NUEVA" as const,
  creada_en: "2026-01-15T10:00:00Z",
  medicamento: "Amoxicilina",
  centro_salud: "Centro Norte",
  probabilidad: 0.82,
  dias_cobertura: 3,
  risk_origin: "MODELO",
  risk_result_state: "VALIDO",
  inventory_state: "ACTUAL",
  vigencia: "VIGENTE",
  fecha_corte: "2026-01-15T10:00:00Z",
  horizonte_dias: 7,
  modelo_version: "baseline-rules-1",
  explicacion: null,
  accion_sugerida: "Revisar reposición",
  limitaciones: ["Datos de demanda limitados"],
};
const dashboard = (items: typeof alert[] = []) => ({
  estado: items.length ? "DATOS" : "VACIO",
  criterio_prioridad: "CRITICO > MEDIO > OK",
  items,
});
const response = (body: unknown, status = 200) =>
  Promise.resolve(
    new Response(JSON.stringify(body), {
      status,
      headers: { "Content-Type": "application/json" },
    }),
  );
const authenticated = () =>
  window.sessionStorage.setItem("access_token", "token-1");

describe("PromotionDashboard", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    window.sessionStorage.clear();
  });

  it("permite iniciar sesión y conserva la sesión", async () => {
    const fetchMock = vi.spyOn(globalThis, "fetch");
    fetchMock.mockImplementationOnce(() =>
      response({ access_token: "token-1" }),
    );
    fetchMock.mockImplementationOnce(() => response(dashboard([alert])));
    render(<PromotionDashboard />);
    fireEvent.change(screen.getByLabelText("Usuario"), {
      target: { value: "operador" },
    });
    fireEvent.change(screen.getByLabelText("Contraseña"), {
      target: { value: "secreto" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Iniciar sesión" }));
    expect(await screen.findByText("Amoxicilina")).toBeInTheDocument();
    expect(window.sessionStorage.getItem("access_token")).toBe("token-1");
  });

  it("ejecuta CU03 con parámetros reales y muestra el resultado", async () => {
    authenticated();
    const run = {
      run_id: "run-1",
      trace_id: "trace-1",
      origin: "MANUAL",
      run_state: "COMPLETADO",
      horizonte_dias: 30,
      modelo_version: "baseline-rules-1",
      procesados: 2,
      indeterminados: 1,
      limitaciones: ["datos_insuficientes:2"],
      resultados: [],
    };
    const fetchMock = vi.spyOn(globalThis, "fetch").mockImplementation((input, init) => {
      const url = String(input);
      if (url.endsWith("/dashboard")) return response(dashboard());
      if (url.endsWith("/risk/runs") && init?.method === "POST") return response(run, 201);
      return response({});
    });
    render(<PromotionDashboard />);
    await screen.findByText("Resultado vacío");
    fireEvent.click(screen.getByRole("button", { name: "Configurar CU03" }));
    fireEvent.change(screen.getByLabelText("Unidades consumidas"), { target: { value: "10" } });
    fireEvent.change(screen.getByLabelText("Días válidos"), { target: { value: "10" } });
    fireEvent.click(screen.getByRole("button", { name: "Ejecutar corrida" }));
    expect(await screen.findByText("COMPLETADO")).toBeInTheDocument();
    expect(screen.getByText(/2 procesados/)).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/risk/runs",
      expect.objectContaining({ method: "POST", cache: "no-store" }),
    );
  });

  it("muestra VACIO y envía el filtro MEDIO", async () => {
    authenticated();
    const fetchMock = vi
      .spyOn(globalThis, "fetch")
      .mockImplementation((input) =>
        response(
          String(input).includes("nivel=MEDIO")
            ? dashboard()
            : dashboard([alert]),
        ),
      );
    render(<PromotionDashboard />);
    await screen.findByText("Amoxicilina");
    fireEvent.change(screen.getByLabelText("Nivel"), {
      target: { value: "MEDIO" },
    });
    expect(await screen.findByText("Resultado vacío")).toBeInTheDocument();
    expect(
      screen.getByText("No hay alertas CRITICO activas"),
    ).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/alerts/dashboard?nivel=MEDIO",
      expect.objectContaining({ cache: "no-store" }),
    );
  });

  it("separa permiso y no lo presenta como un error genérico", async () => {
    authenticated();
    vi.spyOn(globalThis, "fetch").mockImplementation(() =>
      response({ detail: "Centro fuera del ámbito autorizado" }, 403),
    );
    render(<PromotionDashboard />);
    expect(await screen.findByRole("alert")).toHaveTextContent("No tienes permiso para este ámbito");
    expect(screen.getAllByText("Permiso requerido").length).toBeGreaterThan(0);
  });

  it("separa ERROR y conserva el mensaje de la API", async () => {
    authenticated();
    vi.spyOn(globalThis, "fetch").mockImplementation(() =>
      response({ detail: "Servicio no disponible", traceId: "trace-9" }, 503),
    );
    render(<PromotionDashboard />);
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Servicio no disponible · traza trace-9",
    );
    expect(screen.getByText("Error separado")).toBeInTheDocument();
    expect(screen.getByText("API con error")).toBeInTheDocument();
  });

  it("abre detalle, exige revisión y registra transición con historial", async () => {
    authenticated();
    const updated = { ...alert, estado: "EN_REVISION" as const };
    const revisions = [
      {
        id: 1,
        alerta_id: 7,
        estado_anterior: "NUEVA",
        estado_nuevo: "EN_REVISION",
        actor: "operador",
        observacion: "Revisada",
        fecha: "2026-01-15T10:05:00Z",
      },
    ];
    const fetchMock = vi
      .spyOn(globalThis, "fetch")
      .mockImplementation((input, init) => {
        const url = String(input);
        if (url.endsWith("/dashboard")) return response(dashboard([alert]));
        if (url.endsWith("/7/history")) return response(revisions);
        if (url.endsWith("/7") && init?.method === "PATCH")
          return response(updated);
        if (url.endsWith("/7")) return response(alert);
        return response({});
      });
    render(<PromotionDashboard />);
    await screen.findByText("Amoxicilina");
    fireEvent.click(screen.getByRole("button", { name: "Revisar" }));
    expect(
      await screen.findByRole("heading", { name: "Amoxicilina" }),
    ).toBeInTheDocument();
    expect(screen.getByText("82.0%")).toBeInTheDocument();
    fireEvent.click(
      screen.getByRole("button", { name: "Registrar transición" }),
    );
    expect(screen.getByRole("status")).toHaveTextContent(
      "observación obligatoria",
    );
    fireEvent.change(screen.getByLabelText("Observación obligatoria"), {
      target: { value: "Se verificó la cobertura." },
    });
    fireEvent.change(screen.getAllByRole("combobox")[1], {
      target: { value: "EN_REVISION" },
    });
    fireEvent.click(
      screen.getByRole("button", { name: "Registrar transición" }),
    );
    expect(
      await screen.findByText(/Resultado registrado: EN_REVISION/),
    ).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/alerts/7",
      expect.objectContaining({ method: "PATCH" }),
    );
    expect(await screen.findByText(/Revisada/)).toBeInTheDocument();
  });

  it("muestra conflicto de inventario durante la revisión", async () => {
    authenticated();
    vi.spyOn(globalThis, "fetch").mockImplementation((input, init) => {
      const url = String(input);
      if (url.endsWith("/dashboard")) return response(dashboard([alert]));
      if (url.endsWith("/7/history")) return response([]);
      if (url.endsWith("/7") && init?.method === "PATCH")
        return response(
          { detail: "Conflicto de inventario: versión desactualizada" },
          409,
        );
      return response(alert);
    });
    render(<PromotionDashboard />);
    await screen.findByText("Amoxicilina");
    fireEvent.click(screen.getByRole("button", { name: "Revisar" }));
    await screen.findByRole("heading", { name: "Amoxicilina" });
    fireEvent.change(screen.getByLabelText("Observación obligatoria"), {
      target: { value: "Verificado" },
    });
    fireEvent.change(screen.getAllByRole("combobox")[1], {
      target: { value: "EN_REVISION" },
    });
    fireEvent.click(
      screen.getByRole("button", { name: "Registrar transición" }),
    );
    expect(await screen.findByRole("status")).toHaveTextContent(
      "Conflicto de inventario: versión desactualizada",
    );
  });
});

describe("workspace panels", () => {
  it("valida un dataset desde la vista Datasets", async () => {
    authenticated();
    const fetchMock = vi
      .spyOn(globalThis, "fetch")
      .mockImplementation((input, init) => {
        const url = String(input);
        if (url.endsWith("/dashboard")) return response(dashboard());
        if (
          url.endsWith("/api/v1/datasets/validate") &&
          init?.method === "POST"
        )
          return response({ dataset_id: 9, estado: "VALIDO" });
        if (url.endsWith("/api/v1/datasets")) return response([]);
        return response({});
      });
    render(<PromotionDashboard />);
    await screen.findByText("Resultado vacío");
    fireEvent.click(screen.getByRole("button", { name: "Datasets" }));
    expect(
      await screen.findByRole("heading", { name: "Validar dataset" }),
    ).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText("Versión"), {
      target: { value: "v1" },
    });
    fireEvent.change(screen.getByLabelText("Fuente"), {
      target: { value: "archivo" },
    });
    fireEvent.change(screen.getByLabelText("Registros JSON"), {
      target: { value: "[]" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Validar dataset" }));
    expect(await screen.findByRole("status")).toHaveTextContent(
      "Validación VALIDO",
    );
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/datasets/validate",
      expect.objectContaining({ method: "POST" }),
    );
  });

  it("muestra drift y registry como no disponibles sin inventar datos", async () => {
    authenticated();
    vi.spyOn(globalThis, "fetch").mockImplementation((input) =>
      String(input).endsWith("/dashboard")
        ? response(dashboard())
        : response({}),
    );
    render(<PromotionDashboard />);
    await screen.findByText("Resultado vacío");
    fireEvent.click(screen.getByRole("button", { name: "Drift/registry" }));
    expect(
      await screen.findByText("SIN ENDPOINT PUBLICADO"),
    ).toBeInTheDocument();
    expect(
      screen.getByText(/no publica endpoints de drift/i),
    ).toBeInTheDocument();
  });
});
