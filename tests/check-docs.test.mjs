import test from "node:test";
import assert from "node:assert/strict";

import { checkNormativeMetadata } from "../scripts/check-docs.mjs";

test("accepted documents pass when all normative metadata is present", () => {
  const findings = [];
  checkNormativeMetadata(
    "/repo/docs/example.md",
    [
      "# Example",
      "- Status: Accepted",
      "- Date: 2026-12-14",
      "- Owner: Project maintainer",
      "- Scope: Example scope",
      "- Verification: `npm run docs:check`",
    ].join("\n"),
    findings,
    "docs/example.md",
  );

  assert.deepEqual(findings, []);
});

test("accepted documents report every missing normative metadata field", () => {
  const findings = [];
  checkNormativeMetadata(
    "/repo/docs/example.md",
    ["# Example", "- Status: Accepted", "- Owner: Project maintainer"].join("\n"),
    findings,
    "docs/example.md",
  );

  assert.deepEqual(
    findings.map(({ category, file, field }) => ({ category, file, field })),
    [
      { category: "normative-metadata-missing", file: "docs/example.md", field: "Date" },
      { category: "normative-metadata-missing", file: "docs/example.md", field: "Scope" },
      { category: "normative-metadata-missing", file: "docs/example.md", field: "Verification" },
    ],
  );
});

test("normative candidates report a missing status", () => {
  const findings = [];
  checkNormativeMetadata(
    "/repo/docs/documentation-policy.md",
    [
      "# Documentation Policy",
      "- Date: 2026-12-14",
      "- Owner: Project maintainer",
      "- Scope: Maintained project documentation",
      "- Verification: `npm run docs:check`",
    ].join("\n"),
    findings,
    "docs/documentation-policy.md",
  );

  assert.deepEqual(findings, [
    {
      category: "normative-metadata-missing",
      file: "docs/documentation-policy.md",
      field: "Status",
    },
  ]);
});

test("non-accepted documents are not required to carry normative metadata", () => {
  const findings = [];
  checkNormativeMetadata("/repo/docs/draft.md", "# Draft\n- Status: Draft", findings, "docs/draft.md");
  assert.deepEqual(findings, []);
});
