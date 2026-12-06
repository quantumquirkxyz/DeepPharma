#!/usr/bin/env node
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const repoRoot = process.cwd();
const expectedTenant = 'quantumquirkxyz/DeepPharma';
const projectMappingSnapshotPath = path.join(repoRoot, 'docs', 'quality', 'project-32-mapping.json');
const expectedProjectMappingSnapshotDigest = '1df3fdb0e255defd7c8f590b9d5a03b5d34acc7b6a5a0110deacb0080badf766';
const requiredFields = [
  'id', 'title', 'type', 'initiative', 'milestone', 'area', 'owner',
  'priority', 'risk', 'effort', 'status', 'source', 'acceptanceCriteria',
  'dependencies', 'evidenceStatus', 'evidence', 'reviewers', 'labels', 'phase',
  'createdAt', 'updatedAt', 'releaseTarget',
];

function parseArgs(argv) {
  const args = { input: path.join(repoRoot, 'docs', 'quality', 'governance-fixtures.json') };
  for (let i = 0; i < argv.length; i += 1) {
    if (argv[i] === '--input') args.input = path.resolve(argv[++i]);
    else if (argv[i] === '--json') args.json = true;
    else throw new Error(`unknown argument: ${argv[i]}`);
  }
  return args;
}

function nonEmpty(value) {
  return typeof value === 'string' && value.trim().length > 0;
}

function validateItem(item, expectedTenant) {
  const errors = [];
  const collectionFields = new Set(['acceptanceCriteria', 'dependencies', 'evidence', 'reviewers', 'labels']);
  for (const field of requiredFields) {
    const missing = collectionFields.has(field)
      ? item[field] === undefined || item[field] === null || item[field] === ''
      : !nonEmpty(item[field]);
    if (missing) {
      errors.push(`${item.id ?? '<unknown>'}: missing ${field}`);
    }
  }
  if (!Array.isArray(item.acceptanceCriteria) || item.acceptanceCriteria.length === 0) {
    errors.push(`${item.id ?? '<unknown>'}: acceptanceCriteria must be a non-empty array`);
  }
  if (!Array.isArray(item.dependencies)) errors.push(`${item.id ?? '<unknown>'}: dependencies must be an array`);
  if (!Array.isArray(item.reviewers) || item.reviewers.length === 0) {
    errors.push(`${item.id ?? '<unknown>'}: reviewers must be a non-empty array`);
  }
  if (Array.isArray(item.owner) || !nonEmpty(item.owner)) {
    errors.push(`${item.id ?? '<unknown>'}: owner must identify exactly one owner`);
  }
  if (!item.evidence || (Array.isArray(item.evidence) && item.evidence.length === 0)) {
    errors.push(`${item.id ?? '<unknown>'}: evidence must be present`);
  }
  if (!nonEmpty(item.source)) errors.push(`${item.id ?? '<unknown>'}: source must be non-empty`);
  if (item.tenant !== expectedTenant) {
    errors.push(`${item.id ?? '<unknown>'}: wrong tenant (expected ${expectedTenant})`);
  }
  return errors;
}

function collectCanonicalSkills(dir, out = new Map()) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (!entry.isDirectory()) continue;
    const full = path.join(dir, entry.name);
    if (fs.existsSync(path.join(full, 'SKILL.md'))) {
      if (out.has(entry.name)) throw new Error(`duplicate canonical skill name: ${entry.name}`);
      out.set(entry.name, full);
    } else {
      collectCanonicalSkills(full, out);
    }
  }
  return out;
}

