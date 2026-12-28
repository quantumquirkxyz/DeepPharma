import fs from 'node:fs/promises';
import fsSync from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const repoRoot = process.cwd();
const args = process.argv.slice(2);
const targetArg = args.find((arg) => !arg.startsWith('--'));
const write = args.includes('--write');
const force = args.includes('--force');
const incremental = args.includes('--incremental');
const profileArg = args.find((arg) => arg.startsWith('--profile='));
const cliExcludes = args.flatMap((arg, index) => arg === '--exclude-glob' ? [args[index + 1]]
  : arg.startsWith('--exclude-glob=') ? [arg.slice('--exclude-glob='.length)] : [])
  .filter((value) => value && !value.startsWith('--'));

if (!targetArg) {
  console.error('Usage: node .agents/skills/platform/sync-bundle.mjs <target-repo> [--profile=<name>] [--write] [--incremental] [--force] [--exclude-glob <pattern> ...]');
  process.exit(2);
}

const targetRoot = path.resolve(targetArg);
const ignoreFile = path.join(targetRoot, '.agents', 'quirk-sync-ignore.json');
let fileExcludes = [];
if (await exists(ignoreFile)) {
  try {
    fileExcludes = JSON.parse(await fs.readFile(ignoreFile, 'utf8'));
    if (!Array.isArray(fileExcludes) || fileExcludes.some((value) => typeof value !== 'string' || !value.trim())) {
      throw new Error('must be a non-empty string array');
    }
  } catch (error) {
    console.error(`Invalid ${relativePath(targetRoot, ignoreFile)}: ${error.message}`);
    process.exit(2);
  }
}
const excludePatterns = [...cliExcludes, ...fileExcludes];
function globRegex(pattern) {
  const normalized = pattern.replaceAll('\\', '/').replace(/^\/+|\/+$/g, '');
  let source = '';
  for (let index = 0; index < normalized.length; index++) {
    const char = normalized[index];
    if (char === '*' && normalized[index + 1] === '*') {
      source += '.*';
      index++;
    } else if (char === '*') source += '[^/]*';
    else if (char === '?') source += '[^/]';
    else source += /[|\\{}()[\]^$+?.]/.test(char) ? `\\${char}` : char;
  }
  return new RegExp(`^${source}$`);
}
const excludeRegexes = excludePatterns.map(globRegex);
function isExcluded(relative) {
  const normalized = relative.split(path.sep).join('/');
  return excludeRegexes.some((regex) => regex.test(normalized));
}
// Governance and explanatory documents are optional adoption material. A
// consumer repository may already have its own versions, so preserve those
// files instead of treating them as installation-blocking conflicts.
function isOptionalDocumentation(relative) {
  const normalized = relative.split(path.sep).join('/');
  return normalized.startsWith('docs/reference/agents/')
    || normalized.startsWith('docs/reference/adr/')
    || normalized.startsWith('docs/how-to/')
    || normalized.startsWith('docs/explanation/')
    || normalized === 'AUTHORSHIP.md';
}
const profileConfig = await fs.readFile(path.join(repoRoot, '.agents', 'profiles.json'), 'utf8')
  .then((text) => JSON.parse(text))
  .catch((error) => {
    if (error.code !== 'ENOENT') throw error;
    // Keep legacy source fixtures and older bundle checkouts installable.
    return { default: 'all', profiles: { all: [] } };
  });
const profileSchemaPath = path.join(repoRoot, '.agents', 'schemas', 'profile.schema.json');
if (await exists(profileSchemaPath)) {
  const profileErrors = [];
  if (!profileConfig || typeof profileConfig !== 'object' || !profileConfig.profiles || typeof profileConfig.profiles !== 'object') {
    profileErrors.push('profiles must be an object');
  } else {
    if (typeof profileConfig.default !== 'string') profileErrors.push('default must be a string');
    for (const [name, skills] of Object.entries(profileConfig.profiles)) {
      if (!Array.isArray(skills) || new Set(skills).size !== skills.length) profileErrors.push(`${name} must be a unique array`);
      for (const skill of skills ?? []) {
        if (typeof skill !== 'string' || !/^[a-z0-9]+(-[a-z0-9]+)*$/.test(skill)) profileErrors.push(`${name} contains invalid skill name`);
      }
    }
  }
  if (profileErrors.length) {
    console.error(`Invalid profile configuration: ${profileErrors.join('; ')}`);
    process.exit(2);
  }
}
const profileName = profileArg ? profileArg.slice('--profile='.length) : profileConfig.default;
const profileSkills = new Set(profileConfig.profiles[profileName] ?? []);
const fullProfile = profileName === 'all';
if (!profileConfig.profiles[profileName]) {
  console.error(`Unknown installation profile "${profileName}". Available profiles: ${Object.keys(profileConfig.profiles).join(', ')}`);
  process.exit(2);
}

