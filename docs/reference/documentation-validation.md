# Documentation Validation

- Status: Accepted
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: Automated validation of maintained project documentation
- Verification: `npm run docs:check` runs the blocking documentation gate.

## Blocking checks

Continuous integration must fail when it finds:

- broken local links;
- a stale or incomplete documentation manifest;
- an unindexed accepted decision;
- a normative document without owner, status, date, scope, or verification;
- research-source paths in the active documentation tree;
- duplicate normative authority;
- an invalid `CONTEXT.md`;
- manually modified generated documentation artifacts.

Informational audits may report legacy vocabulary, missing optional indexes, or
non-normative status values, but they must not be presented as successful
normative validation.

## Required commands

```bash
npm run docs:check
```

The validator must be deterministic and reproducible in a clean checkout.
