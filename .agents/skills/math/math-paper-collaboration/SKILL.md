---
name: "math-paper-collaboration"
category: "math"
maturity: "stable"
version: "2"
description: "Manage mathematical paper collaboration — Overleaf / GitHub / arXiv integration, citation tracking, version control, reproducible computation links, and co-author coordination."
license: "MIT"
capabilities:
  - apply math paper collaboration methods within explicit math boundaries
  - analyze manage mathematical paper collaboration — overleaf / github / arxiv integration, citation tracking, version control, reproducible computation links, and co-author coordination with assumptions, constraints, and failure modes
  - produce and validate a math artifact with evidence, decisions, and next steps
outputs: "shared repo + collaboration rules + arXiv package."
sideEffects: []
dependencies: []
stopCondition: "Source repository has version tags; collaboration rules saved; arXiv package complete."
risk: "low"
trustTier: "1"
maxIterations: "6"
promptVersion: "2.0"
artifactType: "math"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: "evals/behavioral/math-paper-collaboration.json"
fixtures:
  collaboration-workflow:
    description: "Overleaf/GitHub sync workflow; merge rules and version tags verified end to end"
    source: "COLLABABORATION.md + repo tags"
  citation-tracking:
    description: "Single .bib file, no duplicate keys, every citation verified against its source"
    source: "references.bib + source links"
  arxiv-package-validation:
    description: "arXiv package compiles; .tex/.bib/.sty/figures complete; README present"
    source: "arXiv source package"
diataxis: "how-to"
tags: ["math"]
compatibility: []
approvalRequired: "false"
approvalFor: []
---

## Invocation

- Use when: The task requires derivation, proof, formal reasoning, or quantitative validation.
- Do not use when: A qualitative explanation is sufficient and no mathematical artifact is requested.
- First action: Declare notation, assumptions, domain, and target statement before calculating.
- Delegation: Use independent derivations or computational checks and reconcile discrepancies.
- Evidence: return the declared artifact, validation result, blockers, and next consumer; never claim execution that did not occur.

## Contract

- Input: paper title, co-authors, citation database, computation artifacts.
- Output: shared repo + collaboration rules + arXiv package.
- Scope: manages collaboration artifacts; does not write the mathematics.
- Rule: manages collaboration artifacts; does not write the mathematics.
- Rule: documented standards override defaults; explicit project rules take precedence.
- Rule: if blocked by missing context or dependencies, surface the blocker before proceeding.

## Provenance

| Question | Answer |
|---|---|
| What is the source of truth? | The user's request, originating spec/issue, and the skill's declared outputs |
| What is in scope? | Work covered by the skill's acceptance criteria and completion rules |
| What is explicitly out of scope? | Files, behaviors, and decisions outside the skill's declared boundary |
| Who or what consumes this artifact afterward? | The next skill in the workflow or the user |
| What evidence proves it is done? | Completion criteria met, artifact saved, validation passed |
| What risk remains? | Subjective judgment calls, missing context, or external dependency failures


## Artifact

Emit `MathPaperCollaborationArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/math-paper-collaboration/{identifier}.json`
- Markdown view: same filename with `.md` extension


# Math Paper Collaboration

Coordinate a **mathematical paper** from first draft to arXiv submission — with version control, citation tracking, reproducible computation links, and co-author rules.

## When to use

- A paper has multiple co-authors.
- A paper needs a reproducible computation appendix.
- A paper needs to be submitted to arXiv with clean source.

## Process

### 1. Set up the repository

Choose:

- **Overleaf** — for LaTeX users who prefer an integrated editor; share link.
- **GitHub + Overleaf sync** — for version control + easy collaboration.
- **Git + arXiv source** — for full reproducibility; push source + compiled PDF.

Create:

- `main.tex`, `references.bib`, `styles/`.
- `reproducibility/` folder linking to computation artifacts (see `math-computation-reproducible`).

**Completion criterion:** repository initialised; co-authors have access.

### 2. Citation tracking

- Maintain a single `.bib` file; no duplicate keys.
- Use `bibtex` or `biber`; declare a style (`amsplain`, `alpha`, etc.).
- Track sources: each entry links to a source (arXiv, journal, book).
- For each citation in the paper, confirm it supports the claim (not just nearby in text).
- Record citation database state: version, retrieval date, and source for each entry.

**Completion criterion:** `.bib` clean; citations verified; citation database state recorded.

### 3. Collaboration rules

Document (e.g. `COLLABORATION.md`):

- **Who writes which section** — by name / role.
- **Review cycle** — who reads which version; how comments are tracked.
- **Merge rules** — how edits are integrated (pull request / Overleaf track changes).
- **Version tags** — `v0.1` (draft), `v1.0` (submission), `v1.1` (revision).
- **Authorship order** — confirmed by all co-authors.

**Completion criterion:** rules file saved and acknowledged by co-authors.

### 4. Version control with reproducible computation links

Link to computation artifacts:

- Git tag / DOI for the computation.
- Container image hash.
- Manifest file.

In the paper appendix, cite the computation: "Verified with SymPy 1.13; see repository [DOI] for code, container, and manifest."

**Completion criterion:** links present; reproducibility statement in appendix; repo tagged.

### 5. ArXiv package

Prepare:

- Source `.tex` + `.bib` + `.sty`.
- Figures (`.tikz`, `.pdf`).
- Compiled `.pdf`.
- Metadata (`title.tex`, `abstract.tex`).
- `README.md` describing the structure.

**Completion criterion:** package complete; arXiv upload possible.

## Notes

- Pair with `math-computation-reproducible` for the computation appendix.
- Pair with `math-formal-proof` for a formal proof appendix.
- For co-authors using different tools, agree on `.bib` format early.

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off
---
@include .agents/skills/platform/contract-base.xml
## Reproducibility, Evidence, and Stop Conditions

- **Domain boundary:** Apply this contract specifically to paper-collaboration: authorship provenance, formal artifacts, review state and reproducible handoff; do not invent computation, literature access, proof checking, or compilation.
- **Provenance and licensing:** Record source/version/date, transformations, dependencies, authorship, citation, license, and redistribution limits; separate supplied facts from derived claims and protect private collaborator data.
- **Reproducibility manifest:** Include exact inputs, notation/schema, parameters, software versions, seeds, commands or pseudocode, and hashes. Missing evidence remains `unknown`.
- **Fixtures:** Specify one claim with traceable supporting evidence and a complete author/reviewer handoff, plus one case with missing provenance or unresolved review status that must be flagged. Include numeric tolerances only when the claim is quantitative. These are test specifications, not claims of execution.
- **Uncertainty and proof:** State assumptions, error bounds, conditioning, tolerances and confidence convention. Attach proof obligations and formal proof artifacts when available; otherwise label reasoning `informal`.
- **Accessible output:** Use semantic headings, readable equations/tables, text alternatives, descriptive captions, high contrast and a plain-language summary.
- **Stop conditions:** Stop with status `blocked` if authorship, review authority, provenance, licensing, privacy boundaries, or required inputs are unresolved or contradictory. Mark unsupported claims `uncertain`; do not claim formal verification or compilation unless observed.

## Validation Record

Return `status` (`planned`, `observed`, `validated`, `uncertain`, or `blocked`), manifest, fixture expectations, assumptions, tolerances, proof obligations, accessibility/privacy/licensing checks, and explicit unknowns.
 