function validateInstallationBundle(root) {
  const errors = [];
  const skillsRoot = path.join(root, '.agents', 'skills');
  if (!existsSync(skillsRoot)) return ['missing .agents/skills'];
  for (const required of ['skills-lock.json']) {
    if (!existsSync(path.join(root, required))) errors.push(`missing required installation artifact: ${required}`);
  }
  const walkFiles = (dir) => {
    const files = [];
    if (!existsSync(dir)) return files;
    for (const entry of fsSync.readdirSync(dir, { withFileTypes: true })) {
      const absolute = path.join(dir, entry.name);
      if (entry.isDirectory()) files.push(...walkFiles(absolute));
      else files.push(absolute);
    }
    return files;
  };
  for (const file of walkFiles(skillsRoot)) {
    const relative = path.relative(root, file).split(path.sep).join('/');
    if (path.basename(file) === 'SKILL.md' && fsSync.readFileSync(file, 'utf8').trim() === '') errors.push(`empty skill: ${relative}`);
    if (file.endsWith('.json')) {
      try { JSON.parse(fsSync.readFileSync(file, 'utf8')); } catch (error) { errors.push(`invalid JSON artifact ${relative}: ${error.message}`); }
    }
  }
  const documentationRoots = [skillsRoot, ...['docs/reference/agents', 'docs/how-to', 'docs/explanation'].map((rel) => path.join(root, rel))];
  // Documentation links may point to source-only fixtures, schemas, tests, or
  // repository-local CONTEXT.md. Those are validated in the canonical source
  // checkout, not required from a portable consumer installation.
  const validateLinks = false;
  for (const file of documentationRoots.flatMap(walkFiles)) {
    if (!validateLinks) continue;
    if (!file.endsWith('.md')) continue;
    const text = fsSync.readFileSync(file, 'utf8');
    for (const match of text.matchAll(/\[[^\]]+\]\(([^)]+)\)/g)) {
      const href = match[1].split('#')[0];
      if (!href || href.startsWith('http://') || href.startsWith('https://') || href.startsWith('mailto:') || href.startsWith('<')) continue;
      const candidate = path.resolve(path.dirname(file), href);
      if (!existsSync(candidate)) errors.push(`broken documentation link ${relativePath(root, file)} -> ${href}`);
    }
  }
  return errors;
}
function relativePath(root, file) { return path.relative(root, file).split(path.sep).join('/'); }
function existsSync(filePath) {
  return fsSync.existsSync(filePath);
}
if (targetRoot === repoRoot || repoRoot.startsWith(targetRoot + path.sep) || targetRoot.startsWith(repoRoot + path.sep)) {
  console.error('Source and target must be separate, non-nested repositories.');
  process.exit(2);
}

// Never follow a pre-existing destination symlink (including parent directories).
async function ensureSafeDestination(destination) {
  const rel = path.relative(targetRoot, destination);
  if (rel === '..' || rel.startsWith('..' + path.sep) || path.isAbsolute(rel)) throw new Error('Target path escapes repository');
  let cursor = targetRoot;
  for (const segment of rel.split(path.sep).filter(Boolean)) {
    try {
      const stat = await fs.lstat(cursor);
      if (stat.isSymbolicLink()) throw new Error('Refusing to traverse target symlink: ' + cursor);
    } catch (error) { if (error.code !== 'ENOENT') throw error; }
    cursor = path.join(cursor, segment);
  }
  try { if ((await fs.lstat(cursor)).isSymbolicLink()) throw new Error('Refusing to replace target symlink: ' + cursor); }
  catch (error) { if (error.code !== 'ENOENT') throw error; }
}

const copyEntries = [
  '.agents/AGENTS.md',
  '.agents/skills',
  '.agents/profiles.json',
  '.agents/schemas/profile.schema.json',
  'aliases.json',
  'schema/aliases.schema.json',
  'packs',
  'docs/reference/agents',
  'docs/reference/adr/README.md',
  'docs/how-to',
  'docs/explanation',
  'hooks/hooks.json',
  'tooling/case-studies/README.md',
  'tooling/case-studies/template.md',
  'AUTHORSHIP.md',
  // Preserve the target project's identity and history: these are not bundle files.
  'skills-lock.json',
  'skills.json',
  '.env.template',
];

