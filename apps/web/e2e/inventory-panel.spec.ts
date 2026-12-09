import { expect, test, type Page } from "@playwright/test";

const inventory = [
  {
    id: 101,
    medicamento_id: 7,
    centro_salud_id: 3,
    stock_actual: 12,
    periodo: "2026-12",
    actualizado_en: "2026-12-08T10:00:00Z",
    version: 2,
    estado: "ACTUAL",
    provenance: {
      fuente: "registro manual",
      actor: "qa",
      registrado_en: "2026-12-08T10:00:00Z",
    },
  },
];

const predictions = [
  {
    id: 201,
    inventario_id: 101,
    nivel: "MEDIA",
    modelo_version: "baseline-v1",
    origen: "BASELINE_DETERMINISTA",
    generado_en: "2026-12-08T10:00:00Z",
    dias_cobertura: 2.5,
    limitaciones: ["fixture de prueba"],
  },
];

const alerts = [
  {
    id: 301,
    inventario_id: 101,
    prediccion_id: 201,
    nivel: "MEDIA",
    estado: "NUEVA",
    creada_en: "2026-12-08T10:00:00Z",
  },
];
test.beforeEach(async ({ page }) => {
  let currentAlert = { ...alerts[0] };
  const currentInventory = [...inventory];
  let currentHistory: {
    id: number;
    alerta_id: number;
    estado_anterior: string;
    estado_nuevo: string;
    actor: string;
    observacion: string;
    fecha: string;
    correlationId: string;
  }[] = [];
  const corsHeaders = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Authorization, Content-Type",
  };
  await page.route("**/*", async (route) => {
    const request = route.request();
    const path = new URL(request.url()).pathname;

    if (path.endsWith("/token")) {
      await route.fulfill({
        contentType: "application/json",
        headers: corsHeaders,
        body: JSON.stringify({ access_token: "e2e-token" }),
      });
      return;
    }
    if (!path.startsWith("/api/v1/")) {
      await route.continue();
      return;
    }

    if (path.endsWith("/history") && path.includes("/alerts/")) {
      await route.fulfill({
        contentType: "application/json",
        headers: corsHeaders,
        body: JSON.stringify(currentHistory),
      });
      return;
    }
    if (path.endsWith("/history") && path.includes("/inventory/")) {
      await route.fulfill({
        contentType: "application/json",
        headers: corsHeaders,
        body: JSON.stringify([]),
      });
      return;
    }

    if (path === "/api/v1/alerts/301" && request.method() === "PATCH") {
      const payload = request.postDataJSON() as {
        estado: string;
        observacion: string;
        correlation_id: string;
      };
      currentHistory = [
        {
          id: 401,
          alerta_id: 301,
          estado_anterior: currentAlert.estado,
          estado_nuevo: payload.estado,
          actor: "qa",
          observacion: payload.observacion,
          fecha: "2026-12-08T10:05:00Z",
          correlationId: payload.correlation_id,
        },
      ];
      currentAlert = {
        ...currentAlert,
        estado: payload.estado as typeof currentAlert.estado,
      };
      await route.fulfill({
        contentType: "application/json",
        headers: corsHeaders,
        body: JSON.stringify(currentAlert),
      });
      return;
    }
    if (path === "/api/v1/inventory" && request.method() === "POST") {
      const payload = request.postDataJSON() as {
        medicamento_id: number;
        centro_salud_id: number;
        stock_actual: number;
        expected_version?: number;
      };
      const index = currentInventory.findIndex(
        (item) =>
          item.medicamento_id === payload.medicamento_id &&
          item.centro_salud_id === payload.centro_salud_id,
      );
      if (
        index < 0 ||
        payload.expected_version !== currentInventory[index].version
      ) {
        await route.fulfill({
          status: 409,
          headers: corsHeaders,
          body: JSON.stringify({ message: "Conflicto de versión" }),
        });
        return;
      }
      currentInventory[index] = {
        ...currentInventory[index],
        stock_actual: payload.stock_actual,
        version: currentInventory[index].version + 1,
      };
      await route.fulfill({
        contentType: "application/json",
        headers: corsHeaders,
        body: JSON.stringify(currentInventory[index]),
      });
      return;
    }
    if (path === "/api/v1/risk/evaluate" && request.method() === "POST") {
      await route.fulfill({
        contentType: "application/json",
        headers: corsHeaders,
        body: JSON.stringify(predictions),
      });
      return;
    }

    const responses: Record<string, unknown> = {
      "/api/v1/health": { status: "ok", service: "deeppharma-api" },
      "/api/v1/inventory": currentInventory,
      "/api/v1/catalog/medicamentos": [{ id: 7, nombre: "Medicamento de prueba" }],
      "/api/v1/catalog/centros-salud": [{ id: 3, nombre: "Centro de prueba" }],
      "/api/v1/alerts": [currentAlert],
      "/api/v1/predictions": predictions,
    };

    if (path in responses) {
      await route.fulfill({
        contentType: "application/json",
        headers: corsHeaders,
        body: JSON.stringify(responses[path]),
      });
      return;
    }

    await route.fulfill({ status: 404, headers: corsHeaders, body: "Not found" });
  });
});

async function signIn(page: Page) {
  await page.goto("/");
  await page.getByLabel("Usuario").fill("qa");
  await page.getByLabel("Contraseña").fill("test");
  await page.getByRole("button", { name: "Ingresar" }).click();
  await expect(
    page.getByRole("heading", { name: "Dashboard de Alertas de Desabastecimiento" }),
  ).toBeVisible();
}

