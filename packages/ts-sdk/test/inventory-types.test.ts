import { describe, expect, test } from "bun:test";

import type { components, paths } from "../src/generated";

type InventoryResponse =
  paths["/api/v1/inventory"]["get"]["responses"][200]["content"]["application/json"];

const inventoryFixture = [
  {
    id: 101,
    medicamento_id: 7,
    centro_salud_id: 3,
    stock_actual: 12,
    periodo: "2026-12",
    expected_version: null,
    version: 2,
    actualizado_en: "2026-12-08T10:00:00Z",
    estado: "ACTUAL",
    provenance: null,
  },
] satisfies InventoryResponse;

describe("generated inventory contract", () => {
  test("keeps the known GET /api/v1/inventory response shape", () => {
    const inventory = inventoryFixture[0];
    expect(inventory.id).toBe(101);
    expect(inventory.stock_actual).toBe(12);
    expect(inventory.estado).toBe("ACTUAL");
  });

  test("exports the generated inventory schema", () => {
    type Inventory = components["schemas"]["InventoryRead"];
    const inventory: Inventory = inventoryFixture[0];
    expect(inventory.medicamento_id).toBe(7);
    expect(inventory.centro_salud_id).toBe(3);
  });
});
