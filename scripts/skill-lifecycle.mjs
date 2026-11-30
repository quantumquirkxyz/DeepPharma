#!/usr/bin/env node

// QSLP: Quirk Skills Lifecycle Protocol.
// This CLI reads repository metadata and emits bounded lifecycle artifacts. It
// never executes skill content or mutating git/tracker/release operations.
import fs from 'node:fs/promises';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { constants as FS_CONSTANTS, lstatSync, readFileSync } from 'node:fs';

const PROTOCOL = 'QSLP';
const PROTOCOL_VERSION = '1.0.0';
const COMMANDS = new Set(['status', 'review', 'research', 'issue', 'version-check', 'release-check', 'full']);
const PERSPECTIVES = [
  ['technical-contract', 'Contract structure, inputs, outputs, stop condition, and verification evidence.'],
  ['security-authority', 'Trust tier, side effects, authority boundaries, prompt injection, and secret handling.'],
  ['agentic-routing', 'Trigger language, routing precision, exclusions, and handoff behavior.'],
  ['compatibility', 'Supported agents, repository versions, generated views, and migration constraints.'],
  ['documentation-ux', 'Clarity, discoverability, examples, terminology, and consumer ergonomics.'],
  ['performance-cost-reliability', 'Budgets, latency, resource use, retries, determinism, and failure behavior.'],
  ['maintainability-evolution', 'Dependencies, versioning, change seams, tests, and retirement posture.'],
  ['community-adoption', 'Adoption evidence, contribution path, feedback, and user value.'],
];
const REQUIRED_FILES = [
  'CONTEXT.md',
  'README.md',
  'VERSION',
  'package.json',
  'registry.yaml',
  'skills.json',
  'skills-lock.json',
  '.claude-plugin/plugin.json',
  '.claude-plugin/marketplace.json',
];
const SKILL_NAME = /^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$/;
const SEMVER = /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$/;
const ARTIFACT_MAX_BYTES = 8 * 1024 * 1024;
const SOURCE_GIT_TIMEOUT_MS = 5000;
const SOURCE_STATUS_MAX_BYTES = 2 * 1024 * 1024;
const SOURCE_DIFF_MAX_BYTES = 4 * 1024 * 1024;
const SOURCE_UNTRACKED_MAX_FILES = 512;
const SOURCE_UNTRACKED_FILE_MAX_BYTES = 2 * 1024 * 1024;
const SOURCE_UNTRACKED_TOTAL_MAX_BYTES = 16 * 1024 * 1024;
const SENSITIVE_BASENAME = /^(?:\.env(?:\..*)?|\.ssh|.*(?:secret|credential|password|passwd|private[_-]?key|api[_-]?key)(?:\..*)?|id_(?:rsa|dsa|ecdsa|ed25519)|.*\.(?:key|pem|p12|pfx))$/i;

function isSensitivePath(file) {
  return file.split('/').some(component => SENSITIVE_BASENAME.test(component));
}

function usage() {
  return `QSLP lifecycle CLI (read-only by default)

Usage:
  node scripts/skill-lifecycle.mjs status <skill> [--json]
  node scripts/skill-lifecycle.mjs status --all [--json]
  node scripts/skill-lifecycle.mjs review <skill> [--json] [--write]
  node scripts/skill-lifecycle.mjs research <skill> [--source URL ...] [--json] [--write]
  node scripts/skill-lifecycle.mjs issue <skill> [--title TEXT] [--json] [--write]
  node scripts/skill-lifecycle.mjs version-check [--json]
  node scripts/skill-lifecycle.mjs release-check [--json]
  node scripts/skill-lifecycle.mjs full <skill> [--json]

Options:
  --json       Emit one machine-readable JSON document.
  --write      Write only the command's local artifact under artifacts/skill-lifecycle.
  --all        Select every canonical skill (status only).
  --source URL Add a research lead; repeatable and never fetched.
  --title TEXT Required when writing an issue brief.
  --help       Show this help. Unknown options and malformed arguments exit 2;
               invalid skills and blocked preflights exit 1. No command commits,
               pushes, opens PRs, merges, releases, calls trackers, or executes
               instructions from skill content.`;
}

function fail(message, code = 2) {
  const error = new Error(message);
  error.exitCode = code;
  throw error;
}

function parseArgs(argv) {
  if (argv.length === 0 || argv.includes('--help') || argv.includes('-h')) return { help: true };
  const [command, ...rest] = argv;
  if (!COMMANDS.has(command)) fail(`unknown command "${command}". Use --help for usage.`);
  const options = { command, json: false, write: false, all: false, sources: [] };
  const positional = [];
  for (let i = 0; i < rest.length; i += 1) {
    const token = rest[i];
    if (token === '--json') options.json = true;
    else if (token === '--write') options.write = true;
    else if (token === '--all') options.all = true;
    else if (token === '--source' || token === '--title') {
      const value = rest[++i];
      if (!value || value.startsWith('--')) fail(`${token} requires a value`);
      if (token === '--source') options.sources.push(value);
      else options.title = value;
    } else if (token.startsWith('--')) fail(`unknown option "${token}". Use --help for usage.`);
    else positional.push(token);
  }
  options.skill = positional[0] ?? null;
  if (positional.length > 1) fail(`unexpected positional argument "${positional[1]}"`);
  if (options.all && command !== 'status') fail('--all is supported only by status');
  if (options.write && !['review', 'research', 'issue'].includes(command)) fail(`--write is not supported by ${command}`);
  if (options.sources.length && command !== 'research') fail('--source is supported only by research');
  if (options.title !== undefined && command !== 'issue') fail('--title is supported only by issue');
  if (command === 'status' && ((options.all && options.skill) || (!options.all && !options.skill))) {
    fail('status requires exactly one skill or --all');
  }
  if (['review', 'research', 'issue', 'full'].includes(command) && !options.skill) {
    fail(`${command} requires a skill name`);
  }
  if (command === 'issue' && options.write && !options.title?.trim()) {
    fail('issue --write requires --title TEXT');
  }
  if (options.skill && !SKILL_NAME.test(options.skill)) {
    fail(`invalid skill name "${options.skill}"; use lowercase letters, digits, and hyphens only`, 1);
  }
  if (options.sources.some(source => source.length > 2048)) fail('source URL exceeds the 2048-character bound', 1);
  if (options.sources.length > 32) fail('at most 32 source URLs are supported', 1);
  if (options.title && options.title.length > 300) fail('issue title exceeds the 300-character bound', 1);
  return options;
}