test("provides the visual-reference workspace without presenting unavailable modules as live", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Iniciar sesión" })).toBeVisible();
  await page.getByLabel("Usuario").fill("qa");
  await page.getByLabel("Contraseña").fill("test");
  await page.getByRole("button", { name: "Ingresar" }).click();

  await expect(page.getByRole("navigation", { name: "Secciones del sistema" })).toBeVisible();
  await page.getByRole("button", { name: "Sincronización" }).click();
  await expect(page.getByRole("heading", { name: "Sincronización de inventario" })).toBeVisible();
  await expect(page.getByText("Conexión SALMI no configurada")).toBeVisible();

  await page.getByRole("button", { name: "Reportes" }).click();
  await expect(page.getByRole("heading", { name: "Reportes de riesgo" })).toBeVisible();
  await expect(page.getByText("Exportación no disponible")).toBeVisible();

  await page.getByRole("button", { name: "Administración" }).click();
  await expect(page.getByRole("heading", { name: "Administración" })).toBeVisible();
  await expect(page.getByText(/La API actual no expone/i)).toBeVisible();
});

test("loads authorized API states and exposes keyboard-readable controls", async ({ page }) => {
  await signIn(page);

  await expect(page.getByRole("row").filter({ hasText: "Media" }).first()).toBeVisible();

  const riskFilter = page.getByLabel("Nivel de riesgo");
  await riskFilter.focus();
  await expect(riskFilter).toBeFocused();
  await page.getByRole("button", { name: "Inventario", exact: true }).click();
  await expect(page.getByRole("button", { name: "Registrar", exact: true })).toBeVisible();
});

test("reports the critical-empty state without changing the selected filter", async ({ page }) => {
  await signIn(page);

  await page.getByLabel("Nivel de riesgo").selectOption("CRITICA");
  await expect(page.getByText("No hay alertas activas para el ámbito y los filtros seleccionados.")).toBeVisible();
  await expect(page.getByRole("button", { name: "Cambiar a riesgo medio" })).toBeVisible();
  await expect(page.getByLabel("Nivel de riesgo")).toHaveValue("CRITICA");

  await page.getByRole("button", { name: "Cambiar a riesgo medio" }).click();
  await expect(page.getByLabel("Nivel de riesgo")).toHaveValue("MEDIA");
  await expect(page.getByRole("row").filter({ hasText: "Media" }).first()).toBeVisible();
});

test("shows alert evidence and confirms only a canonical review transition", async ({ page }) => {
  await signIn(page);
  await page.getByRole("button", { name: "Ver detalle" }).click();
  await expect(
    page.getByText("Revisar inventario y registrar una transición autorizada. No es una orden de compra."),
  ).toBeVisible();
  await expect(page.getByText("No hay transiciones anteriores registradas.")).toBeVisible();

  await page.getByLabel("Observación").fill("Validación de interfaz");
  await page.getByRole("button", { name: "Revisar transición" }).click();
  await expect(page.getByRole("group", { name: "Confirmar transición" })).toBeVisible();
  await page.getByRole("button", { name: "Confirmar transición" }).click();
  await expect(page.getByRole("heading", { name: "Transición verificada" })).toBeVisible();
  await expect(page.getByText(/Reconocida.*qa/)).toBeVisible();
});

test("runs an authorized risk evaluation and shows the returned results", async ({ page }) => {
  await signIn(page);
  await page.getByRole("button", { name: "Predicciones" }).click();
  await page.getByRole("button", { name: "Ejecutar análisis" }).click();
  await expect(page.getByText(/La API registró 1 resultado/)).toBeVisible();
  await expect(page.getByRole("row").filter({ hasText: "Baseline determinista" })).toBeVisible();
});

test("preserves inventory period, exact-date, freshness filters and versioned editing", async ({ page }) => {
  await signIn(page);
  await expect(page.getByRole("row").filter({ hasText: "Medicamento de prueba" })).toBeVisible();
  await page.getByRole("button", { name: "Inventario", exact: true }).click();

  const inventoryRequest = page.waitForRequest((request) => {
    const url = new URL(request.url());
    return url.pathname === "/api/v1/inventory" && request.method() === "GET";
  });
  await page.getByLabel("Periodo", { exact: true }).fill("2026-12");
  await page.getByLabel("Fecha de actualización").fill("2026-12-08");
  await page.getByLabel("Vigencia").selectOption("ACTUAL");
  await page.getByRole("button", { name: "Aplicar", exact: true }).click();
  const filteredRequest = await inventoryRequest;
  const params = new URL(filteredRequest.url()).searchParams;
  expect(params.get("periodo")).toBe("2026-12");
  expect(params.get("fecha")).toBe("2026-12-08");
  expect(params.get("estado")).toBe("ACTUAL");

  await page.getByRole("button", { name: "Editar", exact: true }).click();
  await expect(page.getByLabel("Medicamento", { exact: true }).last()).toBeDisabled();
  await expect(page.getByLabel("Centro de salud", { exact: true }).last()).toBeDisabled();
  await page.getByLabel("Stock actual").fill("8");
  await page.getByRole("button", { name: "Guardar actualización" }).click();
  await expect(page.getByText("La actualización se registró en el inventario autorizado.")).toBeVisible();
  await expect(page.getByRole("row").filter({ hasText: "8 unidades" })).toBeVisible();
});
