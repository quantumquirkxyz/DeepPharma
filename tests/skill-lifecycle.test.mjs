import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

const REPO_ROOT = process.cwd();
const CLI = path.join(REPO_ROOT, 'scripts', 'skill-lifecycle.mjs');
const ARTIFACTS = path.join(REPO_ROOT, 'artifacts', 'skill-lifecycle', 'react');

function runCli(args, expectedStatus = 0) {
  const result = spawnSync(process.execPath, [CLI, ...args], {
    cwd: REPO_ROOT,
    encoding: 'utf8',
    timeout: 120000,
    maxBuffer: 8 * 1024 * 1024,
  });
  assert.equal(result.error, undefined, result.error?.message);
  const expectedStatuses = Array.isArray(expectedStatus) ? expectedStatus : [expectedStatus];
  assert.ok(expectedStatuses.includes(result.status), result.stderr || result.stdout);
  return result;
}

function runJson(args, expectedStatus = 0) {
  return JSON.parse(runCli([...args, '--json'], expectedStatus).stdout);
}

function snapshotTree(directory) {
  if (!existsSync(directory)) return null;
  return readdirSync(directory, { withFileTypes: true })
    .sort((left, right) => left.name.localeCompare(right.name))
    .map(entry => {
      const entryPath = path.join(directory, entry.name);
      if (entry.isDirectory()) return [entry.name, snapshotTree(entryPath)];
      if (entry.isFile()) return [entry.name, readFileSync(entryPath, 'utf8')];
      return [entry.name, entry.isSymbolicLink() ? 'symlink' : 'other'];
    });
}

function mutationSnapshot() {
  const status = spawnSync('git', ['status', '--porcelain=v1', '--untracked-files=all'], {
    cwd: REPO_ROOT,
    encoding: 'utf8',
  });
  assert.equal(status.error, undefined, status.error?.message);
  assert.equal(status.status, 0, status.stderr);
  return { status: status.stdout, artifacts: snapshotTree(ARTIFACTS) };
}

function removeCreatedArtifactDirectory(hadDirectory) {
  if (!hadDirectory && existsSync(ARTIFACTS) && readdirSync(ARTIFACTS).length === 0) rmSync(ARTIFACTS, { recursive: true, force: true });
}

test('QSLP help identifies the protocol and read-only behavior', () => {
  const result = runCli(['--help']);
  assert.match(result.stdout, /QSLP lifecycle CLI/);
  assert.match(result.stdout, /read-only by default/);
  assert.match(result.stdout, /No command commits,\s*pushes/);
});

test('status selects one canonical skill with a valid lock-matched SHA-256', () => {
  const report = runJson(['status', 'react']);
  assert.equal(report.selected, 'react');
  assert.equal(report.counts.selected, 1);
  assert.equal(report.entries.length, 1);

  const entry = report.entries[0];
  assert.equal(entry.name, 'react');
  assert.ok(entry.domain);
  assert.match(entry.skillPath, /\/SKILL\.md$/);
  assert.match(entry.sha256, /^[a-f0-9]{64}$/);
  assert.equal(entry.lock.status, 'match');
  assert.equal(entry.lock.expectedSha256, entry.sha256);
});

test('invalid or traversal skill input fails without mutating the repository', () => {
  const before = mutationSnapshot();
  const result = runCli(['status', '../react', '--json'], 1);
  assert.match(result.stderr, /invalid skill name/);
  assert.deepEqual(mutationSnapshot(), before);
});

test('review reports all perspectives as unassessed and evidence-needed', () => {
  const report = runJson(['review', 'react']);
  const perspectives = report.perspectives;
  assert.deepEqual(Object.keys(perspectives).sort(), [
    'agentic-routing',
    'community-adoption',
    'compatibility',
    'documentation-ux',
    'maintainability-evolution',
    'performance-cost-reliability',
    'security-authority',
    'technical-contract',
  ]);
  for (const perspective of Object.values(perspectives)) {
    assert.equal(perspective.status, 'unassessed');
    assert.ok(Array.isArray(perspective.evidenceNeeded));
    assert.ok(perspective.evidenceNeeded.some(item => /evidence/i.test(item)));
  }
  assert.notEqual(report.nextState, 'PASS');
  assert.doesNotMatch(JSON.stringify(report), /\bPASS\b/);
});

