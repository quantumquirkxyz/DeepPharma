import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync } from "node:fs";

const panel = readFileSync(new URL("../app/InventoryPanel.tsx", import.meta.url), "utf8");

test("inventory panel preserves transparent state and provenance labels", () => {
  assert.ok(panel.includes("Origen:"));
  assert.ok(panel.includes("Limitaciones:"));
  assert.ok(panel.includes("No se pudo consultar la información"));
  assert.ok(panel.includes("Registrar actualización"));
});

test("inventory updates use optimistic versions and refresh conflicts", () => {
  assert.ok(panel.includes("expected_version"));
  assert.ok(panel.includes("requestError.status === 409"));
  assert.ok(panel.includes("Se recargó la versión actual"));
});

test("inventory updates look up the selected pair outside the filtered display list", () => {
  assert.ok(panel.includes("const currentInventory = await readResponse<InventoryItem[]>"));
  assert.ok(panel.includes("medicamento_id: medicamentoId"));
  assert.ok(panel.includes("centro_salud_id: centroSaludId"));
  assert.ok(panel.includes("const selectedInventory = currentInventory[0]"));
});
