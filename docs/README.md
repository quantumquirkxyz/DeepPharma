# DeepPharma Documentation

This directory contains the maintained documentation for DeepPharma. It is
written for open source contributors and uses English as its normative language.

## Start here

1. Read [`../README.md`](../README.md) for the project overview and local setup.
2. Read [`../CONTEXT.md`](../CONTEXT.md) for identity, scope, and authority.
3. Open only the area needed for the task below.

## Documentation modes

| Need | Location |
|---|---|
| Understand identity, scope, vocabulary, and limits | [`../CONTEXT.md`](../CONTEXT.md) |
| Review a difficult-to-reverse decision | [`decisions/`](decisions/) |
| Understand the current runtime shape | [`reference/architecture.md`](reference/architecture.md) |
| Use an API or configuration contract | [`reference/`](reference/) |
| Run, recover, or troubleshoot locally | [`operations/`](operations/) |
| Review checks, evidence, and known limits | [`quality/`](quality/) |

The stable lookup surface is [`reference/`](reference/README.md). It contains
consumer-facing API and configuration contracts.

## Authority model

`CONTEXT.md`, accepted decisions, accepted contracts, and accepted operations or
quality policies are normative. Reports and drafts cannot override them.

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
