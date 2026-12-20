#!/usr/bin/env node

/**
 * Documentation inventory and gate.
 *
 * The inventory is deliberately read-only.  It reports work that must be done
 * by a documentation owner; it never deletes or rewrites source material.
 */
import { readFile, readdir, stat } from "node:fs/promises";
import { existsSync } from "node:fs";
import path from "node:path";
import process from "node:process";
import { pathToFileURL } from "node:url";

const repo = process.cwd();
const docsRoot = path.join(repo, "docs");
const manifestPath = path.join(docsRoot, "documentation-manifest.json");
const localBooksRoot = path.join(docsRoot, "_local-books");

// These are scope markers, not a request to delete the academic source files.
// In particular, binary books remain preserved and are reported as inventory
// findings until a separately approved migration says otherwise.
const ACADEMIC_PATH = /(^|\/)(academic|academic_docs)(\/|$)/i;
const ACADEMIC_TOKEN =
  /\b(academic|academia|académic[oa]s?|student(?:s)?|instructor(?:s)?|course(?:s)?|rubric|assignment|syllabus|university|thesis|dissertation|professor(?:s)?|estudiante(?:s)?|docente(?:s)?|asignatura|rúbrica|consigna)\b/giu;
const INSTITUTIONAL_TOKEN =
  /\b(institutional|institution|institucional(?:es)?|institución(?:es)?|hospital(?:es)?|health[- ]center(?:s)?|centro(?:s)? de salud|salmi)\b/giu;

// The vocabulary is taken from docs/reference/software-engineering/
// artifact-contracts.md.  `status:*` is the machine-readable form checked
// here; prose such as "Status: accepted for MVP" is not a persisted state.
const STATUS_VOCABULARY = new Set([
  "draft",
  "in-progress",
  "ready",
  "approved",
  "rejected",
  "blocked",
  "completed",
  "superseded",
  "expired",
]);
const NORMATIVE_PATHS = new Set([
  "docs/documentation-policy.md",
  "docs/documentation-migration-inventory.md",
  "docs/reference/documentation-validation.md",
  "docs/decisions/README.md",
]);

const relative = (file) => path.relative(repo, file).split(path.sep).join("/");
const sort = (items) => [...items].sort((a, b) => a.localeCompare(b));
async function walk(directory) {
  const result = [];
  for (const entry of await readdir(directory, { withFileTypes: true })) {
    if (entry.isDirectory() && path.join(directory, entry.name) === localBooksRoot) continue;
    const full = path.join(directory, entry.name);
    if (entry.isDirectory()) result.push(...(await walk(full)));
    else result.push(full);
  }
  return result;
}

function add(findings, category, detail) {
  findings.push({ category, ...detail });
}

export function checkNormativeMetadata(file, text, findings, relativePath = relative(file)) {
  const statusMatch = text.match(/^- Status:\s*(.+)$/im);
  const status = statusMatch?.[1]?.trim().toLowerCase();
  const isDecision = relativePath.startsWith("docs/decisions/") && relativePath.endsWith(".md");
  const hasNormativeMetadata = /^- (?:Owner|Date|Scope|Verification):\s*\S/im.test(text);
  if (!NORMATIVE_PATHS.has(relativePath) && !isDecision && !hasNormativeMetadata) return;

  const required = ["Owner", "Status", "Date", "Scope", "Verification"];
  for (const field of required) {
    const pattern = new RegExp(`^- ${field}:\\s*\\S`, "im");
    if (!pattern.test(text)) {
      add(findings, "normative-metadata-missing", {
        file: relativePath,
        field,
      });
    }
  }
  if (status !== "accepted") return;
}

