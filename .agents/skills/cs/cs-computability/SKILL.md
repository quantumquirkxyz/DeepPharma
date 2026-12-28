---
name: "cs-computability"
category: "cs"
maturity: "stable"
version: "2"
description: "Analyze computability questions — decidability, reductions, recognizability, and undecidability proofs — with formal problem transformations."
license: "MIT"
capabilities:
  - apply cs computability methods within explicit cs boundaries
  - analyze computability questions — decidability, reductions, recognizability, and undecidability proofs — with formal problem transformations
  - produce and validate an inline computability classification with reduction or recognizer evidence and a proof sketch
outputs: "An inline structured result with classification, reduction or recognizer construction, and proof sketch. Persist it only when requested or required for a downstream handoff."
sideEffects: []
dependencies: []
stopCondition: "Problem class, proof strategy, and reduction obligations explicit and checked."
risk: "low"
trustTier: "1"
maxIterations: "6"
promptVersion: "2.0"
artifactType: "cs"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: tests/skill-output-migration-auxiliary-cms-compilers-cs-db.test.mjs
diataxis: "how-to"
tags: ["cs"]
compatibility: ["cs-algorithms", "math-formal-proof"]
approvalRequired: "false"
approvalFor: []
---

## Contract

- Input: formal problem statement, machine/language definitions, and any known source problem.
- Output: an inline classification, reduction or recognizer construction, and proof sketch; persist it only when requested or required for a downstream handoff.
- Scope: state assumptions about encodings and machine model before proving.
- Rule: state assumptions about encodings and machine model before proving.
- Rule: documented standards override defaults; explicit project rules take precedence.
- Rule: if blocked by missing context or dependencies, surface the blocker before proceeding.

## Provenance

| Question | Answer |
|---|---|
| What is the source of truth? | The user's request, originating spec/issue, and the skill's declared outputs |
| What is in scope? | Work covered by the skill's acceptance criteria and completion rules |
| What is explicitly out of scope? | Files, behaviors, and decisions outside the skill's declared boundary |
| Who or what consumes this result afterward? | The user, or a downstream skill when a handoff is requested |
| What evidence proves it is done? | The classification, proof obligations, and assumptions are explicit and checked against the problem statement |
| What risk remains? | Subjective judgment calls, missing context, or external dependency failures


## Artifact

Return the classification, assumptions, reduction or recognizer construction, proof obligations, and validation record as the declared structured result. Persist an artifact only when the caller or downstream handoff requires it.

# cs-computability

Use this skill when the task involves decidability, recognizability, reductions, Rice-style reasoning, or a proof that a language or machine property cannot be decided.


## Rules

- Rule: define the language or decision problem before classifying it.
- Rule: name the reduction direction explicitly; for undecidability, reduce from a known hard problem to the target.
- Rule: separate decidable, recognizable, co-recognizable, and undecidable claims.
- Rule: verify that constructed machines halt exactly when the proof requires it.
- Rule: do not use Rice's theorem until the property is shown to be semantic and non-trivial.

## Steps

1. Restate the problem as a language membership or machine-property question.
2. Identify the closest canonical problem, such as `A_TM`, `HALT_TM`, `E_TM`, or `EQ_TM`.
3. Choose a proof strategy: decider, recognizer, mapping reduction, contradiction, or Rice theorem.
4. Build the machine transformation or algorithm with enough detail to check both directions.
5. Prove soundness and completeness of the construction.
6. State the final classification and any unresolved variants.

## Computability Obligations

- Reduction direction: reduce from a known-hard problem to the target (known-hard → target), never backward.
- Reduction function: verify the reduction function is computable and total; state its cost model.
- Semantic vs syntactic: distinguish semantic from syntactic properties before applying Rice's theorem; confirm the property is semantic and non-trivial.
- Halting problem: flag any claim that the halting problem is decidable; it is undecidable.
- Decidability classification: give an explicit classification — decidable, r.e. (recognizable), co-r.e., or neither — for every problem.

## Completion

- the skill's completion criteria are explicitly checked
- the classification, assumptions, reduction or recognizer construction, and proof sketch are present in the response
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off

## Fixtures

- Undecidable problems: Halting, ε-Halting, A_TM, NOT_EMPTY_TM, EQ_TM.
- Decidable problems: decidable language recognizers with explicit deciders.
- Reduction fixtures: many-one reductions with direction, computability, and totality checks.
- Busy Beaver known values: BB(1) = 1, BB(2) = 4, BB(3) = 6, BB(4) = 13.
---
@include .agents/skills/platform/contract-base.xml
## Reproducibility, Evidence, and Stop Conditions

- **Domain boundary:** Apply this contract specifically to computability: encodings, reductions, oracle assumptions, undecidability witnesses and formal proof; do not claim benchmark, execution, termination, or formal verification without evidence.
- **Provenance/privacy/licensing:** Record problem/source identifiers, versions, assumptions, transformations, dependencies, licenses and attribution; minimize or redact personal data and stop on restricted material.
- **Reproducibility manifest:** Capture canonical input encoding, implementation/pseudocode, environment, seeds, resource model, hashes and deterministic replay steps. Unknowns stay explicit.
- **Fixtures:** Specify a `known-solution` fixture with oracle and tolerance, and a `counterexample`/adversarial fixture that must fail or expose the stated boundary; do not imply either was run.
- **Uncertainty and formal proof:** State complexity model, numeric tolerances, invariant/termination obligations, confidence or approximation bounds, and attach machine-checkable proof artifacts when available; label unformalized claims.
- **Accessible output:** Provide language-agnostic pseudocode, semantic headings, text descriptions of diagrams, readable tables, and a plain-language interpretation.
- **Stop conditions:** Stop with status `blocked` when the input encoding, machine model, required premises, or proof obligations are missing or contradictory, or when adversarial evidence invalidates the proposed construction. Mark unsupported formal or empirical claims `uncertain`; do not imply unobserved execution.

## Validation Record

Return `status` (`planned`, `observed`, `validated`, `uncertain`, or `blocked`), manifest, fixture declarations, bounds/tolerances, proof obligations, accessibility/privacy/licensing checks, and unresolved assumptions.
## Invocation

- Use when: The request materially matches this cs skill's declared capability and requires its procedure or artifact.
- Do not use when: The request is only adjacent, asks for a different artifact, or lacks the context required by this skill.
- First action: State the matched objective, inspect declared inputs, and report missing context before acting.
- Delegation: Delegate only bounded independent work with an explicit output, scope, and verification contract.
- Evidence: return the declared artifact, validation result, blockers, and next consumer; never claim execution that did not occur.

## Evidence

- Confirm that the cs-computability result satisfies its declared output contract and record the checks, assumptions, blockers, and residual risks that support completion.
- Preserve evidence for the cs-computability workflow so a later agent can verify the result without relying on an unstated inference.

