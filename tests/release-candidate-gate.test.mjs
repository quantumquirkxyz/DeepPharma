import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { spawnSync } from 'node:child_process';

const root = path.resolve(import.meta.dirname, '..');
const script = path.join(root, 'scripts/release-candidate-gate.mjs');

test('release gate is fail-closed when evidence is pending', () => {
  const result = spawnSync(process.execPath, [script, '--no-run', '--no-write'], {
    cwd: root,
    encoding: 'utf8',
  });
  assert.equal(result.status, 1);
  const artifact = JSON.parse(result.stdout);
  assert.equal(artifact.status, 'blocked');
  assert.equal(artifact.decision.automaticProductionEffect, false);
  assert.ok(artifact.decision.blockers.length > 0);
});

test(
  'release gate records executable and output provenance',
  { skip: process.env.RELEASE_GATE_ROOT_TESTS === '1' },
  () => {
    // The embedded full-gate run must not recurse through this integration test.
    // It also must not inherit the browser runtime library path of an outer gate
    // run: nested E2E checks would otherwise execute in full and blow this
    // spawn's timeout, failing root-tests for an environmental reason.
    const env = { ...process.env };
    delete env.PLAYWRIGHT_RUNTIME_LIBS;
    const result = spawnSync(process.execPath, [script, '--no-write'], {
      cwd: root,
      encoding: 'utf8',
      timeout: 300000,
      env,
    });
    const artifact = JSON.parse(result.stdout);
    assert.ok(artifact.checks.length > 0);
    for (const check of artifact.checks) {
      assert.ok(Array.isArray(check.command));
      assert.match(check.outputDigest, /^sha256:/);
      assert.ok(check.cwd === root || check.cwd.startsWith(`${root}${path.sep}`));
    }
  },
);
