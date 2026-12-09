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