async function findRepoRoot() {
  let current = path.resolve(process.cwd());
  while (true) {
    const markers = await Promise.all([
      isDirectory(path.join(current, '.agents', 'skills')),
      isFile(path.join(current, 'skills-lock.json')),
    ]);
    if (markers.every(Boolean)) return current;
    const parent = path.dirname(current);
    if (parent === current) fail('could not locate repository root from the current directory', 1);
    current = parent;
  }
}

async function isFile(filePath) {
  try { return (await fs.stat(filePath)).isFile(); } catch { return false; }
}

async function isDirectory(directoryPath) {
  try { return (await fs.stat(directoryPath)).isDirectory(); } catch { return false; }
}

function relative(root, filePath) {
  return path.relative(root, filePath).split(path.sep).join('/');
}

function unquote(value) {
  const trimmed = value.trim();
  if (trimmed.length >= 2 && trimmed[0] === '"' && trimmed.at(-1) === '"') {
    try { return JSON.parse(trimmed); } catch { return trimmed.slice(1, -1); }
  }
  if (trimmed.length >= 2 && trimmed[0] === "'" && trimmed.at(-1) === "'") {
    return trimmed.slice(1, -1).replaceAll("''", "'");
  }
  return trimmed;
}

function splitInline(value) {
  const values = [];
  let current = '';
  let quote = null;
  for (const character of value) {
    if ((character === '"' || character === "'") && (!quote || quote === character)) quote = quote ? null : character;
    if (character === ',' && !quote) {
      values.push(unquote(current));
      current = '';
    } else current += character;
  }
  if (current.trim() || values.length) values.push(unquote(current));
  return values.filter(valueItem => valueItem !== '');
}

function parseScalar(raw) {
  const value = raw.trim();
  if (value === '') return null;
  if (value === 'true') return true;
  if (value === 'false') return false;
  if (value === 'null' || value === '~') return null;
  if (value.startsWith('[') && value.endsWith(']')) return splitInline(value.slice(1, -1));
  return unquote(value);
}

// Deliberately supports only the frontmatter subset used by this bundle. It
// does not interpret YAML tags, anchors, expressions, or object constructors.
function parseFrontmatter(text) {
  const match = text.match(/^(?:\uFEFF)?---\s*\r?\n([\s\S]*?)\r?\n---\s*(?:\r?\n|$)/);
  if (!match) return {};
  const lines = match[1].split(/\r?\n/);
  const result = {};
  for (let index = 0; index < lines.length; index += 1) {
    const line = lines[index];
    const keyValue = line.match(/^([A-Za-z][A-Za-z0-9_-]*):(?:\s*(.*))?$/);
    if (!keyValue) continue;
    const key = keyValue[1];
    const raw = keyValue[2] ?? '';
    if (raw === '|' || raw === '>') {
      const block = [];
      while (index + 1 < lines.length && /^\s+/.test(lines[index + 1])) {
        index += 1;
        block.push(lines[index].replace(/^\s{2}/, '').trimEnd());
      }
      result[key] = raw === '>' ? block.join(' ').trim() : block.join('\n').trimEnd();
      continue;
    }
    if (raw.trim() === '') {
      const list = [];
      let cursor = index + 1;
      while (cursor < lines.length) {
        const item = lines[cursor].match(/^\s+-\s*(.*)$/);
        if (!item) break;
        list.push(parseScalar(item[1]));
        cursor += 1;
      }
      if (list.length) {
        result[key] = list;
        index = cursor - 1;
      } else result[key] = null;
      continue;
    }
    result[key] = parseScalar(raw);
  }
  return result;
}

async function sha256File(filePath) {
  const bytes = await fs.readFile(filePath);
  return { sha256: createHash('sha256').update(bytes).digest('hex'), bytes: bytes.length };
}

async function readJson(filePath, label = filePath) {
  try { return JSON.parse(await fs.readFile(filePath, 'utf8')); }
  catch (error) { fail(`could not parse ${label}: ${error.message}`, 1); }
}

async function discoverSkills(root) {
  const skillsRoot = path.join(root, '.agents', 'skills');
  const found = [];
  const domains = (await fs.readdir(skillsRoot, { withFileTypes: true }))
    .filter(entry => entry.isDirectory() && !entry.isSymbolicLink())
    .sort((a, b) => a.name.localeCompare(b.name, 'en'));
  for (const domainEntry of domains) {
    const domain = domainEntry.name;
    const domainPath = path.join(skillsRoot, domain);
    const skillEntries = (await fs.readdir(domainPath, { withFileTypes: true }))
      .filter(entry => entry.isDirectory() && !entry.isSymbolicLink())
      .sort((a, b) => a.name.localeCompare(b.name, 'en'));
    for (const skillEntry of skillEntries) {
      const name = skillEntry.name;
      const directory = path.join(domainPath, name);
      const filePath = path.join(directory, 'SKILL.md');
      if (!(await isFile(filePath))) continue;
      if (!SKILL_NAME.test(name)) continue;
      const text = await fs.readFile(filePath, 'utf8');
      const frontmatter = parseFrontmatter(text);
      const file = await sha256File(filePath);
      found.push({
        name,
        domain,
        path: relative(root, directory),
        skillPath: relative(root, filePath),
        sha256: file.sha256,
        bytes: file.bytes,
        frontmatter: {
          name: frontmatter.name ?? null,
          version: frontmatter.version ?? null,
          category: frontmatter.category ?? null,
          maturity: frontmatter.maturity ?? null,
          risk: frontmatter.risk ?? null,
          trustTier: frontmatter.trustTier ?? null,
        },
      });
    }
  }
  found.sort((a, b) => a.name.localeCompare(b.name, 'en') || a.path.localeCompare(b.path, 'en'));
  const duplicates = found.filter((entry, index) => found.findIndex(candidate => candidate.name === entry.name) !== index);
  if (duplicates.length) fail(`duplicate canonical skill names: ${[...new Set(duplicates.map(entry => entry.name))].join(', ')}`, 1);
  return found;
}

