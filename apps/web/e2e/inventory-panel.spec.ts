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

    const responses: Record<string, unknown> = {
      "/api/v1/inventory": inventory,
      "/api/v1/catalog/medicamentos": [{ id: 7, nombre: "Medicamento de prueba" }],
      "/api/v1/catalog/centros-salud": [{ id: 3, nombre: "Centro de prueba" }],
      "/api/v1/alerts": alerts,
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
  await page.getByRole("button", { name: "Iniciar sesión" }).click();
  await expect(page.getByRole("heading", { name: "Lectura transparente" })).toBeVisible();
}

test("loads authorized API states and exposes keyboard-readable controls", async ({ page }) => {
  await signIn(page);

  await expect(
    page.getByRole("listitem").filter({ hasText: "Media" }).first(),
  ).toBeVisible();
  await expect(page.getByText("Origen: Baseline determinista").first()).toBeVisible();

  const riskFilter = page.getByLabel("Nivel de riesgo");
  await riskFilter.focus();
  await expect(riskFilter).toBeFocused();
  await expect(page.getByRole("button", { name: "Registrar actualización" })).toBeVisible();
});

test("reports the critical-empty state without changing the selected filter", async ({ page }) => {
  await signIn(page);

  await page.getByLabel("Nivel de riesgo").selectOption("CRITICA");
  await expect(page.getByText("No hay alertas críticas para los filtros seleccionados.")).toBeVisible();
  await expect(page.getByRole("button", { name: "Ver alertas MEDIA" })).toBeVisible();
  await expect(page.getByLabel("Nivel de riesgo")).toHaveValue("CRITICA");

  await page.getByRole("button", { name: "Ver alertas MEDIA" }).click();
  await expect(page.getByLabel("Nivel de riesgo")).toHaveValue("MEDIA");
  await expect(page.getByText("Alertas priorizadas para revisión")).toBeVisible();
});
