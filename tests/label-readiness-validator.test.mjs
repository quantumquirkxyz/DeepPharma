import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

const root = path.resolve(new URL('..', import.meta.url).pathname);
const validator = path.join(root, 'docs', 'reference', 'agents', 'label-readiness-validator.mjs');
const checkpoint = path.join(root, '.reports', 'checkpoints', 'label-readiness-validator-20261127.json');

function runValidator(item) {
  const tmp = path.join(root, 'tests', '.tmp-validator-item.json');
  fs.writeFileSync(tmp, JSON.stringify(item, null, 2));
  try {
    const result = spawnSync(process.execPath, [validator, tmp], { encoding: 'utf8' });
    return { status: result.status, output: JSON.parse(result.stdout || '{}') };
  } finally {
    fs.unlinkSync(tmp);
  }
}

const report = JSON.parse(fs.readFileSync(checkpoint, 'utf8'));

test('label-readiness validator accepts a ready ticket fixture', () => {
  const fixture = report.fixtures.find(f => f.id === 'ticket-ready');
  assert.ok(fixture, 'ticket-ready fixture exists');
  const { status, output } = runValidator(fixture);
  assert.equal(status, 0, `validator should exit 0 for valid fixture, got ${status}`);
  assert.equal(output.valid, true, 'ready ticket should be valid');
  assert.deepEqual(output.errors, [], 'ready ticket should have no errors');
});

test('label-readiness validator rejects missing risk and unresolved blocker', () => {
  const fixture = report.fixtures.find(f => f.id === 'ticket-missing-risk-and-blocked');
  assert.ok(fixture, 'ticket-missing-risk-and-blocked fixture exists');
  const { status, output } = runValidator(fixture);
  assert.equal(status, 1, `validator should exit 1 for invalid fixture, got ${status}`);
  assert.equal(output.valid, false, 'ticket with missing risk and unresolved blocker should be invalid');
  assert.deepEqual(output.errors, fixture.expected.errors, 'errors should match fixture expected');
});

test('label-readiness validator rejects subspec without native parent relation', () => {
  const fixture = report.fixtures.find(f => f.id === 'subspec-text-only-parent');
  assert.ok(fixture, 'subspec-text-only-parent fixture exists');
  const { status, output } = runValidator(fixture);
  assert.equal(status, 1, `validator should exit 1 for invalid fixture, got ${status}`);
  assert.equal(output.valid, false, 'subspec without native parent should be invalid');
  assert.deepEqual(output.errors, fixture.expected.errors, 'errors should match fixture expected');
});

test('validator emits a report even on failure', () => {
  const fixture = report.fixtures.find(f => f.id === 'ticket-missing-risk-and-blocked');
  const { output } = runValidator(fixture);
  assert.ok(output.id, 'report includes id');
  assert.ok(output.level, 'report includes level');
  assert.ok(Array.isArray(output.errors), 'report includes errors array');
  assert.ok(Array.isArray(output.warnings), 'report includes warnings array');
  assert.ok(Array.isArray(output.rules), 'report includes rules array');
});
