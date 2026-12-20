# DeepPharma Extreme Documentation Refinement

## Objective

Reduce active documentation to a small, useful, verifiable open source core.

## Confirmed decisions

- Keep only README, CONTEXT, the docs index, decisions, reference, operations, quality, and minimum documentation policy files.
- Retire `analysis`, `design`, `explanation`, `requirements`, and `spec` as active documentation categories.
- Do not impose a numeric ADR limit; keep an ADR only for an irreversible decision with alternatives, consequences, status, and verification.
- Delete historical, academic, draft, and unconsumed artifacts from the active Git tree; do not create a public archive folder.

## Next consumer

`docs-management` should inventory references, build a migration map, perform the controlled pruning, and run `npm run docs:check`.
