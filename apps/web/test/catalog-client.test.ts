import assert from "node:assert/strict";
import test from "node:test";

import {
  loadCatalog,
  resolveCatalogName,
} from "../features/catalog/catalog-client";

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

test("loadCatalog uses typed SDK reads with the shared bearer token", async () => {
  const requests: Request[] = [];
  const mockFetch = (async (input: RequestInfo | URL, init?: RequestInit) => {
    const request = new Request(input, init);
    requests.push(request);
    const path = new URL(request.url).pathname;
    return jsonResponse(
      path.endsWith("/medicamentos")
        ? [{ id: 7, nombre: "Medicamento de prueba" }]
        : [{ id: 3, nombre: "Centro de prueba" }],
    );
  }) as unknown as typeof globalThis.fetch;

  const catalog = await loadCatalog({
    baseUrl: "http://api.test",
    token: "sdk-token",
    fetch: mockFetch,
  });

  assert.deepEqual(catalog, {
    medicines: [{ id: 7, nombre: "Medicamento de prueba" }],
    centers: [{ id: 3, nombre: "Centro de prueba" }],
  });
  assert.deepEqual(
    requests.map((request) => new URL(request.url).pathname).sort(),
    ["/api/v1/catalog/centros-salud", "/api/v1/catalog/medicamentos"],
  );
  assert.equal(requests[0]?.headers.get("authorization"), "Bearer sdk-token");
  assert.equal(requests[1]?.headers.get("authorization"), "Bearer sdk-token");
});

test("resolveCatalogName maps selected IDs without changing filter state", () => {
  const items = [
    { id: 7, nombre: "Medicamento de prueba" },
    { id: 3, nombre: "Centro de prueba" },
  ];

  assert.equal(
    resolveCatalogName(items, "3", "Todos los centros"),
    "Centro de prueba",
  );
  assert.equal(
    resolveCatalogName(items, "", "Todos los centros"),
    "Todos los centros",
  );
  assert.equal(resolveCatalogName(items, "99", "Todos los centros"), undefined);
});
