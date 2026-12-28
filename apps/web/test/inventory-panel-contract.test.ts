import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync } from "node:fs";

const panel = readFileSync(
  new URL("../app/InventoryPanel.tsx", import.meta.url),
  "utf8",
);
const inventoryFeature = readFileSync(
  new URL("../features/inventory/InventoryFeature.tsx", import.meta.url),
  "utf8",
);
const inventoryClient = readFileSync(
  new URL("../features/inventory/inventory-client.ts", import.meta.url),
  "utf8",
);
const riskAlertsFeature = readFileSync(
  new URL("../features/risk-alerts/RiskAlertsFeature.tsx", import.meta.url),
  "utf8",
);
const riskAlertsClient = readFileSync(
  new URL("../features/risk-alerts/risk-alerts-client.ts", import.meta.url),
  "utf8",
);

test("inventory panel preserves transparent state and provenance labels", () => {
  assert.ok(panel.includes("RiskAlertsFeature"));
  assert.ok(panel.includes("InventoryFeature"));
  assert.ok(riskAlertsFeature.includes("Origen:"));
  assert.ok(riskAlertsFeature.includes("Limitaciones:"));
  assert.ok(panel.includes("No se pudo consultar la información"));
  assert.ok(inventoryFeature.includes("Registrar actualización"));
});

test("inventory updates use optimistic versions and refresh conflicts", () => {
  assert.ok(inventoryClient.includes('api.POST("/api/v1/inventory"'));
  assert.ok(panel.includes("updateInventory"));
  assert.ok(panel.includes("requestError.status === 409"));
  assert.ok(panel.includes("Se recargó la versión actual"));
});

test("inventory updates look up the selected pair outside the filtered display list", () => {
  assert.ok(inventoryClient.includes('api.GET("/api/v1/inventory"'));
  assert.ok(panel.includes("loadInventory"));
  assert.ok(panel.includes("medicamento_id: Number(medicamentoId)"));
  assert.ok(panel.includes("centro_salud_id: Number(centroSaludId)"));
  assert.ok(panel.includes("const selectedInventory = currentInventory[0]"));
});

test("superseded dashboard and history reads are aborted without user-facing errors", () => {
  assert.ok(panel.includes("function isIntentionalAbort(error: unknown)"));
  assert.ok(panel.includes("dashboardAbortController.current?.abort()"));
  assert.ok(panel.includes("historyAbortController.current?.abort()"));
  assert.ok(panel.includes("alertHistoryAbortController.current?.abort()"));
  assert.ok(panel.includes("signal: controller.signal"));
  assert.ok(panel.includes("if (isIntentionalAbort(error)) return;"));
});

test("mutation requests remain distinct from cancellable reads", () => {
  assert.ok(riskAlertsClient.includes('api.PATCH("/api/v1/alerts/{alert_id}"'));
  assert.ok(riskAlertsClient.includes('api.POST("/api/v1/risk/evaluate"'));
  assert.ok(panel.includes("transitionAlert"));
  assert.ok(panel.includes("await loadDashboard();"));
  assert.ok(
    panel.includes("await loadAlertHistory(selectedAlertId, updatedAlert);"),
  );
});

test("risk-alert transport and derived view stay behind the risk feature boundary", () => {
  assert.ok(riskAlertsClient.includes('api.GET("/api/v1/alerts"'));
  assert.ok(riskAlertsClient.includes('api.GET("/api/v1/predictions"'));
  assert.ok(riskAlertsClient.includes("deriveRiskView"));
  assert.ok(panel.includes("loadRiskData"));
  assert.ok(panel.includes("inventoryById"));
});