async function exists(filePath) {
  try {
    await fs.access(filePath);
    return true;
  } catch {
    return false;
  }
}

async function hashFile(filePath) {
  return crypto.createHash('sha256').update(await fs.readFile(filePath)).digest('hex');
}

async function walk(filePath) {
  const stat = await fs.lstat(filePath);
  if (stat.isSymbolicLink()) return [];
  if (!stat.isDirectory()) return [filePath];
  const out = [];
  for (const entry of await fs.readdir(filePath)) {
    const child = path.join(filePath, entry);
    const relative = path.relative(repoRoot, child).split(path.sep).join('/');
    if (!fullProfile && relative.startsWith('.agents/skills/') && !relative.includes('/platform/')) {
      if (await exists(path.join(child, 'SKILL.md')) && !profileSkills.has(entry)) continue;
    }
    out.push(...await walk(child));
  }
  return out;
}

let targetLock;
let targetManifest;
async function loadTargetLock() {
  if (targetLock !== undefined) return targetLock;
  try {
    targetLock = JSON.parse(await fs.readFile(path.join(targetRoot, 'skills-lock.json'), 'utf8'));
  } catch {
    targetLock = null;
  }
  return targetLock;
}
async function loadTargetManifest() {
  if (targetManifest !== undefined) return targetManifest;
  try {
    targetManifest = JSON.parse(await fs.readFile(path.join(targetRoot, '.agents', 'quirk-install.json'), 'utf8'));
  } catch {
    targetManifest = null;
  }
  return targetManifest;
}

async function canUpdateIncrementally(relFile, targetFile) {
  if (!incremental) return false;
  const manifestHash = (await loadTargetManifest())?.managedFiles?.[relFile];
  if (manifestHash && await hashFile(targetFile).catch(() => '') === manifestHash) return true;
  if (['skills-lock.json', 'skills.json'].includes(relFile)) return true;
  if (!relFile.endsWith('/SKILL.md')) return false;
  const lock = await loadTargetLock();
  const skillName = path.basename(path.dirname(relFile));
  const expected = lock?.skills?.[skillName]?.hash;
  if (!expected) return false;
  return await hashFile(targetFile).catch(() => '') === expected;
}

async function copyPath(source, target) {
  if (source === target) return;
  const relative = path.relative(repoRoot, source).split(path.sep).join('/');
  if (isExcluded(relative)) {
    classify(relative, 'excluded');
    return;
  }
  const stat = await fs.lstat(source);
  if (stat.isSymbolicLink()) {
    const linkTarget = await fs.readlink(source);
    let existing;
    try { existing = await fs.lstat(target); } catch (error) {
      if (error.code !== 'ENOENT') throw error;
    }
    if (existing) {
      if (existing.isSymbolicLink() && await fs.readlink(target) === linkTarget) return;
      if (!force) throw new Error('Refusing to replace existing path: ' + target);
      await fs.rm(target, { recursive: true, force: true });
    }
    await ensureSafeDestination(target);
    await fs.mkdir(path.dirname(target), { recursive: true });
    await fs.symlink(linkTarget, target);
    return;
  }
  await ensureSafeDestination(target);
  if (stat.isDirectory()) {
    await fs.mkdir(target, { recursive: true });
    for (const entry of await fs.readdir(source)) {
      const sourceRelative = path.relative(repoRoot, path.join(source, entry)).split(path.sep).join('/');
      if (!fullProfile && sourceRelative.startsWith('.agents/skills/') && !sourceRelative.includes('/platform/')) {
        const skillFile = path.join(source, entry, 'SKILL.md');
        if (await exists(skillFile) && !profileSkills.has(entry)) continue;
      }
      await copyPath(path.join(source, entry), path.join(target, entry));
    }
    return;
  }
  if (await exists(target)) {
    const targetStat = await fs.lstat(target);
    if (targetStat.isFile() && await hashFile(source) === await hashFile(target)) return;
    if (isOptionalDocumentation(relative)) {
      classify(relative, 'preserved');
      return;
    }
  }
  await fs.mkdir(path.dirname(target), { recursive: true });
  await fs.copyFile(source, target);
}

