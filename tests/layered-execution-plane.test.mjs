import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtemp, readFile, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import test from "node:test";

const fixturePath = "docs/architecture/fixtures/layered-execution-plane.json";
const validator = "scripts/validate-layered-execution-plane.mjs";

test("layered execution-plane fixture validates", () => {
  const output = execFileSync(process.execPath, [validator, fixturePath], {
    encoding: "utf8",
  });
  assert.match(output, /validated 6 layer-direction cases/);
});

test("forbidden dependency directions fail the validator", async () => {
  const fixture = JSON.parse(await readFile(fixturePath, "utf8"));
  const forbidden = fixture.cases.find(({ expected }) => expected === false);
  assert.ok(forbidden);

  const invalidFixture = {
    ...fixture,
    allowedDirections: [
      ...fixture.allowedDirections,
      [forbidden.from, forbidden.to],
    ],
  };
  const directory = await mkdtemp(path.join(tmpdir(), "layered-execution-plane-"));
  const invalidPath = path.join(directory, "invalid.json");
  await writeFile(invalidPath, JSON.stringify(invalidFixture));

  try {
    assert.throws(
      () => execFileSync(process.execPath, [validator, invalidPath], { encoding: "utf8" }),
      (error) => error.status === 1,
    );
  } finally {
    await rm(directory, { recursive: true, force: true });
  }
});
