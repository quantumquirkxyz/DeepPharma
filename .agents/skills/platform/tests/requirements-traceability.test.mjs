import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { validate } from '../requirements-traceability.mjs';

const ROOT = process.cwd();
const fixtures = new Set();
const fixturePrefix = 'deeppharma-traceability-';
const staleFixtureAgeMs = 60 * 60 * 1000;

function removeStaleFixtures() {
  for (const entry of fs.readdirSync(os.tmpdir())) {
    if (!entry.startsWith(fixturePrefix)) continue;
    const fixture = path.join(os.tmpdir(), entry);
    const age = Date.now() - fs.statSync(fixture).mtimeMs;
    if (age > staleFixtureAgeMs) {
      fs.rmSync(fixture, { recursive: true, force: true });
    }
  }
}

function makeFixture() {
  const fixture = fs.mkdtempSync(
    path.join(os.tmpdir(), `${fixturePrefix}${process.pid}-`),
  );
  fixtures.add(fixture);
  return fixture;
}

test.before(removeStaleFixtures);

test.afterEach(() => {
  for (const fixture of fixtures) {
    fs.rmSync(fixture, { recursive: true, force: true });
    fixtures.delete(fixture);
  }
});

test('requirements traceability ledger passes and covers every requirement', () => {
  const result = validate(ROOT);
  assert.equal(result.status, 'pass', result.errors.join('\n'));
  assert.equal(result.requirements, 40);
  assert.equal(result.rows, 40);
  assert.equal(result.scenarios, result.tests);
});

test('requirements traceability rejects an orphan requirement reference', () => {
  const fixture = makeFixture();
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
  const fixture = makeFixture();
  fs.cpSync(path.join(ROOT, 'docs'), path.join(fixture, 'docs'), { recursive: true });
  const testCatalog = path.join(fixture, 'docs', 'quality', 'test-catalog.md');
  fs.writeFileSync(testCatalog, fs.readFileSync(testCatalog, 'utf8').replace('CP-CU03-01', 'CP-CU99-99'));
  const result = validate(fixture);
  assert.equal(result.status, 'fail');
  assert.ok(result.errors.some((error) => error.includes('missing catalog test CP-CU03-01')));
});

test('requirements traceability rejects upgraded or missing evidence status', () => {
  const fixture = makeFixture();
  fs.cpSync(path.join(ROOT, 'docs'), path.join(fixture, 'docs'), { recursive: true });
  const ledgerPath = path.join(fixture, 'docs', 'requirements', 'requirements-traceability.json');
  const ledger = JSON.parse(fs.readFileSync(ledgerPath, 'utf8'));
  delete ledger.requirements[0].evidenceStatus;
  fs.writeFileSync(ledgerPath, JSON.stringify(ledger, null, 2));
  const missing = validate(fixture);
  assert.ok(missing.errors.some((error) => error.includes('RF-01: missing evidenceStatus')));
  ledger.requirements[0].evidenceStatus = 'executed';
  const testCatalogPath = path.join(fixture, 'docs', 'quality', 'test-catalog.md');
  const testCatalog = fs.readFileSync(testCatalogPath, 'utf8').replace('The 87 cases are `Pending`.', 'The catalog cases have not yet run.');
  fs.writeFileSync(testCatalogPath, testCatalog);
  fs.writeFileSync(ledgerPath, JSON.stringify(ledger, null, 2));
  const upgraded = validate(fixture);
  assert.ok(upgraded.errors.some((error) => error.includes('pending catalog evidence cannot be marked executed')));
});

test('requirements traceability reports a missing source without throwing', () => {
  const fixture = makeFixture();
  fs.cpSync(path.join(ROOT, 'docs'), path.join(fixture, 'docs'), { recursive: true });
  const ledgerPath = path.join(fixture, 'docs', 'requirements', 'requirements-traceability.json');
  const ledger = JSON.parse(fs.readFileSync(ledgerPath, 'utf8'));
  ledger.requirements[0].source = ['docs/requirements/missing.md#RF-01'];
  fs.writeFileSync(ledgerPath, JSON.stringify(ledger, null, 2));
  assert.doesNotThrow(() => validate(fixture));
  const result = validate(fixture);
  assert.ok(result.errors.some((error) => error.includes('missing source file')));
});

test('requirements traceability reports missing required catalogs without throwing', () => {
  const fixture = makeFixture();
  fs.cpSync(path.join(ROOT, 'docs'), path.join(fixture, 'docs'), { recursive: true });
  fs.rmSync(path.join(fixture, 'docs', 'requirements', 'scenario-catalog.md'));
  assert.doesNotThrow(() => validate(fixture));
  const result = validate(fixture);
  assert.equal(result.status, 'fail');
  assert.ok(result.errors.some((error) => error.includes('missing required source file scenario-catalog.md')));
});

