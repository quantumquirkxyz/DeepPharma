#!/usr/bin/env node
// Build and validate the portable per-skill input/output contract index.
// The index is derived from canonical SKILL.md files and is intentionally
// independent from vendor runtime manifests.

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { collectSkills, parseFrontmatter } from './skill-graph.mjs';
import { validateJson } from './json-schema-validator.mjs';

const root = process.cwd();
const indexPath = path.join(root, 'schema', 'skill-io-index.json');
const contractSchemaPath = path.join(root, 'schema', 'skill-io-contract.schema.json');
const genericSchemaRef = 'schema/skill-io-value.schema.json';

function clean(value) {
  return String(value ?? '').replace(/\s+/g, ' ').trim();
}

function list(value) {
  if (Array.isArray(value)) return value.map(clean).filter(Boolean);
  const item = clean(value);
  return item ? [item] : [];
}

function contractBody(text) {
  return text.replace(/^---[\s\S]*?---\s*/, '').match(/^## Contract\s*\n([\s\S]*?)(?=^##\s+|$)/m)?.[1] ?? '';
}

function contractDeclaration(body, label) {
  const pattern = label === 'input'
    ? /^(?:- Input:|\*\*Input schema\*\*|### Input schema)\s*(.+)$/im
    : /^(?:- Output:|\*\*Output schema\*\*|### Output schema)\s*(.+)$/im;
  return clean(body.match(pattern)?.[1]);
}

function schemaCandidates(text) {
  return [...new Set([...text.matchAll(/(?:schema|schemas)\/[A-Za-z0-9_./-]+\.json/g)].map((m) => m[0]))];
}

function portableSchemaRef(candidate) {
  if (!candidate) return null;
  const normalized = candidate.replace(/^\.agents\/skills\/platform\//, '');
  if (!/^(?:schema|schemas)\/[^\s]+\.json$/.test(normalized)) return null;
  if (fs.existsSync(path.join(root, normalized))) return normalized;
  if (fs.existsSync(path.join(root, candidate))) return normalized;
  return null;
}

function declaration({ frontmatterValue, contractValue, candidates, label }) {
  const declared = list(frontmatterValue);
  const description = declared.length ? declared.join('; ') : contractValue;
  const source = declared.length ? 'frontmatter' : contractValue ? 'contract' : 'inferred';
  const domainRef = candidates.map(portableSchemaRef).find(Boolean);
  return {
    description: description || `JSON ${label} accepted by the skill contract; refine with a domain schema when available.`,
    source,
    schemaRef: domainRef ?? genericSchemaRef,
    coverage: domainRef ? 'domain' : 'generic',
    ...(declared.length ? { declared } : {})
  };
}

export function buildSkillIoIndex(repoRoot = root) {
  const skills = {};
  for (const skill of collectSkills(repoRoot).sort((a, b) => a.path.localeCompare(b.path))) {
    const skillPath = path.join(repoRoot, skill.path, 'SKILL.md');
    const text = fs.readFileSync(skillPath, 'utf8');
    const frontmatter = parseFrontmatter(text);
    const body = contractBody(text);
    const refs = schemaCandidates(text);
    const key = `${skill.domain}/${skill.name}`;
    skills[key] = {
      skill: key,
      path: `${skill.path}/SKILL.md`,
      artifactType: clean(frontmatter.artifactType) || clean(frontmatter.category) || skill.domain,
      input: declaration({
        frontmatterValue: frontmatter.inputs,
        contractValue: contractDeclaration(body, 'input'),
        candidates: refs,
        label: 'input'
      }),
      output: declaration({
        frontmatterValue: frontmatter.outputs,
        contractValue: contractDeclaration(body, 'output'),
        candidates: refs,
        label: 'output'
      })
    };
  }
  return {
    schemaVersion: '1.0',
    generatedFrom: 'canonical-frontmatter-and-contract',
    genericSchemaRef,
    skills
  };
}

function schemaErrors(repoRoot, index) {
  const schema = JSON.parse(fs.readFileSync(path.join(repoRoot, 'schema', 'skill-io-contract.schema.json'), 'utf8'));
  const errors = validateJson(schema, index);
  const refs = new Set([index.genericSchemaRef]);
  for (const entry of Object.values(index.skills ?? {})) {
    refs.add(entry.input.schemaRef);
    refs.add(entry.output.schemaRef);
  }
  for (const ref of refs) {
    if (!/^(?:schema|schemas)\/[^\s]+\.json$/.test(ref)) errors.push(`$: invalid schema reference ${ref}`);
    else if (!fs.existsSync(path.join(repoRoot, ref))) errors.push(`$: missing schema reference ${ref}`);
    else {
      try {
        const document = JSON.parse(fs.readFileSync(path.join(repoRoot, ref), 'utf8'));
        const schemaKeywords = ['type', 'properties', 'items', 'allOf', 'anyOf', 'oneOf', 'const', 'enum', '$ref', '$defs', 'definitions'];
        if (!document || typeof document !== 'object' || Array.isArray(document) || !schemaKeywords.some((keyword) => Object.hasOwn(document, keyword))) {
          errors.push(`$: malformed schema reference ${ref}: JSON document is not a schema`);
        }
      } catch (error) {
        errors.push(`$: malformed schema reference ${ref}: ${error.message}`);
      }
    }
  }
  return errors;
}

export function validateSkillIoIndex(index, repoRoot = root) {
  if (!index || typeof index !== 'object') return ['$: I/O index must be an object'];
  return schemaErrors(repoRoot, index);
}

export function loadSkillIoIndex(repoRoot = root) {
  if (!fs.existsSync(path.join(repoRoot, 'schema', 'skill-io-index.json'))) {
    throw new Error('missing schema/skill-io-index.json');
  }
  let index;
  try {
    index = JSON.parse(fs.readFileSync(path.join(repoRoot, 'schema', 'skill-io-index.json'), 'utf8'));
  } catch (error) {
    throw new Error(`malformed schema/skill-io-index.json: ${error.message}`);
  }
  const errors = validateSkillIoIndex(index, repoRoot);
  if (errors.length) throw new Error(errors.join('; '));
  return index;
}

function main() {
  const write = process.argv.includes('--write');
  const check = process.argv.includes('--check');
  const generated = buildSkillIoIndex(root);
  const generatedErrors = validateSkillIoIndex(generated, root);
  if (generatedErrors.length) throw new Error(generatedErrors.join('; '));
  if (write) fs.writeFileSync(indexPath, `${JSON.stringify(generated, null, 2)}\n`);
  if (check) {
    const actual = loadSkillIoIndex(root);
    if (JSON.stringify(actual) !== JSON.stringify(generated)) throw new Error('schema/skill-io-index.json is stale; run validate-skill-io.mjs --write');
  }
  console.log(JSON.stringify({ status: 'pass', mode: write ? 'write' : check ? 'check' : 'dry-run', skills: Object.keys(generated.skills).length, domainSchemas: Object.values(generated.skills).filter((entry) => entry.input.coverage === 'domain' || entry.output.coverage === 'domain').length, genericSchemas: Object.values(generated.skills).filter((entry) => entry.input.coverage === 'generic' && entry.output.coverage === 'generic').length }, null, 2));
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main();
