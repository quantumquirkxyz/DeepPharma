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
      "/api/v1/catalog/medicamentos": [
        { id: 7, nombre: "Medicamento de prueba" },
      ],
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

    await route.fulfill({
      status: 404,
      headers: corsHeaders,
      body: "Not found",
    });
  });
});

async function signIn(page: Page) {
  await page.goto("/");
  await page.getByLabel("Usuario").fill("qa");
  await page.getByLabel("Contraseña").fill("test");
  await page.getByRole("button", { name: "Iniciar sesión" }).click();
  await expect(
    page.getByRole("heading", { name: "Lectura transparente" }),
  ).toBeVisible();
}

test("loads authorized API states and exposes keyboard-readable controls", async ({
  page,
}) => {
  await signIn(page);

  await expect(
    page.getByRole("heading", { name: "Alertas por nivel" }),
  ).toBeVisible();
  await expect(
    page.getByRole("list", { name: "Conteo por categoría de riesgo" }),
  ).toBeVisible();
  await expect(
    page.getByRole("listitem").filter({ hasText: "Media" }).first(),
  ).toBeVisible();
  await expect(
    page.getByText("Origen: Baseline determinista").first(),
  ).toBeVisible();

  const riskFilter = page.getByLabel("Nivel de riesgo");
  await riskFilter.focus();
  await expect(riskFilter).toBeFocused();
  await page.getByText("Registrar actualización de inventario").click();
  await expect(
    page.getByRole("button", { name: "Registrar actualización" }),
  ).toBeVisible();
});

test("reports the critical-empty state without changing the selected filter", async ({
  page,
}) => {
  await signIn(page);

  await page.getByLabel("Nivel de riesgo").selectOption("CRITICA");
  await page.getByRole("button", { name: "Consultar", exact: true }).click();
  await expect(
    page.getByText("No hay alertas críticas para los filtros seleccionados."),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Consultar alertas MEDIA" }),
  ).toBeVisible();
  await expect(page.getByLabel("Nivel de riesgo")).toHaveValue("CRITICA");

  await page.getByRole("button", { name: "Consultar alertas MEDIA" }).click();
  await expect(page.getByLabel("Nivel de riesgo")).toHaveValue("MEDIA");
  await expect(
    page.getByText("Alertas priorizadas para revisión"),
  ).toBeVisible();
});

test("keeps editable filters and distinguishes a query error from an empty result", async ({
  page,
}) => {
  await page.route("**/api/v1/alerts", (route) => {
    if (route.request().method() === "OPTIONS") {
      return route.fulfill({
        status: 200,
        headers: {
          "Access-Control-Allow-Origin": "*",
          "Access-Control-Allow-Headers": "Authorization, Content-Type",
          "Access-Control-Allow-Methods": "GET, POST, PATCH",
        },
      });
    }
    return route.fulfill({
      status: 503,
      contentType: "application/json",
      headers: { "Access-Control-Allow-Origin": "*" },
      body: JSON.stringify({ message: "Servicio temporalmente no disponible" }),
    });
  });

  await page.goto("/");
  await page.getByLabel("Usuario").fill("qa");
  await page.getByLabel("Contraseña").fill("test");
  await page.getByRole("button", { name: "Iniciar sesión" }).click();

  await expect(
    page.getByRole("heading", { name: "No se pudo consultar la información" }),
  ).toBeVisible();
  await expect(page.getByLabel("Nivel de riesgo")).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Limpiar filtros" }),
  ).toBeVisible();
  await expect(
    page.getByText(/La lista no se presenta como válida/),
  ).toBeVisible();
});

test("offers only canonical review transitions for the selected alert", async ({
  page,
}) => {
  await page.route("**/api/v1/alerts/301/history", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      headers: {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Authorization, Content-Type",
        "Access-Control-Allow-Methods": "GET, POST, PATCH",
      },
      body: route.request().method() === "OPTIONS" ? "" : "[]",
    }),
  );
  await signIn(page);
  await page.getByRole("button", { name: "Ver detalle" }).click();
  const targetState = page.getByLabel("Estado objetivo");
  await expect(targetState).toBeVisible();
  await expect(targetState.locator("option")).toHaveText([
    "Reconocida",
    "En revisión",
    "Descartada",
  ]);
});

test("reports an authentication failure without entering the dashboard", async ({
  page,
}) => {
  await page.route("**/token", (route) =>
    route.fulfill({
      status: 401,
      contentType: "application/json",
      headers: { "Access-Control-Allow-Origin": "*" },
      body: JSON.stringify({ message: "Credenciales inválidas" }),
    }),
  );

  await page.goto("/");
  await page.getByLabel("Usuario").fill("qa");
  await page.getByLabel("Contraseña").fill("incorrecta");
  await page.getByRole("button", { name: "Iniciar sesión" }).click();

  await expect(
    page.getByRole("alert").filter({ hasText: "Credenciales inválidas" }),
  ).toHaveText("Credenciales inválidas o servicio no disponible.");
  await expect(
    page.getByRole("heading", { name: "Lectura transparente" }),
  ).toHaveCount(0);
});

