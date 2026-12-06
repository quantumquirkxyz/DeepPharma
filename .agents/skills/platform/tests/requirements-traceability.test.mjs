import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { validate } from '../requirements-traceability.mjs';

const ROOT = process.cwd();

test('requirements traceability ledger passes and covers every requirement', () => {
  const result = validate(ROOT);
  assert.equal(result.status, 'pass', result.errors.join('\n'));
  assert.equal(result.requirements, 40);
  assert.equal(result.rows, 40);
  assert.equal(result.scenarios, result.tests);
});

test('requirements traceability rejects an orphan requirement reference', () => {
  const fixture = fs.mkdtempSync(path.join(os.tmpdir(), 'deeppharma-traceability-'));
  fs.cpSync(path.join(ROOT, 'docs'), path.join(fixture, 'docs'), { recursive: true });
  const ledgerPath = path.join(fixture, 'docs', 'requirements', 'requirements-traceability.json');
  const ledger = JSON.parse(fs.readFileSync(ledgerPath, 'utf8'));
  ledger.requirements[0].scenarios = ['ESC-CU99-99'];
  fs.writeFileSync(ledgerPath, JSON.stringify(ledger, null, 2));
  const result = validate(fixture);
  assert.equal(result.status, 'fail');
  assert.ok(result.errors.some((error) => error.includes('orphan scenario ESC-CU99-99')));
});

test('requirements traceability rejects a catalog scenario without its test', () => {
  const fixture = fs.mkdtempSync(path.join(os.tmpdir(), 'deeppharma-traceability-'));
  fs.cpSync(path.join(ROOT, 'docs'), path.join(fixture, 'docs'), { recursive: true });
  const testCatalog = path.join(fixture, 'docs', 'quality', 'test-catalog.md');
  fs.writeFileSync(testCatalog, fs.readFileSync(testCatalog, 'utf8').replace('CP-CU03-01', 'CP-CU99-99'));
  const result = validate(fixture);
  assert.equal(result.status, 'fail');
  assert.ok(result.errors.some((error) => error.includes('missing catalog test CP-CU03-01')));
});