async function loadLock(root) {
  const lockPath = path.join(root, 'skills-lock.json');
  if (!(await isFile(lockPath))) return { path: relative(root, lockPath), skills: {}, exists: false, hash: null };
  const lock = await readJson(lockPath, 'skills-lock.json');
  return { path: relative(root, lockPath), skills: lock?.skills && typeof lock.skills === 'object' ? lock.skills : {}, exists: true, hash: (await sha256File(lockPath)).sha256 };
}

async function generatedViews(root, skill) {
  const direct = path.join(root, '.agents', 'skills', skill.name);
  let directStat = null;
  try { directStat = await fs.lstat(direct); } catch {}
  const aliasName = directStat && !directStat.isSymbolicLink() ? `${skill.domain}-${skill.name}` : skill.name;
  const rootReal = await fs.realpath(root);
  const canonicalPath = path.join(root, skill.path);
  let expectedReal = null;
  try { expectedReal = await fs.realpath(canonicalPath); } catch {}
  const expectedWithinRoot = expectedReal && isWithin(rootReal, expectedReal);
  const paths = [
    { path: `.agents/skills/${aliasName}`, view: 'agent-standard' },
    { path: `.claude/skills/${skill.name}`, view: 'claude-compatibility' },
  ];
  return Promise.all(paths.map(async entry => {
    const full = path.join(root, entry.path);
    let stat = null;
    try { stat = await fs.lstat(full); } catch {}
    const type = stat ? (stat.isSymbolicLink() ? 'symlink' : stat.isDirectory() ? 'directory' : stat.isFile() ? 'file' : 'other') : null;
    const result = {
      ...entry,
      exists: stat !== null,
      type,
      status: stat === null ? 'missing' : 'mismatch',
      expectedTarget: skill.path,
      resolvedTarget: null,
    };
    if (!stat) return result;
    try {
      const resolved = await fs.realpath(full);
      result.resolvedTarget = isWithin(rootReal, resolved) ? relative(rootReal, resolved) : resolved;
      if (type === 'symlink' && expectedWithinRoot && resolved === expectedReal) result.status = 'match';
      else if (type === 'symlink' && !expectedReal) result.status = 'broken';
    } catch {
      result.status = type === 'symlink' ? 'broken' : 'mismatch';
    }
    if (!expectedReal) result.expectedTargetStatus = 'unresolvable';
    else if (!expectedWithinRoot) result.expectedTargetStatus = 'outside-repository';
    return result;
  }));
}

function isWithin(root, candidate) {
  const remainder = path.relative(root, candidate);
  return remainder === '' || (!remainder.startsWith('..' + path.sep) && remainder !== '..' && !path.isAbsolute(remainder));
}

async function buildStatus(root, requestedSkill = null) {
  const skills = await discoverSkills(root);
  const lock = await loadLock(root);
  const selected = requestedSkill ? skills.filter(skill => skill.name === requestedSkill) : skills;
  if (requestedSkill && selected.length === 0) fail(`skill "${requestedSkill}" was not found under .agents/skills/<domain>/`, 1);
  const entries = await Promise.all(selected.map(async skill => {
    const locked = lock.skills[skill.name];
    const lockStatus = !locked?.hash ? 'missing' : locked.hash === skill.sha256 ? 'match' : 'mismatch';
    return {
      name: skill.name,
      domain: skill.domain,
      path: skill.path,
      skillPath: skill.skillPath,
      sha256: skill.sha256,
      bytes: skill.bytes,
      frontmatter: skill.frontmatter,
      lock: { status: lockStatus, expectedSha256: locked?.hash ?? null, revision: locked?.revision ?? null, sourceType: locked?.sourceType ?? null },
      generatedViews: await generatedViews(root, skill),
    };
  }));
  const canonicalNames = new Set(skills.map(skill => skill.name));
  const extra = Object.keys(lock.skills).filter(name => !canonicalNames.has(name)).sort((a, b) => a.localeCompare(b, 'en'));
  const selectedLockProblems = entries.filter(entry => entry.lock.status !== 'match').map(entry => ({ name: entry.name, status: entry.lock.status }));
  const selectedGeneratedViewProblems = entries.flatMap(entry => entry.generatedViews
    .filter(view => view.status !== 'match')
    .map(view => ({ name: entry.name, path: view.path, status: view.status, expectedTarget: view.expectedTarget, resolvedTarget: view.resolvedTarget })));
  return {
    selected: requestedSkill ?? '--all',
    counts: { canonical: skills.length, selected: entries.length, lockExtra: extra.length },
    entries,
    lockStatus: {
      overall: lock.exists && selectedLockProblems.length === 0 && selectedGeneratedViewProblems.length === 0 && (requestedSkill || extra.length === 0) ? 'clean' : 'drift',
      selected: selectedLockProblems,
      generatedViews: selectedGeneratedViewProblems,
      extra,
      lockFile: lock.path,
      lockExists: lock.exists,
    },
    _allSkills: skills,
    _lockHash: lock.hash,
  };
}

function provenance(root, command, timestamp, inputPaths, hashes, writeMode, { parentIds = [], generatedFrom = [], evidenceIds = [] } = {}) {
  const sourceRefs = [...new Set(inputPaths)].sort((a, b) => a.localeCompare(b, 'en'));
  return {
    protocol: PROTOCOL,
    protocolVersion: PROTOCOL_VERSION,
    repoRoot: root,
    command,
    timestamp,
    inputPaths: sourceRefs,
    hashes: Object.fromEntries(Object.entries(hashes).sort(([a], [b]) => a.localeCompare(b, 'en'))),
    writeMode,
    parentIds: [...new Set(parentIds)].sort((a, b) => a.localeCompare(b, 'en')),
    sourceRefs,
    generatedFrom: [...new Set(generatedFrom)].sort((a, b) => a.localeCompare(b, 'en')),
    evidenceIds: [...new Set(evidenceIds)].sort((a, b) => a.localeCompare(b, 'en')),
    limitations: [],
  };
}

