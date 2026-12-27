import assert from "node:assert/strict";
import test from "node:test";

import { AuthRequestError, login } from "../features/auth/auth-client";

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

test("login uses the generated SDK operation and returns the access token", async () => {
  const requests: Request[] = [];
  const mockFetch = (async (input, init) => {
    requests.push(new Request(input, init));
    return jsonResponse({ access_token: "sdk-token" });
  }) as typeof globalThis.fetch;

  const token = await login({
    baseUrl: "http://api.test",
    username: "qa",
    password: "secret",
    fetch: mockFetch,
  });

  assert.equal(token, "sdk-token");
  assert.equal(requests.length, 1);
  assert.equal(requests[0]?.method, "POST");
  assert.equal(new URL(requests[0]!.url).pathname, "/api/v1/token");
  assert.equal(
    requests[0]?.headers.get("content-type"),
    "application/x-www-form-urlencoded",
  );
  assert.equal(await requests[0]?.text(), "username=qa&password=secret&scope=");
});

test("login rejects invalid credentials without exposing an access token", async () => {
  const mockFetch = (async () =>
    jsonResponse(
      { detail: "Credenciales inválidas" },
      401,
    )) as unknown as typeof globalThis.fetch;

  await assert.rejects(
    login({
      baseUrl: "http://api.test",
      username: "qa",
      password: "incorrecta",
      fetch: mockFetch,
    }),
    (error: unknown) =>
      error instanceof AuthRequestError && error.status === 401,
  );
});
