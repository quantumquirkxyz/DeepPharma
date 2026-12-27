# DeepPharma TypeScript SDK

This package is generated from the canonical FastAPI OpenAPI document and is
the typed API boundary for future web feature slices. It is not consumed by
`apps/web` in Ticket #134.

## Generate

From the repository root:

```sh
bun run ts-sdk:generate
```

The command exports `apps/api`'s `app.openapi()` result to
`packages/ts-sdk/openapi.json`, then generates `src/generated.ts` with
`openapi-typescript`.

The runtime client is created with `createApiClient`:

```ts
import { createApiClient } from "@deeppharma/ts-sdk";

const api = createApiClient({
  baseUrl: "http://localhost:8000",
  token: accessToken,
});
const result = await api.GET("/api/v1/inventory");
```

## Drift gate

Run:

```sh
bun run ts-sdk:check
```

Turbo first runs the `//#api:openapi` task, regenerates `src/generated.ts`, and
then executes:

```sh
git diff --exit-code -- openapi.json src/generated.ts
```

Therefore CI fails when either the checked-in OpenAPI artifact or the generated
TypeScript differs from a fresh export. The same command runs in
`.github/workflows/sdk-drift.yml`.
