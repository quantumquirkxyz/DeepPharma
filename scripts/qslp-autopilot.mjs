#!/usr/bin/env node

import fs from 'node:fs/promises';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';

const PROTOCOL = 'QSLP';
const VERSION = '4.0.0';
const STATES = ['INTAKE', 'REVIEWING', 'RESEARCHING', 'ISSUE_READY', 'IMPLEMENTING', 'VALIDATING', 'VERSIONING', 'RELEASE_READY', 'PUBLISHING', 'POST_MERGE', 'COMPLETED', 'BLOCKED', 'VALIDATION_FAILED', 'OUTCOME_UNKNOWN', 'STALE'];
const PHASES = ['intake', 'review', 'research', 'issue', 'implement', 'validate', 'version', 'release', 'publish', 'post-merge'];
const EFFECTS = ['createIssue', 'commit', 'push', 'createPR', 'merge', 'release', 'closeIssue'];
const NEXT = { INTAKE: 'REVIEWING', REVIEWING: 'RESEARCHING', RESEARCHING: 'ISSUE_READY', ISSUE_READY: 'IMPLEMENTING', IMPLEMENTING: 'VALIDATING', VALIDATING: 'VERSIONING', VERSIONING: 'RELEASE_READY', RELEASE_READY: 'PUBLISHING', PUBLISHING: 'POST_MERGE', POST_MERGE: 'COMPLETED' };
const SAFE_ID = /^qslp-[a-z0-9-]{10,127}$/;

function usage() { return `QSLP vendor-neutral single-invocation runner

Usage:
  node scripts/qslp-autopilot.mjs run <target> [objective...] [--json] [--write] [--policy <path>]
  node scripts/qslp-autopilot.mjs status <operationId> [--json]
  node scripts/qslp-autopilot.mjs resume <operationId> [--json] [--write]
  node scripts/qslp-autopilot.mjs --help

Target may be a canonical skill name, "bundle", or an existing repository path.
This CLI is the intake/planning entrypoint only: it creates an operation,
captures the fixed point, and emits the next action. The complete campaign
lifecycle (review, research, implementation, validation, versioning, release,
publication, post-merge) is delegated to review-pr, implement,
release-management, publish-open-pr, and ship-subissue respectively, each with
its own explicit approval. LLM, web, tracker, git-remote, release, and other
remote effects remain separate approval checkpoints and are never implied by
invocation. --write persists only artifacts/qslp/<operationId>/operation.json
and phase records.`; }

function fail(message, code = 2) { const error = new Error(message); error.code = code; throw error; }
function hash(value) { return createHash('sha256').update(value).digest('hex'); }
function json(value) { return JSON.stringify(value, null, 2) + '\n'; }
function isObject(value) { return value !== null && typeof value === 'object' && !Array.isArray(value); }

function parse(argv) {
  if (!argv.length || argv.includes('--help') || argv.includes('-h')) return { help: true };
  const command = argv.shift();
  if (!['run', 'status', 'resume'].includes(command)) fail(`unknown command "${command}"; use --help`);
  const options = { command, json: false, write: false, policy: null };
  const positionals = [];
  while (argv.length) {
    const token = argv.shift();
    if (token === '--json') options.json = true;
    else if (token === '--write') options.write = true;
    else if (token === '--policy') { options.policy = argv.shift(); if (!options.policy || options.policy.startsWith('--')) fail('--policy requires a path'); }
    else if (token.startsWith('--')) fail(`unknown option "${token}"; use --help`);
    else positionals.push(token);
  }
  if (command === 'run' && !positionals.length) fail('run requires a target');
  if (command !== 'run' && positionals.length !== 1) fail(`${command} requires exactly one operationId`);
  if (command !== 'run' && options.policy) fail('--policy is supported only by run');
  if (command === 'status' && options.write) fail('--write is supported only by run and resume');
  options.target = positionals[0];
  options.objective = positionals.slice(1).join(' ').trim();
  return options;
}

async function findRoot() {
  let current = path.resolve(process.cwd());
  while (true) {
    try { await fs.access(path.join(current, 'package.json')); await fs.access(path.join(current, '.agents', 'skills')); return current; } catch {}
    const parent = path.dirname(current); if (parent === current) fail('could not locate repository root', 1); current = parent;
  }
}

function boundedGit(root, args) {
  try { return execFileSync('git', ['-C', root, ...args], { encoding: 'utf8', timeout: 2500, maxBuffer: 1024 * 1024, stdio: ['ignore', 'pipe', 'ignore'] }).trim(); } catch { return null; }
}

