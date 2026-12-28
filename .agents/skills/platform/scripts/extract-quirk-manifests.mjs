#!/usr/bin/env node
// Extract quirk-only frontmatter into sibling quirk.manifest.json files.
// Dry-run is the default; --write is required to create generated files.

import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { parseFrontmatter, collectSkills } from '../skill-graph.mjs';
import { validateJson } from '../json-schema-validator.mjs';

const root = process.cwd();
const portable = new Set(['name', 'description', 'license', 'compatibility', 'metadata', 'allowed-tools']);

export function hashFrontmatter(frontmatter) {
  const sorted = Object.fromEntries(Object.entries(frontmatter ?? {}).sort(([a], [b]) => a.localeCompare(b)));
  return createHash('sha256').update(JSON.stringify(sorted)).digest('hex');
}

export function buildQuirkManifest(skill, frontmatter) {
  const metadata = {};
  for (const [key, value] of Object.entries(frontmatter ?? {})) {
    if (!portable.has(key)) metadata[key] = value;
  }
  return {
    schemaVersion: 1,
    skill: `${skill.domain}/${skill.name}`,
    generatedFrom: 'SKILL.md',
    frontmatterHash: hashFrontmatter(frontmatter),
    metadata,
  };
}

export function extractQuirkManifests(repoRoot = root, { write = false } = {}) {
  const schema = JSON.parse(fs.readFileSync(path.join(repoRoot, '.agents/skills/platform/schemas/quirk-manifest.schema.json'), 'utf8'));
  const inputs = collectSkills(repoRoot).filter((skill) => skill.domain !== 'platform');
  const results = [];
  for (const skill of inputs.sort((a, b) => a.path.localeCompare(b.path))) {
    const skillDir = path.join(repoRoot, skill.path);
    const text = fs.readFileSync(path.join(skillDir, 'SKILL.md'), 'utf8');
    const manifest = buildQuirkManifest(skill, parseFrontmatter(text));
    const errors = validateJson(schema, manifest);
    if (errors.length) throw new Error(`${manifest.skill}: ${errors.join('; ')}`);
    const target = path.join(skillDir, 'quirk.manifest.json');
    if (write) fs.writeFileSync(target, JSON.stringify(manifest, null, 2) + '\n');
    results.push({ skill: manifest.skill, target: path.relative(repoRoot, target), metadataKeys: Object.keys(manifest.metadata).sort() });
  }
  return results;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const write = process.argv.includes('--write');
  const manifests = extractQuirkManifests(root, { write });
  console.log(JSON.stringify({ status: 'pass', mode: write ? 'write' : 'dry-run', skills: manifests.length, manifests }, null, 2));
}