test('requirements traceability rejects scenario and test coverage removed from the ledger', () => {
  const fixture = makeFixture();
  fs.cpSync(path.join(ROOT, 'docs'), path.join(fixture, 'docs'), { recursive: true });
  const ledgerPath = path.join(fixture, 'docs', 'requirements', 'requirements-traceability.json');
  const ledger = JSON.parse(fs.readFileSync(ledgerPath, 'utf8'));
  for (const row of ledger.requirements.filter((candidate) => candidate.useCases.includes('CU-01'))) {
    row.scenarios = row.scenarios.slice(1);
    row.tests = row.tests.slice(1);
  }
  fs.writeFileSync(ledgerPath, JSON.stringify(ledger, null, 2));
  const result = validate(fixture);
  assert.ok(result.errors.some((error) => error.includes('scenario missing from ledger: ESC-CU01-01')));
  assert.ok(result.errors.some((error) => error.includes('test missing from ledger: CP-CU01-01')));
});

test('requirements traceability rejects scenario and test pairs swapped between rows', () => {
  const fixture = makeFixture();
  fs.cpSync(path.join(ROOT, 'docs'), path.join(fixture, 'docs'), { recursive: true });
  const ledgerPath = path.join(fixture, 'docs', 'requirements', 'requirements-traceability.json');
  const ledger = JSON.parse(fs.readFileSync(ledgerPath, 'utf8'));
  const first = ledger.requirements.find((row) => row.useCases.includes('CU-01'));
  const second = ledger.requirements.find((row) => row.useCases.includes('CU-02'));
  [first.tests, second.tests] = [second.tests, first.tests];
  fs.writeFileSync(ledgerPath, JSON.stringify(ledger, null, 2));
  const result = validate(fixture);
  assert.equal(result.status, 'fail');
  assert.ok(result.errors.some((error) => error.includes('scenario ESC-CU01-01 must link to CP-CU01-01')));
});

test('requirements traceability rejects tests reordered within a row', () => {
  const fixture = makeFixture();
  fs.cpSync(path.join(ROOT, 'docs'), path.join(fixture, 'docs'), { recursive: true });
  const ledgerPath = path.join(fixture, 'docs', 'requirements', 'requirements-traceability.json');
  const ledger = JSON.parse(fs.readFileSync(ledgerPath, 'utf8'));
  const row = ledger.requirements.find((candidate) => candidate.useCases.includes('CU-01'));
  [row.tests[0], row.tests[1]] = [row.tests[1], row.tests[0]];
  fs.writeFileSync(ledgerPath, JSON.stringify(ledger, null, 2));
  const result = validate(fixture);
  assert.ok(result.errors.some((error) => error.includes('scenario ESC-CU01-01 must be paired positionally with CP-CU01-01')));
});

test('requirements traceability rejects duplicate catalog pairs', () => {
  const fixture = makeFixture();
  fs.cpSync(path.join(ROOT, 'docs'), path.join(fixture, 'docs'), { recursive: true });
  const scenarioPath = path.join(fixture, 'docs', 'requirements', 'scenario-catalog.md');
  const scenarioText = fs.readFileSync(scenarioPath, 'utf8');
  fs.writeFileSync(scenarioPath, scenarioText.replace(
    '| ESC-CU03-01 | CU-03 | Main | Successful scheduled generation | CP-CU03-01 |',
    '| ESC-CU03-01 | CU-03 | Main | Successful scheduled generation | CP-CU03-01 |\n| ESC-CU03-01 | CU-03 | Main | Successful scheduled generation | CP-CU03-01 |',
  ));
  const result = validate(fixture);
  assert.ok(result.errors.some((error) => error.includes('duplicate catalog scenario: ESC-CU03-01')));
});

test('requirements traceability rejects conflated ERROR and VACIO states', () => {
  const fixture = makeFixture();
  fs.cpSync(path.join(ROOT, 'docs'), path.join(fixture, 'docs'), { recursive: true });
  const testCatalogPath = path.join(fixture, 'docs', 'quality', 'test-catalog.md');
  const testCatalog = fs.readFileSync(testCatalogPath, 'utf8')
    .replace('`ERROR` | `ESC-CU04-03`, `ESC-CU04-06`', '`ERROR` | `ESC-CU04-02`, `ESC-CU04-03`, `ESC-CU04-06`');
  fs.writeFileSync(testCatalogPath, testCatalog);
  const result = validate(fixture);
  assert.ok(result.errors.some((error) => error.includes('conflated between ERROR and VACIO')));
});