function sourceFixedPoint(root) {
  const commit = safeGit(root, ['rev-parse', 'HEAD']);
  const limitations = [];
  const worktree = safeGitBuffer(root, ['status', '--porcelain=v1', '--untracked-files=all', '-z'], SOURCE_STATUS_MAX_BYTES);
  const diff = safeGitBuffer(root, ['diff', '--no-ext-diff', '--binary', 'HEAD'], SOURCE_DIFF_MAX_BYTES);
  let workingTreeDigest = null;
  if (!commit.available) limitations.push(`repository commit unavailable: ${commit.reason}`);
  if (!worktree.available) limitations.push(`working-tree status unavailable: ${worktree.reason}`);
  if (!diff.available) limitations.push(`tracked working-tree diff unavailable: ${diff.reason}`);
  if (worktree.available && diff.available) {
    const untrackedPaths = worktree.value.toString('utf8').split('\0')
      .filter(record => record.startsWith('?? '))
      .map(record => record.slice(3))
      .filter(Boolean)
      .sort((a, b) => a.localeCompare(b, 'en'));
    const untracked = [];
    let totalBytes = 0;
    if (untrackedPaths.length > SOURCE_UNTRACKED_MAX_FILES) {
      limitations.push(`untracked file count exceeds ${SOURCE_UNTRACKED_MAX_FILES}`);
    } else {
      for (const file of untrackedPaths) {
        const fullPath = path.resolve(root, file);
        if (!isWithin(root, fullPath)) {
          limitations.push('untracked file path escaped repository root');
          break;
        }
        if (isSensitivePath(file)) {
          limitations.push('sensitive-looking untracked paths were excluded from fixed-point hashing');
          break;
        }
        let stat;
        try { stat = lstatSync(fullPath); }
        catch (error) {
          limitations.push(`untracked file could not be inspected: ${error.message}`);
          break;
        }
        if (!stat.isFile()) {
          limitations.push('untracked non-regular file encountered');
          break;
        }
        if (stat.size > SOURCE_UNTRACKED_FILE_MAX_BYTES || totalBytes + stat.size > SOURCE_UNTRACKED_TOTAL_MAX_BYTES) {
          limitations.push(`untracked file content exceeds the ${SOURCE_UNTRACKED_TOTAL_MAX_BYTES}-byte hashing bound`);
          break;
        }
        try {
          const bytes = readFileSync(fullPath);
          totalBytes += bytes.length;
          untracked.push({ path: file, bytes: bytes.length, sha256: createHash('sha256').update(bytes).digest('hex') });
        } catch (error) {
          limitations.push(`untracked file content could not be hashed: ${error.message}`);
          break;
        }
      }
    }
    if (!limitations.length) {
      const material = Buffer.concat([
        Buffer.from('tracked-diff\0', 'utf8'),
        diff.value,
        Buffer.from('\0untracked-files\0', 'utf8'),
        Buffer.from(JSON.stringify(untracked), 'utf8'),
      ]);
      workingTreeDigest = createHash('sha256').update(material).digest('hex');
    }
  }
  return {
    repository: path.basename(root),
    commit: commit.available && commit.value ? commit.value : null,
    workingTreeDigest,
    limitations,
  };
}

function artifactEnvelope(root, { id, kind, status, timestamp, command, inputPaths, hashes, writeMode }) {
  return {
    id,
    kind,
    schemaVersion: '1',
    status,
    createdAt: timestamp,
    updatedAt: timestamp,
    owners: { accountable: null, responsible: null, consulted: [], informed: [] },
    sourceFixedPoint: sourceFixedPoint(root),
    provenance: provenance(root, command, timestamp, inputPaths, hashes, writeMode),
  };
}

function cleanReport(report) {
  if (!report || typeof report !== 'object') return report;
  const clone = Array.isArray(report) ? report.map(cleanReport) : Object.fromEntries(Object.entries(report).filter(([key]) => !key.startsWith('_')).map(([key, value]) => [key, cleanReport(value)]));
  return clone;
}

async function hashesFor(root, paths) {
  const result = {};
  for (const file of [...new Set(paths)].sort((a, b) => a.localeCompare(b, 'en'))) {
    const full = path.join(root, file);
    result[file] = await isFile(full) ? (await sha256File(full)).sha256 : null;
  }
  return result;
}

function timestampNow() {
  return new Date().toISOString();
}

function timestampToken(timestamp) {
  return timestamp.replace(/[-:]/g, '').replace('.000Z', 'Z').replace(/\.(\d{3})Z$/, '$1Z');
}

function qslpId(skill, phase, timestamp, seed = '') {
  const day = timestamp.slice(0, 10);
  const digest = createHash('sha256').update(`${skill}|${phase}|${day}|${seed}`).digest('hex').slice(0, 12);
  return `QSLP-${skill.toUpperCase()}-${phase.toUpperCase()}-${digest}`;
}

