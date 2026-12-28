import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import { temporaryDirectory } from '../../../../tests/helpers/runtime-paths.mjs';

function run(args) {
  return spawnSync('node', args, { encoding: 'utf8' });
}

test('scenario evaluator passes on repository fixtures', () => {
  const result = run(['.agents/skills/platform/evaluate-scenarios.mjs']);
  assert.equal(result.status, 0, result.stderr || result.stdout);
  const payload = JSON.parse(result.stdout);
  assert.equal(payload.status, 'pass');
  assert.equal(payload.scenarios, 8);
});

test('semantic audit passes without warnings or errors', () => {
  const result = run(['.agents/skills/platform/audit-semantics.mjs']);
  assert.equal(result.status, 0, result.stderr || result.stdout);
  const payload = JSON.parse(result.stdout);
  assert.equal(payload.status, 'pass');
  assert.strictEqual(payload.errors.length, 0, `Unexpected errors: ${JSON.stringify(payload.errors)}`);
  assert.deepStrictEqual(payload.warnings, [], `Unexpected warnings: ${JSON.stringify(payload.warnings)}`);
});

test('sync bundle defaults to dry-run', () => {
  const target = temporaryDirectory('quirk-sync-test-');
  const result = run(['.agents/skills/platform/sync-bundle.mjs', target]);
  assert.equal(result.status, 0, result.stderr || result.stdout);
  const payload = JSON.parse(result.stdout);
  assert.equal(payload.mode, 'dry-run');
  assert.equal(fs.existsSync(`${target}/.agents`), false);
});
