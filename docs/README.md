# DeepPharma Documentation

This directory contains the maintained technical documentation for the
DeepPharma Open Source project. The normative language is English.

## Start here

1. Read [`../README.md`](../README.md) for the project overview and local setup.
2. Read [`../CONTEXT.md`](../CONTEXT.md) for identity, scope, and authority.
3. Choose a documentation mode below.

## Documentation modes

| Need | Location |
|---|---|
| Learn the project through a guided outcome | [`tutorials/`](tutorials/) |
| Complete a specific task | [`guides/`](guides/) |
| Use a stable contract or configuration | [`reference/`](reference/) |
| Understand a concept or trade-off | [`explanation/`](explanation/) |
| Understand the current technical design | [`architecture/`](architecture/) |
| Review an accepted technical decision | [`decisions/`](decisions/) |
| Operate, recover, or troubleshoot the system | [`operations/`](operations/) |
| Review verification and release evidence | [`quality/`](quality/) |

The stable lookup surface is [`reference/`](reference/README.md). Use its API
index for consumer-facing route and error contracts.

## Authority model

`CONTEXT.md`, accepted decisions, accepted contracts, accepted requirements,
and accepted security or operations policies are normative. Tutorials, guides,
explanations, reports, and drafts are informative and cannot override them.

## Documentation policy

- All persisted documentation is written in English.
- Every normative document declares an owner, status, date, scope, and
  verification method.
- Changes are reviewed through Pull Requests.
- Incompatible changes include impact, migration, and rollback information.
- Third-party books remain local-only under `docs/_local-books/` and are not
  project documentation.
- Run `npm run docs:check` before submitting documentation changes.

## Foundation documents

- [`documentation-policy.md`](documentation-policy.md)
- [`documentation-migration-inventory.md`](documentation-migration-inventory.md)
- [`decisions/README.md`](decisions/README.md)
- [`reference/documentation-validation.md`](reference/documentation-validation.md)
