#!/usr/bin/env node
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const repoRoot = process.cwd();
const expectedTenant = 'quantumquirkxyz/DeepPharma';
const projectMappingSnapshotPath = path.join(repoRoot, 'docs', 'quality', 'project-32-mapping.json');
const expectedProjectMappingSnapshotDigest = 'c343e0e9e3e4fbc26a76e79d33d74c58f8e2347d0f1af61a35fcdae91171d42c';
const requiredFields = [
  'id', 'title', 'type', 'initiative', 'milestone', 'area', 'owner',
  'priority', 'risk', 'effort', 'status', 'source', 'acceptanceCriteria',
  'dependencies', 'evidenceStatus', 'evidence', 'reviewers', 'labels', 'phase',
  'createdAt', 'updatedAt', 'releaseTarget',
];
// The planning fields Project #32 must expose before a work item can mirror its
// contract. Each key is a work-item field; each value is the Project field name.
const requiredPlanningFieldKeys = [
  'title', 'status', 'area', 'initiative', 'priority', 'risk', 'effort',
  'release', 'evidenceStatus', 'validationGate', 'workflowState', 'milestone',
  'owner', 'reviewers', 'requirementId', 'useCase', 'adr', 'dependencies',
  'epic', 'parent', 'targetDate',
];
const requiredMilestonePrefixes = ['M0', 'M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'M7', 'M8', 'M9'];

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

function isPlainObject(value) {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function validateProjectMappingSnapshot(snapshot, tenant = expectedTenant) {
  const errors = [];
  if (snapshot.projectNumber !== 32) errors.push('project evidence: expected Project #32 snapshot');
  if (snapshot.repository !== tenant) errors.push(`project evidence: wrong tenant (${snapshot.repository})`);
  if (Array.isArray(snapshot.owner) || !nonEmpty(snapshot.owner)) {
    errors.push('project evidence: owner must identify exactly one owner');
  }
  if (!nonEmpty(snapshot.mappingDigest)) errors.push('project evidence: missing mappingDigest');

  const fields = Array.isArray(snapshot.fields) ? snapshot.fields : [];
  const fieldNames = new Set(fields.map((field) => field?.name).filter(nonEmpty));
  if (fieldNames.size === 0) errors.push('project evidence: missing field inventory');

  if (!nonEmpty(snapshot.membershipScope)) {
    errors.push('project evidence: missing membershipScope capture boundary');
  }

  const planningFields = snapshot.planningFields;
  let resolvedPlanningFields = 0;
  if (!isPlainObject(planningFields)) {
    errors.push('project evidence: missing planning field mappings');
  } else {
    for (const key of requiredPlanningFieldKeys) {
      if (!nonEmpty(planningFields[key])) {
        errors.push(`project evidence: missing planning field mapping ${key}`);
        continue;
      }
      if (!fieldNames.has(planningFields[key])) {
        errors.push(`project evidence: planning field ${key} maps to unknown field ${planningFields[key]}`);
        continue;
      }
      resolvedPlanningFields += 1;
    }
  }

  const milestoneOptions = Array.isArray(snapshot.milestoneOptions) ? snapshot.milestoneOptions : [];
  if (milestoneOptions.length === 0) errors.push('project evidence: missing milestone options');
  for (const prefix of requiredMilestonePrefixes) {
    if (!milestoneOptions.some((option) => nonEmpty(option) && option.startsWith(`${prefix} `))) {
      errors.push(`project evidence: missing milestone option ${prefix}`);
    }
  }

  const membership = Array.isArray(snapshot.membership) ? snapshot.membership : [];
  if (membership.length === 0) errors.push('project evidence: missing Project membership');
  for (const entry of membership) {
    const label = entry?.number ?? '<unknown>';
    if (!Number.isInteger(entry?.number)) errors.push(`project evidence: membership ${label} has no issue number`);
    if (!nonEmpty(entry?.type)) errors.push(`project evidence: membership ${label} has no type`);
    if (!nonEmpty(entry?.milestone)) errors.push(`project evidence: membership ${label} has no milestone`);
  }

  return {
    errors,
    owner: snapshot.owner,
    membershipCount: membership.length,
    planningFieldCount: resolvedPlanningFields,
    milestoneOptionsCount: milestoneOptions.length,
  };
}

function readProjectMappingEvidence() {
  const raw = fs.readFileSync(projectMappingSnapshotPath, 'utf8');
  const snapshot = JSON.parse(raw);
  const snapshotDigest = crypto.createHash('sha256').update(raw).digest('hex');
  const report = validateProjectMappingSnapshot(snapshot);
  const errors = [...report.errors];
  if (snapshotDigest !== expectedProjectMappingSnapshotDigest) {
    errors.unshift('project evidence: snapshot digest mismatch');
  }
  return {
    snapshotPath: path.relative(repoRoot, projectMappingSnapshotPath),
    snapshotDigest,
    mappingDigest: snapshot.mappingDigest,
    owner: report.owner,
    membershipCount: report.membershipCount,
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

export { validateItem, validateSkillsParity, evaluateFixture, readProjectMappingEvidence, validateProjectMappingSnapshot };
