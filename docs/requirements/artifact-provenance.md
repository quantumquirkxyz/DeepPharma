# Artifact provenance validation

This seam validates that a JSON artifact was built from the declared sources
and that those sources did not change after the artifact was produced. It is an
integrity and traceability validation; it does not certify content quality,
clinical validity, or organization-provided integration.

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

Each reference must be a relative path to the repository. The path cannot
escape the root using `..`, must exist as a regular file, and must have
a corresponding entry in `sourceDigests`. The validator calculates SHA-256
over the current bytes and compares the result with the declared digest.

## Use

From the root of the repository:

```bash
python3 -m json.tool .agents/skills/platform/artifacts/requirements/mvp-inventory-risk-final.json
python3 .agents/skills/platform/artifacts/validate_provenance.py \
  .agents/skills/platform/artifacts/requirements/mvp-inventory-risk-final.json \
  --root . \
  --report .agents/skills/platform/artifacts/provenance/validation-report.json
```

The command returns code `0` only when all references pass.
The states `invalid` and `failed` are preserved in the output and in the report,
so that a partial failure is auditable and is not confused with an execution
that succeeded.

## Traceability and limits

- Requirement: Parent Spec #2 → Sub-Spec #7 → Ticket #25.
- Criteria: AC-01–AC-14, specifically artifact integrity, validation state,
  and reproducible evidence.
- Expected evidence: `validation-report.json` and the output of
  `python3 -m json.tool`.
- Out of scope: unrelated refactorings, organization data,
  production certification, clinical claims, and modifications of
  artifacts when validation fails.
- Residual risk: SHA-256 tests the accidental or deliberate integrity of the
  content, but does not prove who produced the artifact or that the source is
  correct. The producer's signature/authentication is outside this slice.
