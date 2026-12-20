# Grill With Docs: Open Source Documentation Foundation

## Objective

Rebuild DeepPharma documentation from an Open Source software-engineering foundation, removing academic authority and reconstructing normative context, ADRs, documentation architecture, ownership, lifecycle, and validation rules.

## Decisions

- The primary audience is Open Source developers and contributors.
- Diataxis is the base information architecture.
- English is the normative documentation language.
- Current ADRs will be deleted and rebuilt from zero.
- Existing technical documents will be individually classified as rewrite, keep, remove, or replace.
- Normative documentation takes precedence over implementation.
- Only `Accepted` documents are normative.
- Third-party books remain local-only under `docs/_local-books/`.
- The first deliverable is the Documentation Foundation Package.

## Documentation Foundation Package

1. Refined `CONTEXT.md`.
2. Documentation policy and information architecture.
3. New `docs/README.md`.
4. New ADR policy and empty `docs/decisions/README.md`.
5. Normative status and ownership rules.
6. Updated documentation validator specification.
7. Migration inventory for every current document.

## Residual risks

- Rebuilding ADRs may discard constraints still required by the implementation.
- Temporary divergence may exist between code and new normative documentation.
- Existing technical documents still require classification.
- Validator policy requires refinement for historical informational findings.
- Local-only books must remain excluded from Git.

## Next consumer

The documentation architecture and implementation workflow should create the Documentation Foundation Package, then request review before rebuilding ADRs and area documentation.
