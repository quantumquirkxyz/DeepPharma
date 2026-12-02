# Artifact provenance validation

This seam validates that a JSON artifact was built from the sources
declared and that those sources did not change after producing it. It is a
integrity and traceability validation; does not certify the quality of the content,
clinical validity nor institutional integration.

## Minimum contract

The artifact must include:

```json
{
  "sourceArtifacts": ["docs/requirements/example.md"],
  "sourceDigests": {
    "docs/requirements/example.md": "sha256:<64 lowercase hexadecimal characters>"
  }
}
```

Each reference must be a relative path to the repository. The route cannot
escape from the root by`..`, must exist as a regular file and must have
a corresponding entry in`sourceDigests`. Validator calculates SHA-256
on the current bytes and compares the result with the declared digest.

## Use

From the root of the repository:

```bash
python3 -m json.tool .agents/skills/platform/artifacts/requirements/mvp-inventory-risk-final.json
python3 .agents/skills/platform/artifacts/validate_provenance.py \
  .agents/skills/platform/artifacts/requirements/mvp-inventory-risk-final.json \
  --root . \
  --report .agents/skills/platform/artifacts/provenance/validation-report.json
```

The command returns code`0`only when all references pass.
The states`invalid`and`failed`are preserved in the output and in the report,
so that a partial failure is auditable and is not confused with an execution
successful.

## Traceability and limits

- Requirement: Parent Spec #2 → Sub-Spec #7 → Ticket #25.
- Criteria:AC-01–AC-14, specifically artifact integrity, state of
validation and reproducible evidence.
- Expected evidence:`validation-report.json`and the output of
  `python3 -m json.tool`.
- Out of scope: unrelated refactorings, institutional data,
production certification, clinical claims and modifications of
artifacts when validation fails.
- Residual risk: SHA-256 tests accidental or deliberate integrity of the
content, but does not prove who produced the artifact or that the source is
correct. The signature/authenticationof the producer is outside this slice.
