# DocsKnowledgeBaseArtifact — DeepPharma

**Identifier:** `deep-pharma-docs`  
**Owner:** DeepPharma team  
**Manifest:** [`docs/README.md`](../../../../../docs/README.md)  
**Source register:** [`docs/sources/source-register.md`](../../../../../docs/sources/source-register.md)

## Information architecture

- Level 0 navigation: `docs/README.md`.
- Academic theory and source navigation: `docs/academic/`.
- Assignment deliverables: `docs/follow-ups/`.
- Domain requirements: `docs/requirements/`.
- Object-oriented analysis: `docs/analysis/`.
- UML design: `docs/design/`.
- Architecture: `docs/architecture/` and `docs/adr/`.
- Quality and operations: `docs/quality/`, `docs/security/`, `docs/operations/`.
- Future implementation: `docs/spec/` and `docs/implementation/`.

## Curation decisions

1. Binary academic sources remain in `docs/academic_docs/`.
2. Books remain in their original binary format under `books/`; they are not
   converted to Markdown.
3. Course sources are grouped into `official/`, `course-materials/`,
   `feedback/`, and `supplementary/`.
4. Markdown knowledge pages summarize and route; they do not replace source
   files.
5. Academic deliverables remain separate from the code implementation.

## Validation evidence

- Source folders were normalized without deleting source content.
- The three follow-up documents are reachable from the Follow-ups index.
- Source paths in the register point to the normalized academic source layout.
- The repository contains no credentials or private URLs in the new pages.
- Review trigger: academic feedback, source replacement, requirement change, or
  architecture decision change.
