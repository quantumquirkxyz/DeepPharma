import assert from "node:assert/strict";
import test from "node:test";

import {
  InventoryRequestError,
  loadInventory,
  loadInventoryHistory,
  updateInventory,
} from "../features/inventory/inventory-client";

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

const inventoryResponse = {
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
    previous_hash: null,
    integrity_hash: "hash-101",
  },
};

test("inventory SDK adapter preserves the shared inventory shape", async () => {
  const requests: Request[] = [];
  const mockFetch = (async (input: RequestInfo | URL, init?: RequestInit) => {
    const request = new Request(input, init);
    requests.push(request);
    return jsonResponse([inventoryResponse]);
  }) as unknown as typeof globalThis.fetch;

  const items = await loadInventory(
    {
      baseUrl: "http://api.test",
      token: "sdk-token",
      fetch: mockFetch,
    },
    { medicamento_id: 7, centro_salud_id: 3, estado: "ACTUAL" },
  );

  assert.deepEqual(items, [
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
        previous_hash: null,
        integrity_hash: "hash-101",
      },
    },
  ]);
  assert.equal(new URL(requests[0]!.url).pathname, "/api/v1/inventory");
  assert.equal(
    new URL(requests[0]!.url).search,
    "?medicamento_id=7&centro_salud_id=3&estado=ACTUAL",
  );
  assert.equal(requests[0]!.headers.get("authorization"), "Bearer sdk-token");
});

test("inventory SDK adapter sends optimistic updates and maps provenance history", async () => {
  const requests: Request[] = [];
  const mockFetch = (async (input: RequestInfo | URL, init?: RequestInit) => {
    const request = new Request(input, init);
    requests.push(request);
    return request.url.endsWith("/history")
      ? jsonResponse([
          {
            id: 501,
            stock_anterior: 10,
            stock_nuevo: 12,
            fuente: "registro manual",
            actor: "qa",
            registrado_en: "2026-12-08T10:00:00Z",
            periodo: null,
            version: 2,
            estado: "ACTUAL",
            actualizado_en: null,
            previous_hash: null,
            integrity_hash: "hash-501",
          },
        ])
      : jsonResponse(inventoryResponse, 201);
  }) as unknown as typeof globalThis.fetch;

  const updated = await updateInventory(
    {
      baseUrl: "http://api.test",
      token: "sdk-token",
      fetch: mockFetch,
    },
    {
      medicamento_id: 7,
      centro_salud_id: 3,
      stock_actual: 12,
      expected_version: 1,
    },
  );
  const history = await loadInventoryHistory(
    {
      baseUrl: "http://api.test",
      token: "sdk-token",
      fetch: mockFetch,
    },
    101,
  );

  assert.equal(updated.version, 2);
  assert.deepEqual(history[0], {
    id: 501,
    stock_anterior: 10,
    stock_nuevo: 12,
    fuente: "registro manual",
    actor: "qa",
    registrado_en: "2026-12-08T10:00:00Z",
    periodo: null,
    version: 2,
    estado: "ACTUAL",
    actualizado_en: "2026-12-08T10:00:00Z",
    previous_hash: null,
    integrity_hash: "hash-501",
  });
  assert.equal(requests[0]!.method, "POST");
  assert.deepEqual(await requests[0]!.json(), {
    medicamento_id: 7,
    centro_salud_id: 3,
    stock_actual: 12,
    expected_version: 1,
  });
  assert.equal(
    new URL(requests[1]!.url).pathname,
    "/api/v1/inventory/101/history",
  );
});

test("inventory SDK adapter preserves the 409 conflict status and message", async () => {
  const mockFetch = (async () =>
    jsonResponse(
      {
        message: "La versión del inventario cambió",
        traceId: "trace-409",
      },
      409,
    )) as unknown as typeof globalThis.fetch;

  await assert.rejects(
    updateInventory(
      {
        baseUrl: "http://api.test",
        token: "sdk-token",
        fetch: mockFetch,
      },
      {
        medicamento_id: 7,
        centro_salud_id: 3,
        stock_actual: 11,
        expected_version: 1,
      },
    ),
    (error: unknown) => {
      assert.ok(error instanceof InventoryRequestError);
      assert.equal(error.status, 409);
      assert.equal(error.message, "La versión del inventario cambió");
      assert.equal(error.traceId, "trace-409");
      return true;
    },
  );
});
