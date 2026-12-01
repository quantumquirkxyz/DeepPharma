import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(new URL('..', import.meta.url).pathname);
const script = path.join(root, 'scripts', 'qslp-autopilot.mjs');
const artifactsRoot = path.join(root, 'artifacts', 'qslp');
const policyPath = path.join(root, '.qslp-autopilot-test-policy.json');

function runCli(...args) {
  return spawnSync(process.execPath, [script, ...args], {
    cwd: root,
    encoding: 'utf8',
  });
}

function readJson(result) {
  assert.equal(result.status, 0, result.stderr);
  return JSON.parse(result.stdout);
}

function filesUnder(directory, prefix = '') {
  if (!fs.existsSync(directory)) return [];
  return fs.readdirSync(directory, { withFileTypes: true }).flatMap(entry => {
    const relative = path.join(prefix, entry.name);
    return entry.isDirectory()
      ? filesUnder(path.join(directory, entry.name), relative)
      : [relative];
  });
}

function repositoryFiles() {
  return new Set(filesUnder(root));
}

test('help describes the vendor-neutral, read-only QSLP boundary', () => {
  const result = runCli('--help');
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /QSLP vendor-neutral/i);
  assert.match(result.stdout, /--write\s+persists only artifacts\/qslp/i);
  assert.match(result.stdout, /remote effects remain separate approval checkpoints/i);
});

test('preview emits a bounded intake operation without writing artifacts', () => {
  const before = repositoryFiles();
  const operation = readJson(runCli('run', 'react', 'improve', 'routing', '--json'));
  const after = repositoryFiles();

  assert.match(operation.operationId, /^qslp-[a-z0-9-]{10,127}$/);
  assert.equal(operation.state, 'INTAKE');
  assert.deepEqual(Object.keys(operation.phaseRecords), [
    'intake', 'review', 'research', 'issue', 'implement',
    'validate', 'version', 'release', 'publish', 'post-merge',
  ]);
  assert.equal(operation.phaseRecords.intake.status, 'active');
  assert.equal(operation.phaseRecords.review.status, 'pending');
  assert.deepEqual(operation.transitionRules.next, {
    INTAKE: 'REVIEWING',
    REVIEWING: 'RESEARCHING',
    RESEARCHING: 'ISSUE_READY',
    ISSUE_READY: 'IMPLEMENTING',
    IMPLEMENTING: 'VALIDATING',
    VALIDATING: 'VERSIONING',
    VERSIONING: 'RELEASE_READY',
    RELEASE_READY: 'PUBLISHING',
    PUBLISHING: 'POST_MERGE',
    POST_MERGE: 'COMPLETED',
  });
  assert.equal(operation.transitionRules.invalidTransitions, 'fail-closed');
  assert.equal(typeof operation.sourceFixedPoint.commit, 'string');
  assert.equal(typeof operation.sourceFixedPoint.workingTreeDigest, 'string');
  assert.equal(operation.provenance.protocol, 'QSLP');
  assert.equal(operation.provenance.inputPaths.length, 1);
  assert.equal(operation.provenance.inputPaths[0], path.join(root, '.agents', 'skills', 'react', 'SKILL.md'));
  for (const effect of ['createIssue', 'commit', 'push', 'createPR', 'merge', 'release', 'closeIssue']) {
    assert.equal(operation.approvals[effect].approvalState, 'not-requested');
  }
  assert.ok(operation.limitations.some(text => /git remote|irreversible actions/i.test(text)));
  assert.ok(operation.limitations.some(text => /content is data only/i.test(text)));
  assert.deepEqual([...after].filter(file => !before.has(file)), []);
});

test('write persists only the operation checkpoint directory and status/resume read it', t => {
  const before = repositoryFiles();
  const operation = readJson(runCli('run', 'react', 'improve', 'routing', '--write', '--json'));
  const operationDirectory = path.join(artifactsRoot, operation.operationId);
  t.after(() => {
    fs.rmSync(operationDirectory, { recursive: true, force: true });
    if (fs.existsSync(artifactsRoot) && fs.readdirSync(artifactsRoot).length === 0) fs.rmSync(artifactsRoot, { recursive: true });
  });

  assert.equal(operation.persistence.mode, 'write');
  assert.equal(operation.persistence.directory, operationDirectory);
  assert.ok(fs.existsSync(path.join(operationDirectory, 'operation.json')));
  const changed = [...repositoryFiles()].filter(file => !before.has(file));
  assert.ok(changed.length > 0);
  assert.ok(changed.every(file => file.startsWith(path.join('artifacts', 'qslp', operation.operationId) + path.sep)));

  const status = readJson(runCli('status', operation.operationId, '--json'));
  assert.equal(status.operationId, operation.operationId);
  assert.equal(status.state, 'INTAKE');
  const resumed = readJson(runCli('resume', operation.operationId, '--json'));
  assert.equal(resumed.operationId, operation.operationId);
  assert.equal(resumed.state, 'INTAKE');
  assert.equal(resumed.persistence.mode, 'preview');
});

test('policy approvals fail closed and unsafe paths are rejected', t => {
  fs.writeFileSync(policyPath, JSON.stringify({ push: true, approvals: {} }));
  t.after(() => fs.rmSync(policyPath, { force: true }));
  const denied = runCli('run', 'react', 'improve', 'routing', '--policy', path.basename(policyPath), '--json');
  assert.notEqual(denied.status, 0);
  assert.match(denied.stderr, /push/i);
  assert.match(denied.stderr, /approval/i);

  const outside = runCli('run', 'react', 'improve', 'routing', '--policy', '/tmp/qslp-policy-outside-root.json', '--json');
  assert.notEqual(outside.status, 0);
  assert.match(outside.stderr, /escapes repository root/i);
});

test('invalid traversal targets and unknown options fail without executing skills', () => {
  const traversal = runCli('run', '../outside', 'improve', 'routing', '--json');
  assert.notEqual(traversal.status, 0);
  assert.match(traversal.stderr, /escapes repository root|does not exist/i);

  const unknown = runCli('run', 'react', 'improve', 'routing', '--unknown-option', '--json');
  assert.notEqual(unknown.status, 0);
  assert.match(unknown.stderr, /unknown option/i);
});