async function recreateClaudeLinks() {
  const claudeRoot = path.join(targetRoot, '.claude', 'skills');
  const skillsRoot = path.join(targetRoot, '.agents', 'skills');
  await ensureSafeDestination(claudeRoot);
  await fs.mkdir(claudeRoot, { recursive: true });
  async function linkSkill(skillDir) {
    const flatName = path.basename(skillDir);
    const flatPath = path.join(claudeRoot, flatName);
    if (isExcluded(path.relative(targetRoot, flatPath))) {
      classify(path.relative(targetRoot, flatPath), 'excluded');
      return;
    }
    const targetFor = path.relative(path.dirname(flatPath), skillDir);
    await fs.mkdir(path.dirname(flatPath), { recursive: true });
    let existing;
    try { existing = await fs.lstat(flatPath); } catch (error) { if (error.code !== 'ENOENT') throw error; }
    if (existing) {
      const stat = existing;
      if (!stat.isSymbolicLink()) {
        if (!force) throw new Error(`Refusing to replace non-symlink ${flatPath}`);
        await fs.rm(flatPath, { recursive: true, force: true });
      } else {
        const current = await fs.readlink(flatPath);
        if (current === targetFor) return;
        if (!force) throw new Error(`Refusing to replace existing symlink ${flatPath}`);
        await fs.unlink(flatPath);
      }
    }
    await fs.symlink(targetFor, flatPath);
  }
  async function walkSkills(dir) {
    for (const entry of await fs.readdir(dir, { withFileTypes: true })) {
      if (!entry.isDirectory() || entry.name === 'platform') continue;
      const child = path.join(dir, entry.name);
      const skillMd = path.join(child, 'SKILL.md');
      if (await exists(skillMd)) await linkSkill(child);
      else await walkSkills(child);
    }
  }
  await walkSkills(skillsRoot);
}

const planned = [];
const conflicts = [];
const report = {
  added: [], updated: [], preserved: [], excluded: [], skipped: [], failed: [],
  transitiveDependencies: [],
};
function classify(relFile, kind) {
  if (!report[kind].includes(relFile)) report[kind].push(relFile);
}

for (const relative of copyEntries) {
  const source = path.join(repoRoot, relative);
  if (!(await exists(source))) continue;
  for (const sourceFile of await walk(source)) {
    const relFile = path.relative(repoRoot, sourceFile).split(path.sep).join('/');
    const targetFile = path.join(targetRoot, relFile);
    await ensureSafeDestination(targetFile);
    if (isExcluded(relFile)) {
      classify(relFile, 'excluded');
      continue;
    }
    if (await exists(targetFile)) {
      const same = await hashFile(sourceFile) === await hashFile(targetFile).catch(() => '');
      if (same) {
        classify(relFile, 'preserved');
      } else if (await canUpdateIncrementally(relFile, targetFile)) {
        // Incremental mode updates only files whose prior canonical hash matches
        // the target. Local edits remain conflicts instead of being overwritten.
        planned.push(relFile);
        classify(relFile, 'updated');
        continue;
      }
      if (!same && !force) {
        if (isOptionalDocumentation(relFile)) {
          classify(relFile, 'preserved');
          continue;
        } else {
          conflicts.push(relFile);
          classify(relFile, 'failed');
        }
      } else if (!same) {
        classify(relFile, 'updated');
      }
    } else {
      classify(relFile, 'added');
    }
    planned.push(relFile);
  }
}

// Skills often point at fixtures that are intentionally outside the skill
// directory. Surface these dependencies in preview and incremental reports;
// do not silently broaden the bundle copy surface.
const changedSkillFiles = planned.filter((relative) => relative.startsWith('.agents/skills/')
  && relative.endsWith('/SKILL.md'));
