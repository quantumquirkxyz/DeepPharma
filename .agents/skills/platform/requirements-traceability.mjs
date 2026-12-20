#!/usr/bin/env node

import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = process.cwd();
const REQUIRED_FIELDS = [
  'source',
  'owner',
  'actors',
  'criterion',
  'evidencePlan',
  'status',
  'evidenceStatus',
  'useCases',
  'scenarios',
  'tests',
  'decisions',
];

function fileExistsWithPrefix(directory, prefix) {
  try {
    return fs.readdirSync(directory).some((name) => name.startsWith(prefix) && name.endsWith('.md'));
  } catch {
    return false;
  }
}

function validate(root = ROOT) {
  const errors = [];
  const readRequired = (file, label) => {
    try {
      return fs.readFileSync(file, 'utf8');
    } catch {
      errors.push(`missing required source file ${label}`);
      return '';
    }
  };
  const ledgerPath = path.join(root, 'docs', 'requirements', 'requirements-traceability.json');
  const functionalPath = path.join(root, 'docs', 'requirements', 'functional-requirements.md');
  const nonFunctionalPath = path.join(root, 'docs', 'requirements', 'non-functional-requirements.md');
  const scenarioPath = path.join(root, 'docs', 'requirements', 'scenario-catalog.md');
  const testPath = path.join(root, 'docs', 'quality', 'test-catalog.md');
  const matrixPath = path.join(root, 'docs', 'requirements', 'traceability-matrix.md');
  const decisionDir = path.join(root, 'docs', 'decisions');
  const functionalText = readRequired(functionalPath, 'functional-requirements.md');
  const nonFunctionalText = readRequired(nonFunctionalPath, 'non-functional-requirements.md');
  const scenarioText = readRequired(scenarioPath, 'scenario-catalog.md');
  const testText = readRequired(testPath, 'test-catalog.md');
  const matrixText = readRequired(matrixPath, 'traceability-matrix.md');
  const requirementIds = new Set(
    [functionalText, nonFunctionalText]
      .flatMap((text) => [...text.matchAll(/\b(?:RF|RNF)-\d{2}\b/g)].map((match) => match[0])),
  );
  const scenarioPairs = [...scenarioText.matchAll(/\b(ESC-CU\d{2}-\d{2})\b[^\n]*?\b(CP-CU\d{2}-\d{2})\b/g)].map((match) => [match[1], match[2]]);
  const scenarioTests = new Map(scenarioPairs);
  const testIds = new Set([...testText.matchAll(/\bCP-CU\d{2}-\d{2}\b/g)].map((match) => match[0]));
  const scenarios = new Set(scenarioPairs.map(([scenario]) => scenario));
  const continuityStateCases = {
    INDETERMINADO: ['ESC-CU03-03', 'ESC-CU04-01'],
    DESACTUALIZADO: ['ESC-CU03-05', 'ESC-CU04-05'],
    FALLBACK_DETERMINISTA: ['ESC-CU03-04'],
    ERROR: ['ESC-CU04-03', 'ESC-CU04-06'],
    VACIO: ['ESC-CU04-02'],
  };
  const continuityRows = new Map();
  for (const match of testText.matchAll(/^\|\s+`(INDETERMINADO|DESACTUALIZADO|FALLBACK_DETERMINISTA|ERROR|VACIO)`\s+\|\s+([^|]+)\|/gm)) {
    if (continuityRows.has(match[1])) errors.push(`duplicate continuity state row: ${match[1]}`);
    continuityRows.set(match[1], new Set(match[2].match(/\bESC-CU\d{2}-\d{2}\b/g) ?? []));
  }
  for (const [state, expectedCases] of Object.entries(continuityStateCases)) {
    const cases = continuityRows.get(state);
    if (!cases) {
      errors.push(`missing continuity state row: ${state}`);
      continue;
    }
    for (const scenario of expectedCases) {
      if (!cases.has(scenario)) errors.push(`${state} continuity state missing ${scenario}`);
    }
  }
  for (const [state, cases] of continuityRows) {
    for (const [otherState, otherCases] of continuityRows) {
      if (state >= otherState) continue;
      for (const scenario of cases) {
        if (otherCases.has(scenario)) errors.push(`continuity state ${scenario} conflated between ${state} and ${otherState}`);
      }
    }
  }
  const ledgerScenarios = new Set();
  const ledgerTests = new Set();
  const useCaseDir = path.join(root, 'docs', 'requirements', 'use-cases');
  const useCaseTexts = fileExistsWithPrefix(useCaseDir, 'CU-')
    ? fs.readdirSync(useCaseDir)
      .filter((name) => name.endsWith('.md'))
      .map((name) => readRequired(path.join(useCaseDir, name), `use-cases/${name}`))
    : [];
  const traceabilitySourceTexts = [
    functionalText,
    nonFunctionalText,
    scenarioText,
    testText,
    matrixText,
    readRequired(
      path.join(root, 'docs', 'requirements', 'acceptance-traceability-mvp.md'),
      'acceptance-traceability-mvp.md',
    ),
    readRequired(
      path.join(root, 'docs', 'requirements', 'clarifications.md'),
      'clarifications.md',
    ),
    ...useCaseTexts,
  ];
  const sourceDecisions = new Set(
    traceabilitySourceTexts.flatMap((text) => [...text.matchAll(/\bADR-\d{3}\b/g)].map((match) => match[0])),
  );
  const ledgerText = readRequired(ledgerPath, 'requirements-traceability.json');
  let ledger = {};
  try {
    ledger = JSON.parse(ledgerText);
  } catch {
    errors.push('missing or invalid requirements-traceability.json');
  }
  const rows = Array.isArray(ledger.requirements) ? ledger.requirements : [];
  const seen = new Set();
  const catalogScenarios = new Set();
  const catalogTests = new Set();
  for (const [scenario, test] of scenarioPairs) {
    if (catalogScenarios.has(scenario)) errors.push(`duplicate catalog scenario: ${scenario}`);
    if (catalogTests.has(test)) errors.push(`duplicate catalog test: ${test}`);
    catalogScenarios.add(scenario);
    catalogTests.add(test);
  }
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
    const rowScenarios = new Set();
    const rowTests = new Set();
    for (const field of REQUIRED_FIELDS) {
      const value = row[field];
      if (value === undefined || value === null || value === '' || (Array.isArray(value) && value.length === 0)) {
        errors.push(`${row.id}: missing ${field}`);
      }
    }
    if (!requirementIds.has(row.id)) errors.push(`${row.id}: orphan requirement id`);
    for (const source of row.source ?? []) {
      const [relative, anchor] = String(source).split('#');
      const sourcePath = path.join(root, relative);
      if (!fs.existsSync(sourcePath)) {
        errors.push(`${row.id}: missing source file ${relative}`);
        continue;
      }
      if (!anchor || !fs.readFileSync(sourcePath, 'utf8').includes(anchor)) {
        errors.push(`${row.id}: source does not cite ${anchor ?? '(no anchor)'}`);
      }
    }
    for (const useCase of row.useCases ?? []) {
      if (!fileExistsWithPrefix(path.join(root, 'docs', 'requirements', 'use-cases'), `${useCase}.`)) {
        errors.push(`${row.id}: orphan use case ${useCase}`);
      }
    }
    for (const scenario of row.scenarios ?? []) {
      if (rowScenarios.has(scenario)) errors.push(`${row.id}: duplicate ledger scenario ${scenario}`);
      rowScenarios.add(scenario);
      ledgerScenarios.add(scenario);
      if (!scenarios.has(scenario)) errors.push(`${row.id}: orphan scenario ${scenario}`);
    }
    for (const test of row.tests ?? []) {
      if (rowTests.has(test)) errors.push(`${row.id}: duplicate ledger test ${test}`);
      rowTests.add(test);
      ledgerTests.add(test);
      if (!testIds.has(test)) errors.push(`${row.id}: orphan test ${test}`);
    }
    for (const scenario of row.scenarios ?? []) {
      const expectedTest = scenarioTests.get(scenario);
      if (expectedTest && !(row.tests ?? []).includes(expectedTest)) {
        errors.push(`${row.id}: scenario ${scenario} must link to ${expectedTest}`);
      }
    }
    if ((row.scenarios ?? []).length !== (row.tests ?? []).length) {
      errors.push(`${row.id}: scenarios and tests must have positional one-to-one coverage`);
    } else {
      row.scenarios.forEach((scenario, index) => {
        const expectedTest = scenarioTests.get(scenario);
        if (expectedTest && row.tests[index] !== expectedTest) {
          errors.push(`${row.id}: scenario ${scenario} must be paired positionally with ${expectedTest}`);
        }
      });
    }
    for (const decision of row.decisions ?? []) {
      if (!fileExistsWithPrefix(decisionDir, `${decision}-`)) {
        errors.push(`${row.id}: orphan decision ${decision}`);
      }
    }
    if (!['pending', 'designed', 'documentary', 'partial', 'executed'].includes(row.evidenceStatus)) {
      errors.push(`${row.id}: invalid evidenceStatus ${row.evidenceStatus}`);
    }
    if (row.evidenceStatus === 'executed') {
      errors.push(`${row.id}: pending catalog evidence cannot be marked executed`);
    }
  }
  for (const [scenario, test] of scenarioPairs) {
    if (!testIds.has(test)) errors.push(`${scenario}: missing catalog test ${test}`);
  }
  for (const test of testIds) {
    if (!scenarioPairs.some(([, paired]) => paired === test)) errors.push(`orphan catalog test ${test}`);
  }
  for (const scenario of scenarios) {
    if (!ledgerScenarios.has(scenario)) errors.push(`scenario missing from ledger: ${scenario}`);
  }
  for (const test of testIds) {
    if (!ledgerTests.has(test)) errors.push(`test missing from ledger: ${test}`);
  }
  const ledgerDecisions = new Set(rows.flatMap((row) => row.decisions ?? []));
  for (const decision of sourceDecisions) {
    if (!ledgerDecisions.has(decision)) errors.push(`decision missing from ledger: ${decision}`);
  }

  const payload = {
    status: errors.length === 0 ? 'pass' : 'fail',
    ledger: path.relative(root, ledgerPath),
    requirements: requirementIds.size,
    rows: rows.length,
    scenarios: scenarios.size,
    tests: testIds.size,
    ledgerDigest: `sha256:${crypto.createHash('sha256').update(ledgerText).digest('hex')}`,
    errors,
  };
  return payload;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const payload = validate();
  console.log(process.argv.includes('--json') ? JSON.stringify(payload, null, 2) : `${payload.status}: ${payload.errors.length} error(s)`);
  process.exitCode = payload.status === 'pass' ? 0 : 1;
}

export { validate };