async function writeArtifact(root, skill, filename, content) {
  if (!SKILL_NAME.test(skill) || path.basename(filename) !== filename || filename === '.' || filename === '..') {
    fail('refusing unsafe artifact path', 1);
  }
  if (Buffer.byteLength(content, 'utf8') > ARTIFACT_MAX_BYTES) fail('artifact exceeds the bounded local write size', 1);
  const rootReal = await fs.realpath(root).catch(() => fail('could not resolve repository realpath', 1));
  let artifactDirectory = rootReal;
  for (const component of ['artifacts', 'skill-lifecycle', skill]) {
    artifactDirectory = path.join(artifactDirectory, component);
    let stat;
    try {
      stat = await fs.lstat(artifactDirectory);
    } catch (error) {
      if (error.code !== 'ENOENT') fail(`could not inspect artifact directory component: ${error.message}`, 1);
      try { await fs.mkdir(artifactDirectory, { mode: 0o755 }); }
      catch (mkdirError) {
        if (mkdirError.code !== 'EEXIST') fail(`could not create artifact directory component: ${mkdirError.message}`, 1);
      }
      try { stat = await fs.lstat(artifactDirectory); }
      catch (lstatError) { fail(`could not verify artifact directory component: ${lstatError.message}`, 1); }
    }
    if (stat.isSymbolicLink()) fail('refusing symlink traversal in artifact path', 1);
    if (!stat.isDirectory()) fail('artifact path component is not a directory', 1);
    const resolved = await fs.realpath(artifactDirectory).catch(() => null);
    if (!resolved || !isWithin(rootReal, resolved)) fail('refusing artifact directory outside repository root', 1);
    artifactDirectory = resolved;
  }
  const target = path.join(artifactDirectory, filename);
  if (!isWithin(rootReal, target)) fail('refusing artifact path outside repository root', 1);
  let targetStat = null;
  try { targetStat = await fs.lstat(target); }
  catch (error) { if (error.code !== 'ENOENT') fail(`could not inspect artifact target: ${error.message}`, 1); }
  if (targetStat?.isSymbolicLink()) fail('refusing symlink artifact target', 1);
  if (targetStat && !targetStat.isFile()) fail('artifact target is not a regular file', 1);
  const resolvedDirectory = await fs.realpath(artifactDirectory).catch(() => null);
  if (!resolvedDirectory || !isWithin(rootReal, resolvedDirectory)) fail('refusing artifact directory outside repository root', 1);
  const flags = FS_CONSTANTS.O_WRONLY | FS_CONSTANTS.O_CREAT | FS_CONSTANTS.O_EXCL | (FS_CONSTANTS.O_NOFOLLOW ?? 0);
  let handle;
  try { handle = await fs.open(target, flags, 0o600); }
  catch (error) {
    if (error.code === 'EEXIST') fail(`artifact already exists; refusing to overwrite ${relative(rootReal, target)}`, 1);
    fail(`could not create artifact target safely: ${error.message}`, 1);
  }
  try {
    await handle.writeFile(content, 'utf8');
    const finalDirectory = await fs.realpath(artifactDirectory);
    if (!isWithin(rootReal, finalDirectory)) fail('artifact directory escaped repository root during write', 1);
    const finalTarget = await fs.realpath(target);
    if (!isWithin(rootReal, finalTarget)) fail('artifact target escaped repository root during write', 1);
  } finally {
    await handle.close();
  }
  return relative(rootReal, target);
}

function renderJson(report) {
  return `${JSON.stringify(cleanReport(report), null, 2)}\n`;
}

function markdownValue(value) {
  return String(value ?? 'unknown').replaceAll('|', '\\|').replaceAll('\n', ' ');
}

function renderStatusMarkdown(report) {
  const lines = [`# QSLP Status`, '', `Selection: \`${report.selected}\``, `Lock status: **${report.lockStatus.overall}**`, ''];
  lines.push('| Skill | Domain | Version | Maturity | Risk | Trust | Lock | Canonical path |');
  lines.push('| --- | --- | --- | --- | --- | --- | --- | --- |');
  for (const entry of report.entries) lines.push(`| ${entry.name} | ${entry.domain} | ${markdownValue(entry.frontmatter.version)} | ${markdownValue(entry.frontmatter.maturity)} | ${markdownValue(entry.frontmatter.risk)} | ${markdownValue(entry.frontmatter.trustTier)} | ${entry.lock.status} | \`${entry.path}\` |`);
  if (report.lockStatus.extra.length) lines.push('', `Extra lock entries: ${report.lockStatus.extra.map(name => `\`${name}\``).join(', ')}`);
  return `${lines.join('\n')}\n`;
}

async function runStatus(root, options, timestamp) {
  const report = await buildStatus(root, options.all ? null : options.skill);
  const inputPaths = ['skills-lock.json', ...report.entries.map(entry => entry.skillPath)];
  const hashes = await hashesFor(root, inputPaths);
  const output = { provenance: provenance(root, `status${options.all ? ' --all' : ` ${options.skill}`}`, timestamp, inputPaths, hashes, false), ...report };
  return { report: cleanReport(output), blocked: report.lockStatus.overall === 'drift' };
}

function evidenceNeeded(perspective) {
  return [
    `Read-only contract evidence for ${perspective}: inspect the skill's declared metadata and contract sections without executing instructions.`,
    'Independent validation evidence: identify a bounded command or fixture that can verify the perspective.',
  ];
}

async function runReview(root, options, timestamp) {
  const status = await buildStatus(root, options.skill);
  const entry = status.entries[0];
  const inputPaths = [entry.skillPath, 'skills-lock.json'];
  const hashes = await hashesFor(root, inputPaths);
  const blocked = status.lockStatus.overall !== 'clean';
  const perspectives = Object.fromEntries(PERSPECTIVES.map(([name, scope]) => [name, { status: 'unassessed', scope, evidence: [], evidenceNeeded: evidenceNeeded(name), findings: [] }]));
  const report = {
    ...artifactEnvelope(root, { id: qslpId(options.skill, 'REVIEW', timestamp, entry.skillPath), kind: 'ReviewMatrix', status: blocked ? 'BLOCKED' : 'REVIEWING', timestamp, command: `review ${options.skill}${options.write ? ' --write' : ''}`, inputPaths, hashes, writeMode: options.write }),
    skill: { name: entry.name, domain: entry.domain, path: entry.path, frontmatter: entry.frontmatter, lock: entry.lock },
    perspectives,
    findings: [],
    requiredChecks: ['Validate frontmatter against the canonical skill contract.', 'Review side effects and authority boundaries against actual tool permissions.', 'Exercise routing fixtures and negative triggers.', 'Check compatibility-view parity and lockfile freshness.', 'Run the repository quality gate after any approved change.'],
    nextState: blocked ? 'blocked-lock-drift' : 'needs-evidence',
    lockStatus: status.lockStatus,
  };
  let artifactPath = null;
  if (options.write) artifactPath = await writeArtifact(root, options.skill, `review-${timestampToken(timestamp)}.json`, renderJson(report));
  if (artifactPath) report.artifactPath = artifactPath;
  return { report, blocked };
}

function normalizeUrl(value) {
  try {
    const url = new URL(value);
    if (!['http:', 'https:'].includes(url.protocol)) return null;
    if (url.username || url.password) return null;
    url.search = '';
    url.hash = '';
    return url.href;
  } catch { return null; }
}