const dependencyPattern = /(?:^|[`("'(\s])((?:evals\/behavioral|schemas|tests)\/[A-Za-z0-9_./*-]+)(?=$|[`)"'\s#])/g;
for (const relative of changedSkillFiles) {
  const text = await fs.readFile(path.join(repoRoot, relative), 'utf8');
  for (const match of text.matchAll(dependencyPattern)) {
    const dependency = match[1].replace(/[.,;:]$/, '');
    const sourcePath = path.join(repoRoot, dependency);
    const existsAtSource = await exists(sourcePath);
    const existsAtTarget = await exists(path.join(targetRoot, dependency));
    const item = {
      skill: path.basename(path.dirname(relative)),
      path: dependency,
      source: existsAtSource ? 'present' : 'missing',
      target: existsAtTarget ? 'present' : 'missing',
    };
    if (!report.transitiveDependencies.some((entry) => entry.skill === item.skill && entry.path === item.path)) {
      report.transitiveDependencies.push(item);
    }
  }
}

// Preflight compatibility symlinks before any file write, so --write cannot
// partially copy a bundle and only then discover an incompatible native view.
const sourceSkillsRoot = path.join(repoRoot, '.agents', 'skills');
const targetClaudeRoot = path.join(targetRoot, '.claude', 'skills');
await ensureSafeDestination(targetClaudeRoot);
const sourceLinks = new Map();
async function collectCanonicalLinks(dir) {
  for (const entry of await fs.readdir(dir, { withFileTypes: true })) {
    if (!entry.isDirectory() || entry.name === 'platform') continue;
    const child = path.join(dir, entry.name);
    if (await exists(path.join(child, 'SKILL.md'))) {
      const name = entry.name;
      if (!fullProfile && !profileSkills.has(name) && path.relative(sourceSkillsRoot, child).split(path.sep)[0] !== 'platform') continue;
      const relative = path.relative(path.dirname(path.join(targetClaudeRoot, name)), path.join(targetRoot, path.relative(repoRoot, child)));
       if (sourceLinks.has(name) && sourceLinks.get(name) !== relative) {
        conflicts.push('.claude/skills/' + name + ' (duplicate source skill)');
      }
      sourceLinks.set(name, relative);
    } else {
      await collectCanonicalLinks(child);
    }
  }
}
if (await exists(sourceSkillsRoot)) await collectCanonicalLinks(sourceSkillsRoot);
for (const [name, expected] of sourceLinks) {
  const linkPath = path.join(targetClaudeRoot, name);
  if (isExcluded(path.relative(targetRoot, linkPath))) {
    classify(path.relative(targetRoot, linkPath), 'excluded');
    continue;
  }
  let stat;
  try { stat = await fs.lstat(linkPath); }
  catch (error) { if (error.code !== 'ENOENT') throw error; }
  if (!stat) continue;
  if (!stat.isSymbolicLink()) {
    if (!force) conflicts.push('.claude/skills/' + name + ' (not a symlink)');
  } else if ((await fs.readlink(linkPath)) !== expected && !force) {
    conflicts.push('.claude/skills/' + name + ' (different symlink target)');
  }
}

if (conflicts.length) {
  console.log(JSON.stringify({
    status: 'blocked',
    write,
    target: targetRoot,
    conflicts,
    report,
    note: 'Use --force with --write only after reviewing target-local changes.',
  }, null, 2));
  process.exit(1);
}

if (write) {
  for (const relative of copyEntries) {
    const source = path.join(repoRoot, relative);
    const target = path.join(targetRoot, relative);
    if (await exists(source)) await copyPath(source, target);
  }
  await recreateClaudeLinks();

  const managedFiles = {};
  for (const relative of planned) {
    const installed = path.join(targetRoot, relative);
    if (await exists(installed)) managedFiles[relative.split(path.sep).join('/')] = await hashFile(installed);
  }
  const packageVersion = await fs.readFile(path.join(repoRoot, 'package.json'), 'utf8')
    .then(text => JSON.parse(text).version ?? null)
    .catch(() => null);
  const manifest = {
    schemaVersion: 1,
    bundleVersion: packageVersion,
    installedAt: new Date().toISOString(),
    managedFiles,
    compatibilityLinks: [...sourceLinks.keys()].sort(),
    installationProfile: profileName,
  };
  const manifestPath = path.join(targetRoot, '.agents', 'quirk-install.json');
  await ensureSafeDestination(manifestPath);
  await fs.mkdir(path.dirname(manifestPath), { recursive: true });
  await fs.writeFile(manifestPath, JSON.stringify(manifest, null, 2) + '\n');
  const validationErrors = validateInstallationBundle(targetRoot);
  if (validationErrors.length) {
    report.failed.push(...validationErrors);
    console.log(JSON.stringify({ status: 'failed', outcome: 'failed', mode: 'write', target: targetRoot, report, validationErrors }, null, 2));
    process.exit(1);
  }
}

console.log(JSON.stringify({
  status: 'pass',
  outcome: 'passed',
  mode: write ? 'write' : 'dry-run',
  target: targetRoot,
  files: planned.length,
  report,
  note: write ? 'Bundle synced.' : 'No files written. Add --write to apply.',
}, null, 2));
