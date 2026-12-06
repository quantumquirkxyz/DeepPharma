import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFile } from "node:fs/promises";
import test from "node:test";

const fixturePath = "docs/architecture/fixtures/layered-execution-plane.json";
const validator = "scripts/validate-layered-execution-plane.mjs";

test("layered execution-plane fixture validates", () => {
  const output = execFileSync(process.execPath, [validator, fixturePath], {
    encoding: "utf8",
  });
  assert.match(output, /validated 6 layer-direction cases/);
});

test("forbidden dependency directions fail the fixture contract", async () => {
  const fixture = JSON.parse(await readFile(fixturePath, "utf8"));
  const forbidden = fixture.cases.filter(({ expected }) => expected === false);
  assert.equal(forbidden.length, 3);
  assert.deepEqual(
    forbidden.map(({ from, to }) => `${from}->${to}`),
    ["domain->infrastructure", "domain->presentation", "infrastructure->application"],
  );
});
