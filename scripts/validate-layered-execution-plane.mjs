#!/usr/bin/env node

import { readFile } from "node:fs/promises";

const fixturePath =
  process.argv[2] ?? "docs/architecture/fixtures/layered-execution-plane.json";
const fixture = JSON.parse(await readFile(fixturePath, "utf8"));
const layers = new Set(fixture.layers);
const allowed = new Set(fixture.allowedDirections.map(([from, to]) => `${from}->${to}`));
const failures = [];

for (const [index, testCase] of fixture.cases.entries()) {
  if (!layers.has(testCase.from) || !layers.has(testCase.to)) {
    failures.push(`case ${index} references an unknown layer`);
    continue;
  }
  const actual = allowed.has(`${testCase.from}->${testCase.to}`);
  if (actual !== testCase.expected) {
    failures.push(`${testCase.name}: expected ${testCase.expected}, got ${actual}`);
  }
}

if (failures.length > 0) {
  console.error(failures.join("\n"));
  process.exitCode = 1;
} else {
  console.log(`validated ${fixture.cases.length} layer-direction cases`);
}
