# QSLP artifact validation

`npm run qslp:validate-artifacts` uses strict JSON-schema validation for
committed fixtures and producer output. By default it excludes stale,
gitignored runtime files below `artifacts/qslp*` so a dirty local workspace
cannot invalidate a clean-sandbox check.

To inspect local runtime output explicitly, run:

```bash
npm run qslp:validate-artifacts -- --include-local-artifacts
```

Producers must emit only fields accepted by the applicable schema in
`schema/qslp/`. The exclusion is not a compatibility waiver for committed
fixtures or CI inputs.