function validateSkillsParity({
  canonicalRoot = path.join(repoRoot, '.agents', 'skills'),
  compatibilityRoot = path.join(repoRoot, '.claude', 'skills'),
  lockPath = path.join(repoRoot, 'skills-lock.json'),
} = {}) {
  const errors = [];
  const lock = JSON.parse(fs.readFileSync(lockPath, 'utf8'));
  const skills = collectCanonicalSkills(canonicalRoot);
  const lockNames = new Set(Object.keys(lock.skills ?? {}));
  const compatibilityNames = new Set(fs.readdirSync(compatibilityRoot));

  for (const [name, skillDir] of skills) {
    const link = path.join(compatibilityRoot, name);
    let linkExists = true;
    try { fs.lstatSync(link); } catch { linkExists = false; }
    if (!linkExists) {
      errors.push(`parity: missing compatibility link ${name}`);
      continue;
    }
    if (!fs.lstatSync(link).isSymbolicLink()) {
      errors.push(`parity: compatibility entry is not a symlink ${name}`);
      continue;
    }
    const rawTarget = fs.readlinkSync(link);
    if (path.isAbsolute(rawTarget)) {
      errors.push(`parity: compatibility link must be relative ${name}`);
    }
    try {
      if (fs.realpathSync(link) !== fs.realpathSync(skillDir)) {
        errors.push(`parity: compatibility link target mismatch ${name}`);
      }
    } catch {
      errors.push(`parity: compatibility link target missing ${name}`);
    }
    const digest = crypto.createHash('sha256').update(fs.readFileSync(path.join(skillDir, 'SKILL.md'))).digest('hex');
    if (lock.skills?.[name]?.hash !== digest) errors.push(`parity: stale lock hash ${name}`);
  }
  for (const name of lockNames) {
    if (!skills.has(name)) errors.push(`parity: lockfile references missing canonical skill ${name}`);
  }
  for (const name of compatibilityNames) {
    if (!skills.has(name)) errors.push(`parity: compatibility view contains non-canonical entry ${name}`);
  }
  return { canonicalSkills: skills.size, compatibilityEntries: compatibilityNames.size, lockEntries: lockNames.size, errors };
}

function readProjectMappingEvidence() {
  const raw = fs.readFileSync(projectMappingSnapshotPath, 'utf8');
  const snapshot = JSON.parse(raw);
  const snapshotDigest = crypto.createHash('sha256').update(raw).digest('hex');
  const errors = [];
  if (snapshotDigest !== expectedProjectMappingSnapshotDigest) {
    errors.push('project evidence: snapshot digest mismatch');
  }
  if (snapshot.projectNumber !== 32) errors.push('project evidence: expected Project #32 snapshot');
  if (snapshot.repository !== expectedTenant) errors.push(`project evidence: wrong tenant (${snapshot.repository})`);
  if (!nonEmpty(snapshot.mappingDigest)) errors.push('project evidence: missing mappingDigest');
  return {
    snapshotPath: path.relative(repoRoot, projectMappingSnapshotPath),
    snapshotDigest,
    mappingDigest: snapshot.mappingDigest,
    errors,
  };
}

function evaluateFixture(fixture, expectedTenant, projectEvidence) {
  const mapping = fixture.projectMapping;
  const actualErrors = [
    ...validateItem(fixture.item, expectedTenant),
    ...(!mapping
      ? [`${fixture.id}: missing Project #32 mapping evidence`]
      : mapping.expectedDigest !== projectEvidence.mappingDigest
        ? [`${fixture.id}: stale project mapping`]
        : []),
  ];
  const passed = fixture.expect === 'pass' ? actualErrors.length === 0 : actualErrors.length > 0;
  return { id: fixture.id, expected: fixture.expect, passed, errors: actualErrors };
}

function main() {
  const args = parseArgs(process.argv.slice(2));
  const input = JSON.parse(fs.readFileSync(args.input, 'utf8'));
  const inputTenantErrors = input.tenant !== undefined && input.tenant !== expectedTenant
    ? [`input: wrong tenant policy (expected ${expectedTenant})`]
    : [];
  const fixtures = input.fixtures ?? [];
  const projectEvidence = readProjectMappingEvidence();
  const fixtureResults = fixtures.map((fixture) => evaluateFixture(fixture, expectedTenant, projectEvidence));
  const parity = validateSkillsParity();
  const errors = [
    ...inputTenantErrors,
    ...projectEvidence.errors,
    ...fixtureResults.filter((result) => !result.passed).map((result) => `${result.id}: fixture expectation failed`),
    ...parity.errors,
  ];
  const report = {
    status: errors.length === 0 ? 'pass' : 'fail',
    input: path.relative(repoRoot, args.input),
    tenant: expectedTenant,
    projectEvidence: { ...projectEvidence, projectNumber: 32, mode: 'evidence-only', mutationPerformed: false },
    fixtures: fixtureResults,
    parity,
    errors,
  };
  if (args.json) console.log(JSON.stringify(report, null, 2));
  else {
    console.log(`${report.status}: ${fixtureResults.length} fixtures, ${parity.canonicalSkills} canonical skills, ${errors.length} errors`);
    for (const error of errors) console.log(`- ${error}`);
  }
  if (errors.length) process.exitCode = 1;
}

const invokedDirectly = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (invokedDirectly) {
  try { main(); } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}

export { validateItem, validateSkillsParity, evaluateFixture, readProjectMappingEvidence };
