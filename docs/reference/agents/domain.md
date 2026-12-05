# Domain Docs

## Layout

This repository uses a single-context layout:

```text
/
├── CONTEXT.md
├── docs/adr/
│   └── *.md
└── src/
```

`CONTEXT.md` is the root durable context. Architectural decisions live under `docs/adr/`. There is no `CONTEXT-MAP.md` because this repository is not configured as a multi-context monorepo.

## Consumer rules

- Before exploring a change, read `CONTEXT.md`.
- Read ADRs under `docs/adr/` that touch the area being changed.
- Use the glossary vocabulary defined by `CONTEXT.md` and its linked documents.
- If a needed concept is absent, record it as an explicit clarification rather than silently choosing a meaning.
- If output contradicts an ADR, surface the conflict explicitly instead of overriding it silently.
