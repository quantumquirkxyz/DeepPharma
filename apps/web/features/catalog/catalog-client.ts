import { createApiClient } from "@deeppharma/ts-sdk";

import type { CatalogItem } from "../shared/types";

export type CatalogClientOptions = {
  baseUrl: string;
  token: string;
  signal?: AbortSignal;
  fetch?: typeof globalThis.fetch;
};

export type CatalogData = {
  medicines: CatalogItem[];
  centers: CatalogItem[];
};

export class CatalogRequestError extends Error {
  readonly status: number;

  constructor(status: number) {
    super(`Catalog request failed with status ${status}.`);
    this.name = "CatalogRequestError";
    this.status = status;
  }
}

export async function loadCatalog({
  baseUrl,
  token,
  signal,
  fetch,
}: CatalogClientOptions): Promise<CatalogData> {
  const api = createApiClient({ baseUrl, token, fetch });
  const [medicines, centers] = await Promise.all([
    api.GET("/api/v1/catalog/medicamentos", { signal }),
    api.GET("/api/v1/catalog/centros-salud", { signal }),
  ]);

  if (!medicines.response.ok || !medicines.data) {
    throw new CatalogRequestError(medicines.response.status);
  }
  if (!centers.response.ok || !centers.data) {
    throw new CatalogRequestError(centers.response.status);
  }

  return { medicines: medicines.data, centers: centers.data };
}

export function resolveCatalogName(
  items: CatalogItem[],
  selectedId: string,
  allLabel: string,
): string | undefined {
  if (!selectedId) return allLabel;
  return items.find((item) => String(item.id) === selectedId)?.nombre;
}
