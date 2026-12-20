# DeepPharma Documentation Refinement

## Objective

Refine the project documentation into a concise, contributor-oriented open source documentation system.

## Confirmed decisions

- Refine the current `CONTEXT.md` as an exhaustive orientation document without duplicating complete contracts or procedures.
- DeepPharma is the only product identity; remove literal references to Quirk Skills from product context.
- Reduce and merge the active documentation tree by contributor purpose.
- Completely rewrite the ADR series with new, refined content.
- Keep a document only when it helps contributors understand, execute, verify, or operate DeepPharma.

## Scope

Update `CONTEXT.md`, `README.md`, documentation indexes, ADRs, and migration inventory. Remove academic framing, vague documents, duplicate requirements, and unconsumed historical material while preserving traceability and accepted decisions.

## Next consumer

`docs-management` should inventory every active document, assign keep/merge/rewrite/retire destinations, then run the documentation validation gate.
