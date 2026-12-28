---
name: "localization"
category: "cms"
maturity: "stable"
version: "1"
description: "Design internationalization (i18n) and localization (l10n) — string management, locale handling, RTL support, cultural adaptation — so the product works across languages and regions."
license: "MIT"
capabilities:
  - apply localization methods within explicit cms boundaries
  - analyze design internationalization (i18n) and localization (l10n) — string management, locale handling, rtl support, cultural adaptation — so the product works across languages and regions with assumptions, constraints, and failure modes
  - produce and validate a cms artifact with evidence, decisions, and next steps
outputs: "cms artifact containing the scoped result, supporting evidence, validation status, and residual risks required by this skill's contract."
sideEffects: []
dependencies: []
stopCondition: "Design internationalization (i18n) and localization (l10n) complete; artifact saved; completion criteria checked."
risk: "low"
trustTier: "1"
maxIterations: "6"
promptVersion: "2.0"
artifactType: "cms"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: tests/skill-output-migration-auxiliary-cms-compilers-cs-db.test.mjs
diataxis: "how-to"
tags: ["cms"]
compatibility: []
approvalRequired: "false"
approvalFor: []
---

## Contract

- Input: skill invocation with the user's request and available context.
- Output: a structured artifact or guidance aligned to the skill's declared outputs.
- Scope: stay within the skill's declared boundaries; do not broaden without explicit direction.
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

Emit `LocalizationArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/localization/{identifier}.json`
- Markdown view: same filename with `.md` extension


# localization

Design internationalization (i18n) and localization (l10n) — string management, locale handling, RTL support, cultural adaptation — so the product works across languages and regions.

## Goals
- Externalize all user-facing strings from code
- Support locale-aware formatting (dates, numbers, currencies)
- Handle RTL layouts and bidirectional text
- Integrate translation workflow with the development process


## i18n vs. l10n

| Concern | i18n (internationalization) | l10n (localization) |
|---|---|---|
| What | Code structure | Cultural adaptation |
| Who | Developers | Translators, local teams |
| When | Before shipping | Per locale |
| Examples | String IDs, ICU, format APIs | Translation, dates, currency |

## Steps

1. **Audit user-facing strings** — extract from code, templates, DB
2. **Choose a framework** — ICU MessageFormat, gettext, Fluent
3. **Define locale hierarchy** — en → en-GB → en-AU
4. **Handle formatting** — dates (Intl.DateTimeFormat), numbers, currencies
5. **Adapt UI** — text expansion (±30%), RTL layout, icons
6. **Integrate translations** — TMS integration, glossary, placeholders
7. **Test** — pseudolocalization, native speaker review

## Rules

- Rule: externalize all user-facing strings and preserve placeholders with translator context.
- Rule: handle pluralization, gender, date/time, currency, number, and collation rules by locale.
- Rule: design for text expansion, RTL, bidirectional text, and locale-specific layouts.
- Rule: separate source-language content governance from per-locale adaptation.
- Rule: include pseudolocalization and native-speaker review in validation.

## References
- `../cms-architecture/SKILL.md` — content localization
- `../../frontend/frontend-design/SKILL.md` — RTL design
- `../../accessibility/accessibility/SKILL.md` — language in a11y

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off
---
## Locale Verification Contract

- Use ICU MessageFormat (or an explicitly equivalent typed contract) for plural, select, gender, rich text, date, number, and currency; validate placeholder names/types and reject malformed messages.
- Test pseudo-locales with expansion, accented glyphs, bidi controls, missing translations, and long labels; test RTL with `dir=rtl`, mixed-direction content, mirrored geometry, icons, tables, and focus order.
- Define locale fallback, collation, timezone, numbering system, calendar, and Unicode normalization rules; record ICU/CLDR version and timezone data as evidence.
- Keep source content lifecycle separate from translation lifecycle, with stale-translation detection, glossary/context, reviewer identity, and rollback. Hand off visual/accessibility execution to accessibility skills and schema ownership to `cms-architecture`.
@include .agents/skills/platform/contract-base.xml
## Invocation

- Use when: The request materially matches this cms skill's declared capability and requires its procedure or artifact.
- Do not use when: The request is only adjacent, asks for a different artifact, or lacks the context required by this skill.
- First action: State the matched objective, inspect declared inputs, and report missing context before acting.
- Delegation: Delegate only bounded independent work with an explicit output, scope, and verification contract.
- Evidence: return the declared artifact, validation result, blockers, and next consumer; never claim execution that did not occur.

## Evidence

- Confirm that the localization result satisfies its declared output contract and record the checks, assumptions, blockers, and residual risks that support completion.
- Preserve evidence for the localization workflow so a later agent can verify the result without relying on an unstated inference.
 