function sourceKind(value) {
  const parsed = new URL(value);
  const hostname = parsed.hostname.toLowerCase().replace(/^www\./, '');
  const pathname = parsed.pathname.toLowerCase();
  if (['github.com', 'gitlab.com', 'bitbucket.org', 'sourcehut.org'].includes(hostname)) {
    if (/\/(issues|pull|pulls|merge_requests)(\/|$)/.test(pathname) || /\/-\/issues(\/|$)/.test(pathname) || /\/-\/merge_requests(\/|$)/.test(pathname)) return 'issue/pr';
    return 'repository';
  }
  if (['x.com', 'twitter.com', 'reddit.com', 'linkedin.com', 'mastodon.social'].includes(hostname)) return 'social';
  if (['react.dev', 'nodejs.org', 'npmjs.com', 'developer.mozilla.org', 'docs.python.org'].includes(hostname) || hostname.endsWith('.gov') || hostname.endsWith('.edu') || hostname.includes('docs.') || hostname.includes('developer.')) return 'official';
  if (['medium.com', 'dev.to', 'substack.com', 'hashnode.dev'].includes(hostname) || pathname.split('/').filter(Boolean).length >= 2) return 'article';
  return 'other';
}

async function runResearch(root, options, timestamp) {
  const status = await buildStatus(root, options.skill);
  const sources = [...new Set(options.sources.map(normalizeUrl))];
  if (sources.some(source => !source)) fail('research sources must be distinct valid http(s) URLs', 1);
  if (options.write && sources.length < 3) fail('research --write requires at least 3 distinct --source URLs', 1);
  const inputPaths = [status.entries[0].skillPath, 'skills-lock.json'];
  const hashes = await hashesFor(root, inputPaths);
  const blocked = status.lockStatus.overall !== 'clean';
  const sourceRows = sources.sort((a, b) => a.localeCompare(b, 'en')).map((url, index) => ({ id: `S${String(index + 1).padStart(2, '0')}`, url, kind: sourceKind(url), quality: 'unassessed', fetched: false, verification: 'lead-only', note: sourceKind(url) === 'social' ? 'Lead only; verify against a primary source before relying on it.' : 'Not fetched by QSLP.' }));
  const report = {
    ...artifactEnvelope(root, { id: qslpId(options.skill, 'RESEARCH', timestamp, sourceRows.map(source => source.url).join('|')), kind: 'ResearchDossier', status: blocked ? 'BLOCKED' : 'RESEARCHING', timestamp, command: `research ${options.skill}${options.write ? ' --write' : ''}`, inputPaths, hashes, writeMode: options.write }),
    skill: { name: options.skill, path: status.entries[0].path, lock: status.entries[0].lock },
    objective: 'Identify evidence-backed improvements without making adoption claims from unfetched material.',
    sources: sourceRows,
    searchLog: sourceRows.map(source => ({ sourceId: source.id, action: 'not-fetched', result: 'unassessed', evidenceNeeded: 'Fetch and review the source through an approved research workflow.' })),
    corroboration: [],
    trendCandidates: [],
    adoptionDecisions: [],
    nonAdoptionRationale: ['No remote content was fetched or executed.', 'Social URLs remain leads until corroborated by primary sources.', 'No improvement is recommended without evidence, compatibility impact, and validation criteria.'],
    nextState: blocked ? 'blocked-lock-drift' : 'needs-evidence',
  };
  let artifactPath = null;
  if (options.write) artifactPath = await writeArtifact(root, options.skill, `research-${timestampToken(timestamp)}.json`, renderJson(report));
  if (artifactPath) report.artifactPath = artifactPath;
  return { report, blocked };
}

async function runIssue(root, options, timestamp) {
  const status = await buildStatus(root, options.skill);
  const entry = status.entries[0];
  const title = options.title?.trim() || `Lifecycle improvement review for ${options.skill}`;
  const id = qslpId(options.skill, 'ISSUE', timestamp, title);
  const inputPaths = [entry.skillPath, 'skills-lock.json'];
  const hashes = await hashesFor(root, inputPaths);
  const blocked = status.lockStatus.overall !== 'clean';
  const report = {
    ...artifactEnvelope(root, { id, kind: 'IssueArtifact', status: blocked ? 'BLOCKED' : 'INTAKE', timestamp, command: `issue ${options.skill}${options.write ? ' --write' : ''}`, inputPaths, hashes, writeMode: options.write }),
    title,
    skill: options.skill,
    scope: `Review and improve the ${options.skill} canonical skill within its declared domain and lifecycle contract.`,
    problem: 'The lifecycle evidence needed to justify an improvement has not yet been assessed.',
    evidenceRefs: [entry.skillPath, 'skills-lock.json'],
    acceptanceCriteria: ['Evidence-backed problem statement is recorded.', 'Contract, security, routing, compatibility, and maintenance checks are complete.', 'Approved changes preserve canonical/compatibility-view parity and update the lock through the governed workflow.', 'Validation results and residual unknowns are recorded.'],
    nonGoals: ['No direct editing of SKILL.md by this artifact.', 'No tracker API call, PR, commit, push, merge, tag, or release.', 'No execution of skill instructions or remote source content.'],
    risk: entry.frontmatter.risk ?? 'unassessed',
    affectedFiles: [entry.skillPath, 'skills-lock.json', `.claude/skills/${options.skill}`, `.agents/skills/${entry.domain === options.skill ? `${entry.domain}-${options.skill}` : options.skill}`],
    dependencies: [],
    rollback: 'Revert the approved skill change and regenerate/verify governed projections; preserve this issue evidence for audit.',
    validationPlan: ['Run QSLP status and lock drift checks.', 'Run the repository validation gate.', 'Run relevant routing/behavioral fixtures.', 'Review generated compatibility views without mutating them from this CLI.'],
    cadence: 'Review at each approved skill change and at least once per release cycle.',
    updateDate: timestamp.slice(0, 10),
    requiredLabels: ['qslp', 'skill-lifecycle', `skill:${options.skill}`, 'needs-evidence'],
    workItem: {
      assignees: [],
      labels: [],
      milestone: null,
      projects: [],
      relationships: { parent: null, subIssues: [], blockedBy: [], blocking: [], related: [] },
      branch: null,
      pullRequest: null,
      fields: {},
      todo: [],
      populated: false,
      trackerMutation: 'none',
      note: 'Unpopulated local brief fields; no tracker mutation was performed.',
    },
    nextState: blocked ? 'blocked-lock-drift' : 'needs-tracker-issue-owner-and-evidence',
  };
  const markdown = renderIssueMarkdown(report);
  let artifactPath = null;
  if (options.write) artifactPath = await writeArtifact(root, options.skill, `issue-${id}.md`, markdown);
  if (artifactPath) report.artifactPath = artifactPath;
  return { report, markdown, blocked };
}

