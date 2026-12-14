# Contributing to DeepPharma

DeepPharma is open-source experimental software for medicine-inventory
management and operational stockout-risk exploration. Contributions should keep
the project reproducible, auditable, and within its product boundary.

## Before you start

1. Read [`CONTEXT.md`](CONTEXT.md) for product identity, data constraints, and
   documentation authority.
2. Read [`docs/README.md`](docs/README.md) and choose the relevant tutorial,
   guide, reference, or explanation.
3. Check open issues and existing pull requests before starting overlapping
   work.
4. For a substantial change, state the intended behavior, verification plan,
   and compatibility impact in the issue or pull request.

DeepPharma is not a clinical decision system. Do not add claims about
diagnosis, treatment, clinical accuracy, production deployment, or external
system integration without an explicitly accepted project decision and
evidence.

## Local development

The API uses Python 3.12+, `uv`, FastAPI, SQLAlchemy, Alembic, and SQLite for
local development. The web application uses the repository's Node.js package
tooling.

```bash
cd apps/api
uv sync
uv run alembic upgrade head
uv run python -m scripts.seed
uv run fastapi dev app/main.py
```

Use synthetic, public, or explicitly authorized data only. Never commit
credentials, restricted data, local databases, or environment files.

## Making changes

- Keep changes small and focused on one issue or reviewable outcome.
- Preserve the modular API/web boundaries and existing authorization scope.
- Update accepted documentation before changing behavior that contradicts it.
- Keep documentation in English and update
  [`docs/documentation-manifest.json`](docs/documentation-manifest.json) when
  adding, removing, or moving documented files.
- When changing a PlantUML source, update its checked-in SVG companion in the
  same change. Do not hand-edit generated projections.
- Mark local-only third-party books under `docs/_local-books/` as preserved
  reference material; do not redistribute or convert them.

## Verification

Run the checks relevant to the change. Before submitting a pull request, run
the complete local gates:

```bash
npm run docs:check
npm test
npm run audit
npm run traceability
npm run traceability:requirements
```

For API changes, also run the API tests:

```bash
cd apps/api
uv run pytest
```

Record failures, unavailable checks, and environment-specific limitations
instead of describing them as passing. Run `git diff --check` before committing.

## Pull requests

1. Use a short-lived branch based on the current default branch.
2. Use a clear conventional English commit message, such as
   `fix(api): reject stale inventory versions`.
3. Describe the problem, scope, behavior change, tests, and known limitations.
4. Include documentation and migration notes when interfaces, data, or
   operational procedures change.
5. Keep commits logically separable and do not include unrelated working-tree
   files.

Reviewers should be able to reproduce the claimed validation from the commands
and evidence in the pull request.

## Security and conduct

Do not report security-sensitive details in a public issue. Use the repository
owner's private reporting channel for vulnerabilities. Be respectful,
constructive, and specific in issues, reviews, and discussions.