test('requirements traceability rejects duplicate continuity-state rows', () => {
  const fixture = makeFixture();
  fs.cpSync(path.join(ROOT, 'docs'), path.join(fixture, 'docs'), { recursive: true });
  const testCatalogPath = path.join(fixture, 'docs', 'quality', 'test-catalog.md');
  const testCatalog = fs.readFileSync(testCatalogPath, 'utf8')
    .replace(
      '| `VACIO` | `ESC-CU04-02` | Focused empty-state coverage exists; academic acceptance remains pending |',
      '| `VACIO` | `ESC-CU04-02` | Focused empty-state coverage exists; academic acceptance remains pending |\n| `VACIO` | `ESC-CU04-02` | Duplicate state fixture |',
    );
  fs.writeFileSync(testCatalogPath, testCatalog);
  const result = validate(fixture);
  assert.ok(result.errors.some((error) => error.includes('duplicate continuity state row: VACIO')));
});

test('requirements traceability rejects duplicate ledger scenario and test IDs', () => {
  const fixture = makeFixture();
  fs.cpSync(path.join(ROOT, 'docs'), path.join(fixture, 'docs'), { recursive: true });
  const ledgerPath = path.join(fixture, 'docs', 'requirements', 'requirements-traceability.json');
  const ledger = JSON.parse(fs.readFileSync(ledgerPath, 'utf8'));
  ledger.requirements[0].scenarios.push(ledger.requirements[0].scenarios[0]);
  ledger.requirements[0].tests.push(ledger.requirements[0].tests[0]);
  fs.writeFileSync(ledgerPath, JSON.stringify(ledger, null, 2));
  const result = validate(fixture);
  assert.ok(result.errors.some((error) => error.includes('duplicate ledger scenario')));
  assert.ok(result.errors.some((error) => error.includes('duplicate ledger test')));
});

test('requirements traceability reports a missing ledger without throwing', () => {
  const fixture = makeFixture();
  fs.cpSync(path.join(ROOT, 'docs'), path.join(fixture, 'docs'), { recursive: true });
  fs.rmSync(path.join(fixture, 'docs', 'requirements', 'requirements-traceability.json'));
  assert.doesNotThrow(() => validate(fixture));
  const result = validate(fixture);
  assert.equal(result.status, 'fail');
  assert.ok(result.errors.some((error) => error.includes('missing required source file requirements-traceability.json')));
});

test('requirements traceability rejects ADR coverage removed from the ledger', () => {
  const fixture = makeFixture();
  fs.cpSync(path.join(ROOT, 'docs'), path.join(fixture, 'docs'), { recursive: true });
  const ledgerPath = path.join(fixture, 'docs', 'requirements', 'requirements-traceability.json');
  const ledger = JSON.parse(fs.readFileSync(ledgerPath, 'utf8'));
  const row = ledger.requirements.find((candidate) => candidate.id === 'RF-02');
  row.adrs = row.adrs.filter((adr) => adr !== 'ADR-005');
  fs.writeFileSync(ledgerPath, JSON.stringify(ledger, null, 2));
  const result = validate(fixture);
  assert.ok(result.errors.some((error) => error.includes('ADR missing from ledger: ADR-005')));
});

test('requirements traceability scans ADR references in requirement sources', () => {
  const fixture = makeFixture();
  fs.cpSync(path.join(ROOT, 'docs'), path.join(fixture, 'docs'), { recursive: true });
  const functionalPath = path.join(fixture, 'docs', 'requirements', 'functional-requirements.md');
  fs.appendFileSync(functionalPath, '\nADR-057 is required for this source fixture.\n');
  const ledgerPath = path.join(fixture, 'docs', 'requirements', 'requirements-traceability.json');
  const ledger = JSON.parse(fs.readFileSync(ledgerPath, 'utf8'));
  for (const row of ledger.requirements) row.adrs = row.adrs.filter((adr) => adr !== 'ADR-057');
  fs.writeFileSync(ledgerPath, JSON.stringify(ledger, null, 2));
  const result = validate(fixture);
  assert.ok(result.errors.some((error) => error.includes('ADR missing from ledger: ADR-057')));
});

test('requirements traceability scans ADR references in acceptance sources', () => {
  const fixture = fs.mkdtempSync(path.join(os.tmpdir(), 'deeppharma-traceability-'));
  fs.cpSync(path.join(ROOT, 'docs'), path.join(fixture, 'docs'), { recursive: true });
  const ledgerPath = path.join(fixture, 'docs', 'requirements', 'requirements-traceability.json');
  const ledger = JSON.parse(fs.readFileSync(ledgerPath, 'utf8'));
  for (const row of ledger.requirements) {
    row.adrs = row.adrs.filter((adr) => !['ADR-026', 'ADR-029'].includes(adr));
  }
  fs.writeFileSync(ledgerPath, JSON.stringify(ledger, null, 2));
  const result = validate(fixture);
  assert.ok(result.errors.some((error) => error.includes('ADR missing from ledger: ADR-026')));
  assert.ok(result.errors.some((error) => error.includes('ADR missing from ledger: ADR-029')));
});
