#!/usr/bin/env node

import crypto from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = new Set(process.argv.slice(2));
const manifestPath = path.join(root, 'docs/quality/release-gate-manifest.json');
const outputPath = path.join(root, 'artifacts/release-candidate-gate.json');
const ledgerPath = path.join(root, 'docs/requirements/requirements-traceability.json');
const testCatalogPath = path.join(root, 'docs/quality/test-catalog.md');

const sha256 = (value) =>
  `sha256:${crypto.createHash('sha256').update(value).digest('hex')}`;

const readJson = (file) => JSON.parse(fs.readFileSync(file, 'utf8'));
const manifest = readJson(manifestPath);
const ledger = readJson(ledgerPath);
const testCatalog = fs.readFileSync(testCatalogPath, 'utf8');
const startedAt = new Date().toISOString();

function runCheck(check) {
  const started = Date.now();
  const result = spawnSync(check.command, check.args ?? [], {
    cwd: path.join(root, check.cwd ?? '.'),
    encoding: 'utf8',
    env: { ...process.env, ...(check.env ?? {}) },
    timeout: check.timeoutMs ?? 120_000,
  });
  const output = `${result.stdout ?? ''}${result.stderr ?? ''}`;
  return {
    id: check.id,
    command: [check.command, ...(check.args ?? [])],
    cwd: path.join(root, check.cwd ?? '.'),
    executable: check.command,
    exitCode: result.error ? null : result.status,
    status: result.error ? 'unavailable' : result.status === 0 ? 'passed' : 'failed',
    outputDigest: sha256(output),
    durationMs: Date.now() - started,
    error: result.error?.message ?? null,
  };
}

const checks = args.has('--no-run')
  ? manifest.checks.map((check) => ({
      id: check.id,
      command: [check.command, ...(check.args ?? [])],
      cwd: path.join(root, check.cwd ?? '.'),
      executable: check.command,
      exitCode: null,
      status: 'not-run',
      outputDigest: sha256(''),
      durationMs: 0,
      error: 'execution skipped by --no-run',
    }))
  : manifest.checks.map(runCheck);
const requirements = manifest.requirements.map((requirement) => {
  const sourceExists = requirement.source.every((file) => fs.existsSync(path.join(root, file)));
  const evidenceExists = requirement.evidence.every((file) => fs.existsSync(path.join(root, file)));
  const ledgerRow = ledger.requirements.find((row) => row.id === requirement.id);
  const testReferences = Array.isArray(ledgerRow?.tests) ? ledgerRow.tests : [];
  const testsExist = testReferences.every((testId) => testCatalog.includes(testId));
  const ledgerEvidenceStatus = ledgerRow?.evidenceStatus ?? 'pending';
  const status = sourceExists && evidenceExists && testsExist && ledgerEvidenceStatus === 'passed' ? 'passed' : 'pending';
  const errors = [
    ...(!ledgerRow && !requirement.id.startsWith('SC-') ? ['missing-ledger-row'] : []),
    ...(!testsExist ? ['missing-test-catalog-reference'] : []),
    ...(requirement.testResult && requirement.testResult !== ledgerEvidenceStatus ? ['manifest-ledger-status-mismatch'] : []),
  ];
  return { ...requirement, status, sourceExists, evidenceExists, testReferences, ledgerEvidenceStatus, errors };
});
const failedChecks = checks.filter((check) => check.status !== 'passed');
const pendingRequirements = requirements.filter((requirement) => requirement.status !== 'passed');
const invalidRequirements = requirements.filter((requirement) => requirement.errors.length > 0);
const skippedExecution = args.has('--no-run');
const status = skippedExecution || failedChecks.length || pendingRequirements.length ? 'blocked' : 'passed';
const artifact = {
  schemaVersion: '1.0',
  artifactType: 'release-candidate-gate',
  status,
  startedAt,
  completedAt: new Date().toISOString(),
  host: { platform: process.platform, node: process.version, hostname: os.hostname() },
  manifest: { path: path.relative(root, manifestPath), digest: sha256(JSON.stringify(manifest)) },
  checks,
  requirements,
  decision: {
    owner: manifest.owner,
    rollbackAuthority: manifest.rollbackAuthority,
    blockers: [
      ...failedChecks.map((check) => `${check.id}:${check.status}`),
      ...pendingRequirements.map((requirement) => `${requirement.id}:pending-evidence`),
      ...invalidRequirements.flatMap((requirement) => requirement.errors.map((error) => `${requirement.id}:${error}`)),
      ...(skippedExecution ? ['checks:not-run'] : []),
    ],
    automaticProductionEffect: false,
    institutionalApproval: 'not established',
  },
};

if (!args.has('--no-write')) {
  fs.mkdirSync(path.dirname(outputPath), { recursive: true });
  fs.writeFileSync(outputPath, `${JSON.stringify(artifact, null, 2)}\n`);
}
console.log(JSON.stringify(artifact, null, 2));
process.exitCode = status === 'passed' ? 0 : 1;