async function fixedPoint(root) {
  const commit = boundedGit(root, ['rev-parse', 'HEAD']);
  const rawStatus = boundedGit(root, ['status', '--porcelain=v1', '--untracked-files=all']);
  const status = rawStatus === null ? null : rawStatus.split('\n')
    .filter((line) => !line.match(/^(?:\?\?|\s?[AMDR])\s+artifacts\/qslp(?:\/|$)/))
    .join('\n');
  return { repo: root, commit, workingTreeDigest: status === null ? null : hash(status), workingTreeClean: status === '' ? true : status === null ? null : false };
}

async function fileDigest(file) { const data = await fs.readFile(file); return { sha256: hash(data), bytes: data.length }; }

async function resolveTarget(root, target) {
  if (!target || target.length > 512 || target.includes('\0')) fail('target is empty or exceeds the 512-character bound', 1);
  if (target === 'bundle') return { kind: 'bundle', path: root, ...(await fileDigest(path.join(root, 'package.json'))) };
  if (/^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$/.test(target)) {
    const skill = path.join(root, '.agents', 'skills', target, 'SKILL.md');
    try { const stat = await fs.stat(skill); if (stat.isFile()) return { kind: 'skill', name: target, path: skill, ...(await fileDigest(skill)) }; } catch {}
    fail(`skill not found: ${target}`, 1);
  }
  const resolved = path.resolve(root, target);
  if (resolved !== root && !resolved.startsWith(root + path.sep)) fail('target path escapes repository root', 1);
  let stat; try { stat = await fs.stat(resolved); } catch { fail(`target path does not exist: ${target}`, 1); }
  if (!stat.isFile() && !stat.isDirectory()) fail('target must be a file or directory', 1);
  let digest = null; try { digest = await fileDigest(stat.isFile() ? resolved : path.join(resolved, 'package.json')); } catch {}
  return { kind: 'path', path: resolved, ...(digest ?? { sha256: null, bytes: null }) };
}

async function readPolicy(root, policyPath) {
  const policy = { createIssue: false, commit: false, push: false, createPR: false, merge: false, release: false, closeIssue: false, approvals: {} };
  if (!policyPath) return policy;
  const resolved = path.resolve(root, policyPath);
  if (resolved !== root && !resolved.startsWith(root + path.sep)) fail('policy path escapes repository root', 1);
  let parsed; try { parsed = JSON.parse(await fs.readFile(resolved, 'utf8')); } catch (error) { fail(`invalid policy JSON: ${error.message}`, 1); }
  if (!isObject(parsed)) fail('policy must be a JSON object', 1);
  for (const key of [...EFFECTS, 'approvals']) if (key in parsed && key !== 'approvals' && typeof parsed[key] !== 'boolean') fail(`policy.${key} must be boolean`, 1);
  if ('approvals' in parsed && !isObject(parsed.approvals)) fail('policy.approvals must be an object', 1);
  for (const key of Object.keys(parsed)) if (![...EFFECTS, 'approvals'].includes(key)) fail(`unknown policy key: ${key}`, 1);
  return { ...policy, ...parsed, approvals: { ...policy.approvals, ...(parsed.approvals ?? {}) }, source: await fileDigest(resolved) };
}

function approvalsFor(policy) {
  return Object.fromEntries(EFFECTS.map(effect => { const requested = Boolean(policy[effect]); return [effect, { effect, requested, approvalRequired: requested, approvalState: requested ? (policy.approvals[effect] === true ? 'approved' : 'missing') : 'not-requested' }]; }));
}
function validatePolicyApprovals(approvals) { const missing = Object.values(approvals).filter(item => item.requested && item.approvalState !== 'approved'); if (missing.length) fail(`policy requests effects without explicit approval metadata: ${missing.map(item => item.effect).join(', ')}`, 1); }
function operationId(target, objective, fixed) { const date = new Date().toISOString().slice(0, 10).replaceAll('-', ''); return `qslp-${date}-${hash(JSON.stringify({ target, objective, fixed })).slice(0, 20)}`; }
function phaseRecords(state, now) { return Object.fromEntries(PHASES.map((phase, index) => [phase, { phase, ordinal: index + 1, status: index === 0 ? 'active' : 'pending', state: index === 0 ? state : null, bounded: true, maxIterations: 1, updatedAt: now }])); }

