#!/usr/bin/env node

import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

const ROOT = process.cwd();
const REQUIRED_FIELDS = [
  'source',
  'owner',
  'actors',
  'criterion',
  'evidencePlan',
  'status',
  'useCases',
  'scenarios',
  'tests',
  'adrs',
];

function fileExistsWithPrefix(directory, prefix) {
  return fs.readdirSync(directory).some((name) => name.startsWith(prefix) && name.endsWith('.md'));
}

function validate(root = ROOT) {
  const errors = [];
  const ledgerPath = path.join(root, 'docs', 'requirements', 'requirements-traceability.json');
  const functionalPath = path.join(root, 'docs', 'requirements', 'functional-requirements.md');
  const nonFunctionalPath = path.join(root, 'docs', 'requirements', 'non-functional-requirements.md');
  const scenarioPath = path.join(root, 'docs', 'requirements', 'scenario-catalog.md');
  const testPath = path.join(root, 'docs', 'quality', 'test-catalog.md');
  const adrDir = path.join(root, 'docs', 'adr');
  const requirementIds = new Set(
    [functionalPath, nonFunctionalPath]
      .flatMap((file) => [...fs.readFileSync(file, 'utf8').matchAll(/\b(?:RF|RNF)-\d{2}\b/g)].map((match) => match[0])),
  );
  const scenarioText = fs.readFileSync(scenarioPath, 'utf8');
  const testText = fs.readFileSync(testPath, 'utf8');
  const scenarioPairs = [...scenarioText.matchAll(/\b(ESC-CU\d{2}-\d{2})\b[^\n]*?\b(CP-CU\d{2}-\d{2})\b/g)].map((match) => [match[1], match[2]]);
  const testIds = new Set([...testText.matchAll(/\bCP-CU\d{2}-\d{2}\b/g)].map((match) => match[0]));
  const scenarios = new Set(scenarioPairs.map(([scenario]) => scenario));
  const ledger = JSON.parse(fs.readFileSync(ledgerPath, 'utf8'));
  const rows = Array.isArray(ledger.requirements) ? ledger.requirements : [];
  const seen = new Set();

  for (const id of requirementIds) {
    const row = rows.find((candidate) => candidate?.id === id);
    if (!row) errors.push(`missing requirement row: ${id}`);
  }
  for (const row of rows) {
    if (!row || typeof row.id !== 'string') {
      errors.push('row without a string id');
      continue;
    }
    if (seen.has(row.id)) errors.push(`duplicate requirement row: ${row.id}`);
    seen.add(row.id);
    for (const field of REQUIRED_FIELDS) {
      const value = row[field];
      if (value === undefined || value === null || value === '' || (Array.isArray(value) && value.length === 0)) {
        errors.push(`${row.id}: missing ${field}`);
      }
    }
    if (!requirementIds.has(row.id)) errors.push(`${row.id}: orphan requirement id`);
    for (const source of row.source ?? []) {
      const [relative, anchor] = String(source).split('#');
      if (!fs.existsSync(path.join(root, relative))) errors.push(`${row.id}: missing source file ${relative}`);
      if (!anchor || !fs.readFileSync(path.join(root, relative), 'utf8').includes(anchor)) {
        errors.push(`${row.id}: source does not cite ${anchor ?? '(no anchor)'}`);
      }
    }
    for (const useCase of row.useCases ?? []) {
      if (!fileExistsWithPrefix(path.join(root, 'docs', 'requirements', 'use-cases'), `${useCase}.`)) {
        errors.push(`${row.id}: orphan use case ${useCase}`);
      }
    }
    for (const scenario of row.scenarios ?? []) {
      if (!scenarios.has(scenario)) errors.push(`${row.id}: orphan scenario ${scenario}`);
    }
    for (const test of row.tests ?? []) {
      if (!testIds.has(test)) errors.push(`${row.id}: orphan test ${test}`);
    }
    for (const adr of row.adrs ?? []) {
      if (!fileExistsWithPrefix(adrDir, `${adr}-`)) errors.push(`${row.id}: orphan ADR ${adr}`);
    }
  }
  for (const [scenario, test] of scenarioPairs) {
    if (!testIds.has(test)) errors.push(`${scenario}: missing catalog test ${test}`);
  }
  for (const test of testIds) {
    if (!scenarioPairs.some(([, paired]) => paired === test)) errors.push(`orphan catalog test ${test}`);
  }
  for (const id of requirementIds) {
    if (!rows.some((row) => row?.id === id)) errors.push(`unmapped requirement ${id}`);
  }

  const payload = {
    status: errors.length === 0 ? 'pass' : 'fail',
    ledger: path.relative(root, ledgerPath),
    requirements: requirementIds.size,
    rows: rows.length,
    scenarios: scenarios.size,
    tests: testIds.size,
    ledgerDigest: `sha256:${crypto.createHash('sha256').update(fs.readFileSync(ledgerPath)).digest('hex')}`,
    errors,
  };
  return payload;
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const payload = validate();
  console.log(process.argv.includes('--json') ? JSON.stringify(payload, null, 2) : `${payload.status}: ${payload.errors.length} error(s)`);
  process.exitCode = payload.status === 'pass' ? 0 : 1;
}

export { validate };