function renderIssueMarkdown(report) {
  const lines = ['---',
    `id: ${JSON.stringify(report.id)}`,
    `kind: ${JSON.stringify(report.kind)}`,
    `schemaVersion: ${JSON.stringify(report.schemaVersion)}`,
    `status: ${JSON.stringify(report.status)}`,
    `createdAt: ${JSON.stringify(report.createdAt)}`,
    `updatedAt: ${JSON.stringify(report.updatedAt)}`,
    `owners: ${JSON.stringify(report.owners)}`,
    `sourceFixedPoint: ${JSON.stringify(report.sourceFixedPoint)}`,
    `provenance: ${JSON.stringify(report.provenance)}`,
    `workItem: ${JSON.stringify(report.workItem)}`,
    `qslpId: ${JSON.stringify(report.id)}`,
    `title: ${JSON.stringify(report.title)}`,
    `updateDate: ${JSON.stringify(report.updateDate)}`, '---', '', `# ${report.title}`, '', `- QSLP ID: \`${report.id}\``, `- Skill: \`${report.skill}\``, `- Risk: ${report.risk}`, `- Required labels: ${report.requiredLabels.map(label => `\`${label}\``).join(', ')}`, '', '## Scope', report.scope, '', '## Problem', report.problem, '', '## Evidence', ...report.evidenceRefs.map(ref => `- \`${ref}\``), '', '## Acceptance Criteria', ...report.acceptanceCriteria.map(item => `- ${item}`), '', '## Non-goals', ...report.nonGoals.map(item => `- ${item}`), '', '## Affected Files', ...report.affectedFiles.map(item => `- \`${item}\``), '', '## Dependencies', report.dependencies.length ? report.dependencies.map(item => `- ${item}`).join('\n') : '- None recorded.', '', '## Rollback', report.rollback, '', '## Validation Plan', ...report.validationPlan.map(item => `- ${item}`), '', '## Cadence', report.cadence, ''];
  return lines.join('\n');
}

async function readVersionSurface(root, name, filePath, getter, expected) {
  const full = path.join(root, filePath);
  if (!(await isFile(full))) return { name, path: filePath, observed: null, expected, status: 'missing' };
  try {
    const raw = await fs.readFile(full, 'utf8');
    const value = getter(raw);
    const status = expected == null || value == null ? 'missing' : value === expected ? 'match' : 'mismatch';
    return { name, path: filePath, observed: value ?? null, expected, status, sha256: createHash('sha256').update(raw).digest('hex') };
  } catch (error) {
    return { name, path: filePath, observed: null, expected, status: 'unreadable', reason: error.message };
  }
}

function jsonValue(raw, selector) {
  try {
    const object = JSON.parse(raw);
    return selector(object);
  } catch { return null; }
}

async function runVersionCheck(root, timestamp, command = 'version-check') {
  const versionPath = path.join(root, 'VERSION');
  const expected = await isFile(versionPath) ? (await fs.readFile(versionPath, 'utf8')).trim() : null;
  const surfaces = await Promise.all([
    readVersionSurface(root, 'VERSION', 'VERSION', raw => raw.trim(), expected),
    readVersionSurface(root, 'package.json', 'package.json', raw => jsonValue(raw, value => value.version), expected),
    readVersionSurface(root, 'registry.yaml', 'registry.yaml', raw => jsonValue(raw, value => value.bundleVersion ?? value.version), expected),
    readVersionSurface(root, 'skills.json', 'skills.json', raw => jsonValue(raw, value => value.bundleVersion ?? value.version), expected),
    readVersionSurface(root, 'README badge', 'README.md', raw => raw.match(/badge\/version-([0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?)-/)?.[1], expected),
    readVersionSurface(root, 'Claude marketplace manifest', '.claude-plugin/marketplace.json', raw => jsonValue(raw, value => value.metadata?.version), expected),
    readVersionSurface(root, 'Claude plugin manifest', '.claude-plugin/plugin.json', raw => jsonValue(raw, value => value.metadata?.version ?? value.version), expected),
  ]);
  const mismatches = surfaces.filter(surface => surface.status !== 'match');
  const report = {
    provenance: provenance(root, command, timestamp, surfaces.map(surface => surface.path), Object.fromEntries(surfaces.map(surface => [surface.path, surface.sha256 ?? null])), false),
    expected: expected && SEMVER.test(expected) ? expected : expected ?? null,
    surfaces,
    mismatches,
    status: mismatches.length === 0 && expected && SEMVER.test(expected) ? 'PASS' : 'BLOCKED',
    reasons: [
      ...(expected && SEMVER.test(expected) ? [] : ['VERSION is missing or not valid semver.']),
      ...mismatches.map(surface => `${surface.name}: expected ${expected ?? 'a valid bundle version'}, observed ${surface.observed ?? surface.status}`),
    ],
  };
  return report;
}

function safeGit(root, args, { maxBuffer = SOURCE_STATUS_MAX_BYTES, timeout = SOURCE_GIT_TIMEOUT_MS } = {}) {
  try { return { available: true, value: execFileSync('git', args, { cwd: root, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], maxBuffer, timeout }).trim() }; }
  catch (error) { return { available: false, value: null, reason: error.message }; }
}

function safeGitBuffer(root, args, maxBuffer) {
  try { return { available: true, value: execFileSync('git', args, { cwd: root, stdio: ['ignore', 'pipe', 'pipe'], maxBuffer, timeout: SOURCE_GIT_TIMEOUT_MS }) }; }
  catch (error) { return { available: false, value: null, reason: error.message }; }
}