async function checkLinks(files, findings) {
  const markdown = files.filter((file) => file.endsWith(".md"));
  // Covers normal links and images, while intentionally ignoring HTML links.
  const linkPattern = /!?\[[^\]]*]\(([^)\s]+)(?:\s+["'][^"']*["'])?\)/g;
  for (const file of markdown) {
    const text = await readFile(file, "utf8");
    for (const match of text.matchAll(linkPattern)) {
      const destination = match[1].replace(/^<|>$/g, "");
      if (/^(?:[a-z][a-z\d+.-]*:|\/\/|#)/iu.test(destination)) continue;
      const [target] = destination.split("#", 1);
      if (!target) continue;
      const resolved = path.resolve(path.dirname(file), decodeURIComponent(target));
      if (!existsSync(resolved)) {
        add(findings, "broken-link", {
          file: relative(file),
          target: destination,
        });
      }
    }
  }
}

async function checkOneManifest(manifestFile, files, findings) {
  let manifest;
  try {
    manifest = JSON.parse(await readFile(manifestFile, "utf8"));
  } catch (error) {
    add(findings, "manifest-invalid", {
      path: relative(manifestFile),
      message: `cannot read manifest: ${error.message}`,
    });
    return;
  }
  const actual = new Set(files.map(relative));
  const declared = new Set((manifest.entries ?? []).map((entry) => entry.path));
  for (const file of sort([...actual].filter((item) => !declared.has(item)))) {
    add(findings, "manifest-missing", { path: file });
  }
  for (const file of sort([...declared].filter((item) => !actual.has(item)))) {
    add(findings, "manifest-stale", { path: file });
  }
  const declaredCount = manifest.counts?.files;
  if (declaredCount !== undefined && declaredCount !== actual.size) {
    add(findings, "manifest-count", {
      declared: declaredCount,
      actual: actual.size,
    });
  }
}

async function checkManifest(files, findings) {
  await checkOneManifest(manifestPath, files, findings);
}

async function checkScope(files, findings) {
  for (const file of files) {
    const repoPath = relative(file);
    if (ACADEMIC_PATH.test(repoPath)) {
      add(findings, "academic-scope", { path: repoPath, reason: "academic path" });
    }
    if (!file.endsWith(".md")) continue;
    const lines = (await readFile(file, "utf8")).split(/\r?\n/);
    lines.forEach((line, index) => {
      for (const match of line.matchAll(ACADEMIC_TOKEN)) {
        add(findings, "academic-token", {
          file: repoPath,
          line: index + 1,
          token: match[0],
        });
      }
      for (const match of line.matchAll(INSTITUTIONAL_TOKEN)) {
        add(findings, "institutional-token", {
          file: repoPath,
          line: index + 1,
          token: match[0],
        });
      }
    });
  }
}

async function checkIndexes(files, findings) {
  const directories = new Set(
    files.map((file) => path.dirname(file)).filter((directory) => directory.startsWith(docsRoot)),
  );
  for (const directory of sort([...directories])) {
    if (directory === docsRoot) continue;
    const entries = await readdir(directory, { withFileTypes: true });
    const hasDocumentation = entries.some(
      (entry) => entry.isFile() && /\.(?:md|pdf|docx?|pptx?|html?)$/iu.test(entry.name),
    );
    const hasIndex = entries.some(
      (entry) => entry.isFile() && /^(?:README|index)\.md$/iu.test(entry.name),
    );
    if (hasDocumentation && !hasIndex) add(findings, "missing-index", { path: relative(directory) });
  }
}

async function checkDecisions(files, findings) {
  const decisionDirectory = path.join(docsRoot, "decisions");
  const indexPath = path.join(decisionDirectory, "README.md");
  let index;
  try {
    index = await readFile(indexPath, "utf8");
  } catch (error) {
    add(findings, "decision-not-indexed", {
      path: relative(indexPath),
      message: `cannot read ADR index: ${error.message}`,
    });
    return;
  }
  for (const file of sort(files.filter((item) => item.startsWith(decisionDirectory) && /^ADR-\d+-.+\.md$/u.test(path.basename(item))))) {
    if (!index.includes(path.basename(file))) {
      add(findings, "decision-not-indexed", { path: relative(file) });
    }
  }
}

async function checkStatuses(files, findings) {
  for (const file of files.filter((item) => item.endsWith(".md"))) {
    const text = await readFile(file, "utf8");
    checkNormativeMetadata(file, text, findings);
    for (const match of text.matchAll(/\bstatus:([a-z][a-z0-9-]*)\b/giu)) {
      const value = match[1].toLowerCase();
      if (!STATUS_VOCABULARY.has(value)) {
        const before = text.slice(0, match.index);
        add(findings, "status-outside-vocabulary", {
          file: relative(file),
          line: before.split(/\r?\n/).length,
          value,
        });
      }
    }
  }
}

function printReport(mode, findings) {
  const counts = Object.fromEntries(
    [...new Set(findings.map((finding) => finding.category))].sort().map((category) => [
      category,
      findings.filter((finding) => finding.category === category).length,
    ]),
  );
  console.log(JSON.stringify({ mode, findings, counts, total: findings.length }, null, 2));
}

export async function run(mode = "inventory") {
  if (!["inventory", "enforce"].includes(mode)) {
    throw new Error("Usage: node scripts/check-docs.mjs [inventory|enforce]");
  }

  const files = await walk(docsRoot);
  const findings = [];
  await checkLinks(files, findings);
  await checkManifest(files, findings);
  await checkScope(files, findings);
  await checkIndexes(files, findings);
  await checkDecisions(files, findings);
  await checkStatuses(files, findings);

  printReport(mode, findings);
  return findings;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    const findings = await run(process.argv[2] ?? "inventory");
    if ((process.argv[2] ?? "inventory") === "enforce") {
      const blockingFindings = findings.filter(
        (finding) =>
          finding.category === "broken-link" ||
          finding.category === "decision-not-indexed" ||
          finding.category.startsWith("manifest-") ||
          finding.category === "normative-metadata-missing" ||
          finding.category === "academic-scope",
      );
      process.exit(blockingFindings.length ? 1 : 0);
    }
  } catch (error) {
    console.error(error.message);
    process.exit(2);
  }
}
