import { createApiClient } from "@deeppharma/ts-sdk";

export type LoginOptions = {
  baseUrl: string;
  username: string;
  password: string;
  fetch?: typeof globalThis.fetch;
};

export class AuthRequestError extends Error {
  readonly status: number;

  constructor(status: number) {
    super(`Authentication request failed with status ${status}.`);
    this.name = "AuthRequestError";
    this.status = status;
  }
}

export async function login({
  baseUrl,
  username,
  password,
  fetch,
}: LoginOptions): Promise<string> {
  const api = createApiClient({ baseUrl, fetch });
  const { data, response } = await api.POST("/api/v1/token", {
    body: { username, password, scope: "" },
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
  });

  if (!response.ok || !data?.access_token) {
    throw new AuthRequestError(response.status);
  }

  return data.access_token;
}