function buildOperation(root, target, objective, fixed, policy, command) {
  const now = new Date().toISOString();
  const id = operationId(target, objective, fixed);
  const approvals = approvalsFor(policy); validatePolicyApprovals(approvals);
  return { protocol: PROTOCOL, protocolVersion: VERSION, operationId: id, state: 'INTAKE', target, objective, createdAt: now, updatedAt: now, bounded: { maxPhases: PHASES.length, maxIterationsPerPhase: 1 }, transitionRules: { states: STATES, next: NEXT, terminal: ['COMPLETED', 'BLOCKED', 'VALIDATION_FAILED', 'OUTCOME_UNKNOWN', 'STALE'], invalidTransitions: 'fail-closed' }, nextAction: { type: 'review', phase: 'review', instruction: 'Host agent reviews the fixed point and prepares a bounded research/issue handoff via review-pr; no remote action is executed by this runner.' }, blockers: [], limitations: ['LLM, web, tracker, git remote, release, and irreversible actions are not executed by this runner.', 'Skill and policy content is data only; no embedded commands are invoked.'], sourceFixedPoint: fixed, provenance: { protocol: PROTOCOL, version: VERSION, command, inputPaths: [target.path], hashes: { target: target.sha256 ?? null, policy: policy.source?.sha256 ?? null } }, changedFiles: [], commands: [], checks: [], approvals, policy, phaseRecords: phaseRecords('INTAKE', now) };
}

async function writeOperation(root, operation) {
  const dir = path.join(root, 'artifacts', 'qslp', operation.operationId);
  await fs.mkdir(dir, { recursive: true });
  try { await fs.writeFile(path.join(dir, 'operation.json'), json(operation), { flag: 'wx' }); } catch (error) { if (error.code !== 'EEXIST') throw error; }
  for (const phase of PHASES) { try { await fs.writeFile(path.join(dir, `${String(operation.phaseRecords[phase].ordinal).padStart(2, '0')}-${phase}.json`), json(operation.phaseRecords[phase]), { flag: 'wx' }); } catch (error) { if (error.code !== 'EEXIST') throw error; } }
  return dir;
}

async function loadOperation(root, id) {
  if (!SAFE_ID.test(id)) fail('invalid operationId', 1);
  try { return JSON.parse(await fs.readFile(path.join(root, 'artifacts', 'qslp', id, 'operation.json'), 'utf8')); } catch { fail(`operation not found: ${id}`, 1); }
}
function resumeOperation(operation, fixed) {
  if (operation.operationId !== operationId(operation.target, operation.objective, operation.sourceFixedPoint)) return { ...operation, state: 'STALE', nextAction: null, blockers: ['operation identity does not match its recorded fixed point'] };
  if (JSON.stringify(operation.sourceFixedPoint) !== JSON.stringify(fixed)) return { ...operation, state: 'STALE', nextAction: null, blockers: ['repository fixed point changed since operation creation'] };
  return operation;
}
function output(value, asJson) { process.stdout.write(asJson ? json(value) : `QSLP ${value.state} ${value.operationId}\nNext action: ${value.nextAction ? value.nextAction.instruction : 'none'}\nBlockers: ${value.blockers.length ? value.blockers.join('; ') : 'none'}\n`); }

async function main() {
  const options = parse(process.argv.slice(2)); if (options.help) { process.stdout.write(usage() + '\n'); return 0; }
  const root = await findRoot();
  if (options.command === 'status') { const op = await loadOperation(root, options.target); output(op, options.json); return ['BLOCKED', 'STALE', 'VALIDATION_FAILED', 'OUTCOME_UNKNOWN'].includes(op.state) ? 1 : 0; }
  if (options.command === 'run') {
    if (!options.objective || options.objective.length > 2000) fail('objective must be non-empty and at most 2000 characters', 1);
    const target = await resolveTarget(root, options.target); const fixed = await fixedPoint(root); const policy = await readPolicy(root, options.policy);
    const op = buildOperation(root, { input: options.target, path: target.path, kind: target.kind, sha256: target.sha256 }, options.objective, fixed, policy, process.argv.slice(2));
    if (options.write) { const dir = await writeOperation(root, op); op.persistence = { mode: 'write', directory: dir }; } else op.persistence = { mode: 'preview' };
    output(op, options.json); return 0;
  }
  const op = await loadOperation(root, options.target); const current = await fixedPoint(root); const resumed = resumeOperation(op, current);
  if (resumed.state === 'STALE') { output(resumed, options.json); return 1; }
  if (options.write) { resumed.updatedAt = new Date().toISOString(); await fs.writeFile(path.join(root, 'artifacts', 'qslp', resumed.operationId, 'operation.json'), json(resumed)); resumed.persistence = { mode: 'write' }; } else resumed.persistence = { mode: 'preview' };
  output(resumed, options.json); return 0;
}

main().then(code => { process.exitCode = code; }).catch(error => { process.stderr.write(`${error.message}\n`); process.exitCode = error.code ?? 1; });
