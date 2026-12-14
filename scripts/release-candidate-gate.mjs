#!/usr/bin/env node

import crypto from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const commitSha = execFileSync('git', ['rev-parse', 'HEAD'], { cwd: root, encoding: 'utf8' }).trim();
const args = new Set(process.argv.slice(2));
const manifestPath = path.join(root, 'docs/quality/release-gate-manifest.json');
const outputPath = path.join(root, 'artifacts/release-candidate-gate.json');
const ledgerPath = path.join(root, 'docs/requirements/requirements-traceability.json');
const testCatalogPath = path.join(root, 'docs/quality/test-catalog.md');

const sha256 = (value) =>
  `sha256:${crypto.createHash('sha256').update(value).digest('hex')}`;

const readJson = (file) => JSON.parse(fs.readFileSync(file, 'utf8'));
const resolvePath = (reference) => reference.split('#', 1)[0];
const existsReference = (reference) => fs.existsSync(path.join(root, resolvePath(reference)));
const manifest = readJson(manifestPath);
const ledger = readJson(ledgerPath);
const testCatalog = fs.readFileSync(testCatalogPath, 'utf8');
const exactCatalogMatch = (testId) => new RegExp(`(^|[^A-Za-z0-9_-])${testId.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?=$|[^A-Za-z0-9_-])`).test(testCatalog);
const anchorExists = (reference) => {
  const [file, anchor] = reference.split('#');
  if (!anchor) return existsReference(reference);
  const content = fs.readFileSync(path.join(root, file), 'utf8');
  return new RegExp(`^#{1,6}\\s+${anchor}\\b`, 'm').test(content);
};
const checkCommands = new Set(manifest.checks.map((check) => [check.command, ...(check.args ?? [])].join(' ')));
const startedAt = new Date().toISOString();

