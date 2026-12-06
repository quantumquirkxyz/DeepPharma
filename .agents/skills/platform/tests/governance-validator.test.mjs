import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { evaluateFixture, readProjectMappingEvidence, validateItem, validateProjectMappingSnapshot, validateSkillsParity } from '../governance-validator.mjs';
import fixtureData from '../../../../docs/quality/governance-fixtures.json' with { type: 'json' };

const projectMappingPath = path.join(process.cwd(), 'docs', 'quality', 'project-32-mapping.json');
const readSnapshot = () => JSON.parse(fs.readFileSync(projectMappingPath, 'utf8'));

test('governance fixtures fail closed for missing metadata and wrong tenant', () => {
  const missingOwner = fixtureData.fixtures.find((fixture) => fixture.id === 'missing-owner');
  const wrongTenant = fixtureData.fixtures.find((fixture) => fixture.id === 'wrong-tenant');
  assert.ok(validateItem(missingOwner.item, fixtureData.tenant).some((error) => error.includes('owner')));
  assert.ok(validateItem(wrongTenant.item, fixtureData.tenant).some((error) => error.includes('wrong tenant')));
  assert.ok(validateItem({...missingOwner.item, title: '   '}, fixtureData.tenant).some((error) => error.includes('title')));
});

test('governance fixtures detect stale Project mapping without mutation', () => {
  const fixture = fixtureData.fixtures.find((entry) => entry.id === 'stale-project-mapping');
  const result = evaluateFixture(fixture, fixtureData.tenant, readProjectMappingEvidence());
  assert.equal(result.passed, true);
  assert.ok(result.errors.some((error) => error.includes('stale project mapping')));
});

test('governance fixtures reject missing Project mapping evidence', () => {
  const fixture = fixtureData.fixtures.find((entry) => entry.id === 'missing-project-mapping');
  const result = evaluateFixture(fixture, fixtureData.tenant, readProjectMappingEvidence());
  assert.equal(result.passed, true);
  assert.ok(result.errors.some((error) => error.includes('missing Project #32 mapping evidence')));
});

test('canonical Skills, compatibility links and lockfile are aligned', () => {
  const report = validateSkillsParity();
  assert.deepEqual(report.errors, []);
  assert.equal(report.canonicalSkills, report.compatibilityEntries);
  assert.equal(report.canonicalSkills, report.lockEntries);
});

test('Project #32 evidence is pinned to the canonical snapshot digest', () => {
  const evidence = readProjectMappingEvidence();
  assert.equal(evidence.errors.length, 0);
  assert.match(evidence.snapshotDigest, /^[a-f0-9]{64}$/);
});

test('Project #32 snapshot records one owner, complete membership and resolvable planning fields', () => {
  const snapshot = readSnapshot();
  const report = validateProjectMappingSnapshot(snapshot, fixtureData.tenant);
  assert.deepEqual(report.errors, []);
  assert.equal(report.owner, fixtureData.tenant.split('/')[0]);
  assert.equal(report.planningFieldCount, Object.keys(snapshot.planningFields).length);
  assert.ok(report.membershipCount >= 23);
  for (const issue of [49, 50, 51, 52, 53, 54, 55, 56, 57, 58]) {
    assert.ok(
      snapshot.membership.some((entry) => entry.number === issue && entry.type === 'Issue'),
      `spec issue #${issue} must be recorded as a Project #32 member`,
    );
  }
  for (const prefix of ['M0', 'M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'M7', 'M8', 'M9']) {
    assert.ok(
      snapshot.milestoneOptions.some((option) => option.startsWith(`${prefix} `)),
      `milestone option ${prefix} must be recorded`,
    );
  }
});

test('Project #32 snapshot fails closed for missing owner, membership, planning field or milestone option', () => {
  const snapshot = readSnapshot();
  const withoutOwner = validateProjectMappingSnapshot({ ...snapshot, owner: '' }, fixtureData.tenant);
  assert.ok(withoutOwner.errors.some((error) => error.includes('owner')));

  const withoutMembership = validateProjectMappingSnapshot({ ...snapshot, membership: [] }, fixtureData.tenant);
  assert.ok(withoutMembership.errors.some((error) => error.includes('membership')));

  const { priority, ...planningWithoutPriority } = snapshot.planningFields;
  assert.ok(priority);
  const withoutPlanningField = validateProjectMappingSnapshot(
    { ...snapshot, planningFields: planningWithoutPriority },
    fixtureData.tenant,
  );
  assert.ok(withoutPlanningField.errors.some((error) => error.includes('priority')));
  assert.equal(withoutPlanningField.planningFieldCount, Object.keys(planningWithoutPriority).length);

  const unresolvedField = validateProjectMappingSnapshot(
    { ...snapshot, planningFields: { ...snapshot.planningFields, status: 'Missing field' } },
    fixtureData.tenant,
  );
  assert.ok(unresolvedField.errors.some((error) => error.includes('status')));

  const withoutMilestoneOptions = validateProjectMappingSnapshot(
    { ...snapshot, milestoneOptions: [] },
    fixtureData.tenant,
  );
  assert.ok(withoutMilestoneOptions.errors.some((error) => error.includes('milestone')));

  const withoutMembershipScope = validateProjectMappingSnapshot(
    { ...snapshot, membershipScope: '' },
    fixtureData.tenant,
  );
  assert.ok(withoutMembershipScope.errors.some((error) => error.includes('membershipScope')));

  const wrongTenant = validateProjectMappingSnapshot(snapshot, 'other/repository');
  assert.ok(wrongTenant.errors.some((error) => error.includes('wrong tenant')));
});

test('parity mismatch is rejected without repairing the compatibility view', () => {
  const root = fs.mkdtempSync(`${os.tmpdir()}/governance-parity-`);
  const canonicalRoot = `${root}/canonical`;
  const compatibilityRoot = `${root}/compatibility`;
  fs.mkdirSync(`${canonicalRoot}/demo`, { recursive: true });
  fs.mkdirSync(`${canonicalRoot}/absolute-demo`, { recursive: true });
  fs.mkdirSync(compatibilityRoot, { recursive: true });
  fs.writeFileSync(`${canonicalRoot}/demo/SKILL.md`, '# demo\n');
  fs.writeFileSync(`${canonicalRoot}/absolute-demo/SKILL.md`, '# absolute demo\n');
  fs.symlinkSync('../not-demo', `${compatibilityRoot}/demo`);
  fs.symlinkSync(`${canonicalRoot}/absolute-demo`, `${compatibilityRoot}/absolute-demo`);
  fs.writeFileSync(`${root}/skills-lock.json`, JSON.stringify({ skills: {} }));
  try {
    const report = validateSkillsParity({
      canonicalRoot,
      compatibilityRoot,
      lockPath: `${root}/skills-lock.json`,
    });
    assert.ok(report.errors.some((error) => error.includes('target missing')));
    assert.ok(report.errors.some((error) => error.includes('must be relative')));
    assert.equal(fs.readlinkSync(`${compatibilityRoot}/demo`), '../not-demo');
  } finally {
    fs.rmSync(root, { recursive: true, force: true });
  }
});
