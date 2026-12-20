# Domain Docs

This repository uses a single-context layout:

```text
/
├── CONTEXT.md
├── docs/decisions/
└── apps/
```

`CONTEXT.md` is the durable product context. Accepted technical decisions live
under `docs/decisions/`.

## Consumer rules

- Read `CONTEXT.md` before exploring a change.
- Read accepted decisions that touch the area being changed.
- Use the vocabulary defined by `CONTEXT.md` and linked documents.
- Record a clarification when a needed concept is absent; do not silently invent
  one.
- Surface contradictions with accepted decisions instead of overriding them.