test("applies medicine and health-center catalog filters to the inventory view", async ({
  page,
}) => {
  let inventoryQuery = "";
  await page.route(
    /\/api\/v1\/inventory(?:\?.*|medicamento_id=.*)?$/,
    async (route) => {
      if (route.request().method() === "GET") {
        const requestUrl = new URL(route.request().url());
        inventoryQuery = requestUrl.pathname + requestUrl.search;
      }
      await route.fulfill({
        contentType: "application/json",
        headers: corsHeadersForTest(),
        body: JSON.stringify(inventory),
      });
    },
  );

  await signIn(page);
  await page.getByLabel("Medicamento").first().selectOption("7");
  await page.getByLabel("Centro de salud").first().selectOption("3");
  await page.getByRole("button", { name: "Consultar", exact: true }).click();

  await expect(page.locator(".applied-filter-summary")).toContainText(
    "Centro de prueba",
  );
  await expect(page.locator(".applied-filter-summary")).toContainText(
    "Todos los niveles",
  );
  await expect
    .poll(() => inventoryQuery)
    .toContain("/api/v1/inventory?medicamento_id=7&centro_salud_id=3");
});

test("shows the current inventory and refreshes after an optimistic update conflict", async ({
  page,
}) => {
  await page.route(/\/api\/v1\/inventory(?:\?.*)?$/, async (route) => {
    if (route.request().method() === "POST") {
      await route.fulfill({
        status: 409,
        contentType: "application/json",
        headers: corsHeadersForTest(),
        body: JSON.stringify({ message: "La versión del inventario cambió" }),
      });
      return;
    }
    await route.fulfill({
      contentType: "application/json",
      headers: corsHeadersForTest(),
      body: JSON.stringify(inventory),
    });
  });

  await page.route("**/api/v1/risk/evaluate", (route) =>
    route.fulfill({
      contentType: "application/json",
      headers: corsHeadersForTest(),
      body: JSON.stringify({ status: "ok" }),
    }),
  );

  await signIn(page);
  await expect(
    page.getByRole("heading", { name: "Inventario dentro del ámbito" }),
  ).toBeVisible();
  await expect(page.getByText("12 unidades")).toBeVisible();

  await page.getByText("Registrar actualización de inventario").click();
  await page.getByLabel("Medicamento").last().selectOption("7");
  await page.getByLabel("Centro de salud").last().selectOption("3");
  await page.getByLabel("Stock actual").fill("11");
  await page.getByRole("button", { name: "Registrar actualización" }).click();

  await page.getByText("Registrar actualización de inventario").click();
  await expect(
    page.getByText(
      "El inventario cambió antes de guardar. Se recargó la versión actual; revise el stock e inténtelo de nuevo.",
    ),
  ).toBeVisible();
  await expect(page.getByText("12 unidades")).toBeVisible();
});

test("persists a canonical alert transition and displays its audit confirmation", async ({
  page,
}) => {
  let transitioned = false;
  const revision = {
    id: 302,
    estado_anterior: "NUEVA",
    estado_nuevo: "RECONOCIDA",
    actor: "qa",
    observacion: "Revisión E2E",
    fecha: "2026-12-08T10:05:00Z",
    correlationId: "",
  };

  await page.route("**/api/v1/alerts/301/history", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      headers: corsHeadersForTest(),
      body: JSON.stringify(transitioned ? [revision] : []),
    }),
  );
  await page.route("**/api/v1/alerts/301", async (route) => {
    if (route.request().method() !== "PATCH") {
      await route.continue();
      return;
    }
    transitioned = true;
    revision.correlationId = (
      route.request().postDataJSON() as { correlation_id: string }
    ).correlation_id;
    await route.fulfill({
      contentType: "application/json",
      headers: corsHeadersForTest(),
      body: JSON.stringify({ ...alerts[0], estado: "RECONOCIDA" }),
    });
  });

  await signIn(page);
  await page.getByRole("button", { name: "Ver detalle" }).click();
  await page.getByLabel("Estado objetivo").selectOption("RECONOCIDA");
  await page.getByLabel("Observación").fill("Revisión E2E");
  await page.getByRole("button", { name: "Confirmar transición" }).click();

  await expect(
    page.getByText(
      "Transición persistida y confirmada por una nueva revisión coincidente. No se creó un estado REVISADA.",
    ),
  ).toBeVisible();
  await expect(page.getByText("Persistencia")).toBeVisible();
  await expect(
    page.getByText("Confirmada por la respuesta de historial"),
  ).toBeVisible();
});

function corsHeadersForTest() {
  return {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Authorization, Content-Type",
    "Access-Control-Allow-Methods": "GET, POST, PATCH",
  };
}