test('research records source leads without fetching and flags social verification', () => {
  const report = runJson([
    'research',
    'react',
    '--source',
    'https://react.dev/reference/react?utm=1#hooks',
    '--source',
    'https://github.com/facebook/react?tab=readme#top',
    '--source',
    'https://x.com/reactjs?foo=bar#post',
  ]);
  assert.equal(report.sources.length, 3);
  assert.deepEqual(report.sources.map(source => source.url).sort(), [
    'https://github.com/facebook/react',
    'https://react.dev/reference/react',
    'https://x.com/reactjs',
  ]);
  assert.ok(report.sources.every(source => !/[?#]/.test(source.url)));

  const sourcesByKind = Object.fromEntries(report.sources.map(source => [source.kind, source]));
  assert.deepEqual(Object.keys(sourcesByKind).sort(), ['official', 'repository', 'social']);
  for (const source of report.sources) {
    assert.equal(source.fetched, false);
    assert.equal(source.verification, 'lead-only');
  }
  assert.match(sourcesByKind.social.note, /verify against a primary source/);
  assert.ok(report.searchLog.every(entry => entry.action === 'not-fetched'));
  assert.ok(report.nonAdoptionRationale.includes('No remote content was fetched or executed.'));
});

test('research rejects credentialed URLs without mutating the repository', () => {
  const before = mutationSnapshot();
  const result = runCli(['research', 'react', '--source', 'https://user:secret@react.dev/reference/react', '--json'], 1);
  assert.match(result.stderr, /distinct valid http\(s\) URLs/);
  assert.deepEqual(mutationSnapshot(), before);
});

test('research write preflight rejects fewer than three sources without writing', () => {
  const before = mutationSnapshot();
  const result = runCli(['research', 'react', '--write', '--source', 'https://react.dev'], 1);
  assert.match(result.stderr, /at least 3 distinct/);
  assert.deepEqual(mutationSnapshot(), before);
});

test('issue report contains stable acceptance, rollback, cadence, and no-remote requirements', () => {
  const report = runJson(['issue', 'react']);
  assert.equal(report.status, 'INTAKE');
  assert.notEqual(report.status, 'PREFLIGHTED');
  assert.equal(report.nextState, 'needs-tracker-issue-owner-and-evidence');
  assert.equal(report.workItem.populated, false);
  assert.equal(report.workItem.trackerMutation, 'none');
  assert.deepEqual(report.acceptanceCriteria, [
    'Evidence-backed problem statement is recorded.',
    'Contract, security, routing, compatibility, and maintenance checks are complete.',
    'Approved changes preserve canonical/compatibility-view parity and update the lock through the governed workflow.',
    'Validation results and residual unknowns are recorded.',
  ]);
  assert.equal(report.rollback, 'Revert the approved skill change and regenerate/verify governed projections; preserve this issue evidence for audit.');
  assert.equal(report.cadence, 'Review at each approved skill change and at least once per release cycle.');
  assert.ok(report.nonGoals.includes('No tracker API call, PR, commit, push, merge, tag, or release.'));
  assert.equal(report.provenance.writeMode, false);
});

test('release-check blocks a dirty worktree and includes lockfile provenance', () => {
  const marker = path.join(REPO_ROOT, `.qslp-release-check-dirty-${process.pid}-${Date.now()}-${Math.random().toString(16).slice(2)}.marker`);
  writeFileSync(marker, 'temporary dirty-worktree marker\n', 'utf8');
  try {
    const result = runCli(['release-check', '--json'], 1);
    const report = JSON.parse(result.stdout);
    assert.equal(report.status, 'BLOCKED');
    assert.equal(report.git.workingTreeClean, false);
    assert.ok(report.reasons.some(reason => /working tree is not clean/i.test(reason)));
    assert.ok(Object.hasOwn(report.provenance.hashes, 'skills-lock.json'));
  } finally {
    rmSync(marker, { force: true });
  }
});

test('issue artifact writes are immutable', () => {
  const hadArtifactDirectory = existsSync(ARTIFACTS);
  const title = `Lifecycle artifact immutability ${process.pid}-${Date.now()}-${Math.random().toString(16).slice(2)}`;
  const args = ['issue', 'react', '--write', '--title', title];
  let artifactPath = null;
  try {
    const first = runJson(args, [0, 1]);
    assert.equal(first.title, title);
    assert.equal(first.provenance.writeMode, true);
    assert.match(first.artifactPath, /^artifacts\/skill-lifecycle\/react\/issue-.+\.md$/);
    artifactPath = path.resolve(REPO_ROOT, first.artifactPath);
    assert.ok(existsSync(artifactPath));

    const second = runCli([...args, '--json'], 1);
    assert.match(second.stderr, /artifact already exists/i);
  } finally {
    if (artifactPath) rmSync(artifactPath, { force: true });
    removeCreatedArtifactDirectory(hadArtifactDirectory);
  }
});

test('version-check passes for the current repository', () => {
  const report = runJson(['version-check']);
  assert.equal(report.status, 'PASS');
  assert.deepEqual(report.mismatches, []);
});

test('full report remains read-only and includes the phase plan', () => {
  const before = mutationSnapshot();
  const report = runJson(['full', 'react']);
  assert.equal(report.provenance.writeMode, false);
  assert.deepEqual(report.phases.map(phase => phase.phase), [
    'status',
    'review',
    'version-check',
    'approval',
    'implementation',
    'release',
  ]);
  assert.ok(report.phases.every(phase => phase.mode));
  assert.deepEqual(mutationSnapshot(), before);
});
