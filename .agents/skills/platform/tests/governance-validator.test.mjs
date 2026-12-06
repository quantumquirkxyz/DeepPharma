import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import { evaluateFixture, readProjectMappingEvidence, validateItem, validateSkillsParity } from '../governance-validator.mjs';
import fixtureData from '../../../../docs/quality/governance-fixtures.json' with { type: 'json' };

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