function runCheck(check) {
  const started = Date.now();
  const result = spawnSync(check.command, check.args ?? [], {
    cwd: path.join(root, check.cwd ?? '.'),
    encoding: 'utf8',
    env: {
      ...process.env,
      ...(check.env ?? {}),
      ...(check.id === 'root-tests' ? { RELEASE_GATE_ROOT_TESTS: '1' } : {}),
    },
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
  const sourceExists = requirement.source.length > 0 && requirement.source.every(anchorExists);
  const evidenceExists = requirement.evidence.length > 0 && requirement.evidence.every(existsReference);
  const ledgerRow = ledger.requirements.find((row) => row.id === requirement.id);
  const testReferences = Array.isArray(ledgerRow?.tests) ? ledgerRow.tests : (Array.isArray(requirement.test) ? requirement.test : (requirement.test ? [requirement.test] : []));
  const declaredTestExists = testReferences.length > 0 && testReferences.every((test) => checkCommands.has(test));
  const testsExist = ledgerRow
    ? testReferences.length > 0 && testReferences.every(exactCatalogMatch)
    : declaredTestExists;
  const ledgerEvidenceStatus = ledgerRow?.evidenceStatus ?? 'pending';
  const sourceMatchesLedger = !ledgerRow || JSON.stringify(requirement.source) === JSON.stringify(ledgerRow.source);
  const status = sourceExists && evidenceExists && testsExist && ledgerEvidenceStatus === 'passed' ? 'passed' : 'pending';
  const errors = [
    ...(!ledgerRow && !requirement.id.startsWith('SC-') ? ['missing-ledger-row'] : []),
    ...(!sourceMatchesLedger ? ['manifest-ledger-source-mismatch'] : []),
    ...(!requirement.source.length ? ['missing-source-reference'] : []),
    ...(!requirement.evidence.length ? ['missing-evidence-reference'] : []),
    ...(!testReferences.length ? ['missing-test-reference'] : []),
    ...(!ledgerRow && !declaredTestExists ? ['missing-declared-test'] : []),
    ...(!testsExist ? ['missing-test-catalog-reference'] : []),
    ...(requirement.testResult && requirement.testResult !== ledgerEvidenceStatus ? ['manifest-ledger-status-mismatch'] : []),
  ];
  return { ...requirement, status, releaseStatus: status === 'passed' ? 'included' : manifest.deferPendingRequirements ? 'deferred' : 'blocking', sourceExists, evidenceExists, testReferences, ledgerEvidenceStatus, errors };
});
const failedChecks = checks.filter((check) => check.status !== 'passed');
const deferredRequirements = requirements.filter((requirement) => requirement.status !== 'passed');
const pendingRequirements = manifest.deferPendingRequirements ? [] : deferredRequirements;
const invalidRequirements = requirements.filter((requirement) => requirement.errors.length > 0);
const duplicateRequirementIds = requirements
  .map((requirement) => requirement.id)
  .filter((id, index, ids) => ids.indexOf(id) !== index);
const skippedExecution = args.has('--no-run');
const blockers = [
  ...failedChecks.map((check) => `${check.id}:${check.status}`),
  ...pendingRequirements.map((requirement) => `${requirement.id}:pending-evidence`),
  ...invalidRequirements.flatMap((requirement) => requirement.errors.map((error) => `${requirement.id}:${error}`)),
  ...(duplicateRequirementIds.length ? [`requirements:duplicate-ids:${[...new Set(duplicateRequirementIds)].join(',')}`] : []),
  ...(skippedExecution ? ['checks:not-run'] : []),
];
const backupCheck = checks.find((check) => check.id === 'backup-restore');
const status = skippedExecution || failedChecks.length || pendingRequirements.length || invalidRequirements.length || duplicateRequirementIds.length ? 'blocked' : 'completed';
const artifact = {
  schemaVersion: '1.0',
  artifactType: 'release-candidate-gate',
  artifactId: `release-candidate-gate-${startedAt.replace(/[^0-9]/g, '')}`,
  traceId: `release-gate-${startedAt}`,
  operationId: `release-gate-${startedAt}`,
  status,
  sourceArtifacts: ['github:quantumquirkxyz/DeepPharma/issues/71', 'docs/requirements/requirements-traceability.json'],
  sourceDigests: { manifest: sha256(JSON.stringify(manifest)), ledger: sha256(JSON.stringify(ledger)) },
  fixedPoint: { repository: 'quantumquirkxyz/DeepPharma', branch: process.env.GIT_BRANCH ?? 'unknown', commitSha },
  producer: 'release-candidate-gate',
  owner: manifest.owner,
  nextConsumer: 'release-management',
  evidence: checks,
  approvals: [],
  blockers,
  deferredRequirements: deferredRequirements.map((requirement) => requirement.id),
  risks: [{ code: 'EXTERNAL_PRODUCTION_READINESS', message: 'External production readiness is not established.' }],
  createdAt: startedAt,
  expiresAt: null,
  startedAt,
  completedAt: status === 'completed' ? new Date().toISOString() : null,
  host: { platform: process.platform, node: process.version, hostname: os.hostname() },
  manifest: { path: path.relative(root, manifestPath), digest: sha256(JSON.stringify(manifest)) },
  checks,
  requirements,
  decision: {
    owner: manifest.owner,
    rollbackAuthority: manifest.rollbackAuthority,
    blockers,
    deferredRequirements: deferredRequirements.map((requirement) => requirement.id),
    releaseProfile: manifest.releaseProfile ?? 'unspecified',
    automaticProductionEffect: false,
    externalProductionReadiness: 'not established',
  },
  payload: {
    owner: manifest.owner,
    rollback: {
      authority: manifest.rollbackAuthority,
      verified: backupCheck?.status === 'passed',
      evidence: backupCheck ? { checkId: backupCheck.id, outputDigest: backupCheck.outputDigest } : null,
    },
    canary: { evidence: 'local checks only', passed: false },
    ciGates: checks,
    approval: { approved: false, approver: null, approvedAt: null },
    releaseProfile: manifest.releaseProfile ?? 'unspecified',
    scope: manifest.scope,
    nextConsumer: 'release-management',
  },
};

if (!args.has('--no-write')) {
  fs.mkdirSync(path.dirname(outputPath), { recursive: true });
  fs.writeFileSync(outputPath, `${JSON.stringify(artifact, null, 2)}\n`);
}
console.log(JSON.stringify(artifact, null, 2));
process.exitCode = status === 'completed' ? 0 : 1;