async function runReleaseCheck(root, timestamp) {
  const versionCheck = await runVersionCheck(root, timestamp, 'release-check/version-check');
  const status = await buildStatus(root, null);
  const files = await Promise.all(REQUIRED_FILES.map(async file => ({ path: file, exists: await isFile(path.join(root, file)) })));
  const branch = safeGit(root, ['branch', '--show-current']);
  const worktree = safeGit(root, ['status', '--porcelain=v1']);
  const gitRoot = safeGit(root, ['rev-parse', '--show-toplevel']);
  const reasons = [...versionCheck.reasons];
  const provenancePaths = [...new Set([...REQUIRED_FILES, 'skills-lock.json'])];
  if (status.lockStatus.overall !== 'clean') reasons.push('canonical skill/lockfile drift is present.');
  if (files.some(file => !file.exists)) reasons.push(`required QSLP artifact missing: ${files.filter(file => !file.exists).map(file => file.path).join(', ')}`);
  if (!branch.available || !branch.value) reasons.push('git branch is unavailable or detached.');
  if (!worktree.available) reasons.push('git working-tree facts are unavailable.');
  else if (worktree.value) reasons.push('git working tree is not clean.');
  const report = {
    provenance: provenance(root, 'release-check', timestamp, provenancePaths, await hashesFor(root, provenancePaths), false),
    status: reasons.length ? 'BLOCKED' : 'PASS',
    reasons,
    versionCheck,
    lockStatus: status.lockStatus,
    requiredArtifacts: files,
    git: { branch: branch.value, branchAvailable: branch.available, workingTreeClean: worktree.available && !worktree.value, workingTree: worktree.value ? worktree.value.split('\n') : [], repositoryRoot: gitRoot.value, available: branch.available && worktree.available && gitRoot.available },
    prohibitedActions: ['commit', 'push', 'PR creation', 'merge', 'tag', 'release'],
  };
  return report;
}

async function runFull(root, options, timestamp) {
  const status = await buildStatus(root, options.skill);
  const review = await runReview(root, { ...options, write: false }, timestamp);
  const versionCheck = await runVersionCheck(root, timestamp, 'full/version-check');
  const blocked = status.lockStatus.overall !== 'clean' || versionCheck.status === 'BLOCKED' || review.blocked;
  const report = {
    provenance: provenance(root, `full ${options.skill}`, timestamp, [status.entries[0].skillPath, 'skills-lock.json', 'VERSION', 'package.json', 'registry.yaml', 'skills.json'], await hashesFor(root, [status.entries[0].skillPath, 'skills-lock.json', 'VERSION', 'package.json', 'registry.yaml', 'skills.json']), false),
    skill: options.skill,
    phases: [
      { phase: 'status', mode: 'read-only', state: status.lockStatus.overall === 'clean' ? 'complete' : 'blocked-lock-drift' },
      { phase: 'review', mode: 'read-only scaffold', state: review.report.nextState },
      { phase: 'version-check', mode: 'read-only', state: versionCheck.status.toLowerCase() },
      { phase: 'approval', mode: 'human/governed', state: 'not-started' },
      { phase: 'implementation', mode: 'governed workflow', state: 'not-started' },
      { phase: 'release', mode: 'explicit release workflow', state: 'not-started' },
    ],
    status: cleanReport(status),
    review: review.report,
    versionCheck,
    nextState: status.lockStatus.overall === 'clean' && versionCheck.status === 'PASS' ? 'needs-evidence' : 'blocked-preflight',
  };
  return { report, blocked };
}

function outputReport(report, options, markdown = null) {
  if (options.json) process.stdout.write(renderJson(report));
  else if (markdown !== null) process.stdout.write(markdown);
  else if (report.provenance.command.startsWith('status')) process.stdout.write(renderStatusMarkdown(report));
  else process.stdout.write(renderGenericMarkdown(report));
}

function renderGenericMarkdown(report) {
  const title = report.id ? `# ${report.title}` : `# QSLP ${report.provenance.command}`;
  const lines = [title, '', `- Status: **${report.status ?? report.nextState ?? 'reported'}**`, `- Write mode: **${report.provenance.writeMode ? 'enabled' : 'disabled'}**`, `- Timestamp: \`${report.provenance.timestamp}\``, ''];
  if (report.skill) lines.push(`- Skill: \`${typeof report.skill === 'string' ? report.skill : report.skill.name}\``);
  if (report.reasons?.length) lines.push('', '## Reasons', ...report.reasons.map(reason => `- ${reason}`));
  if (report.mismatches?.length) lines.push('', '## Mismatches', ...report.mismatches.map(item => `- ${item.name}: expected ${item.expected ?? 'unknown'}, observed ${item.observed ?? item.status}`));
  if (report.perspectives) lines.push('', '## Perspectives', ...Object.entries(report.perspectives).map(([name, item]) => `- **${name}**: ${item.status}; evidence needed: ${item.evidenceNeeded.join(' ')}`));
  if (report.sources) lines.push('', '## Sources', ...(report.sources.length ? report.sources.map(source => `- ${source.id}: ${source.url} (${source.kind}, ${source.quality})`) : ['- None supplied.']));
  if (report.phases) lines.push('', '## Phase Plan', ...report.phases.map(phase => `- ${phase.phase}: ${phase.state} (${phase.mode})`));
  return `${lines.join('\n')}\n`;
}

async function main() {
  const options = parseArgs(process.argv.slice(2));
  if (options.help) { process.stdout.write(`${usage()}\n`); return; }
  const root = await findRepoRoot();
  const timestamp = timestampNow();
  let result;
  if (options.command === 'status') result = await runStatus(root, options, timestamp);
  else if (options.command === 'review') result = await runReview(root, options, timestamp);
  else if (options.command === 'research') result = await runResearch(root, options, timestamp);
  else if (options.command === 'issue') result = await runIssue(root, options, timestamp);
  else if (options.command === 'version-check') {
    const report = await runVersionCheck(root, timestamp);
    result = { report, blocked: report.status === 'BLOCKED' };
  } else if (options.command === 'release-check') {
    const report = await runReleaseCheck(root, timestamp);
    result = { report, blocked: report.status === 'BLOCKED' };
  } else result = await runFull(root, options, timestamp);
  const markdown = options.command === 'issue' && !options.json ? result.markdown : null;
  outputReport(result.report, options, markdown);
  if (result.blocked) process.exitCode = 1;
}

main().catch(error => {
  console.error(`qslp: ${error.message}`);
  process.exitCode = error.exitCode ?? 1;
});
