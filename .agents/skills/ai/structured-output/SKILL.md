---
name: "structured-output"
category: "ai"
maturity: "stable"
version: "1"
description: "Structured output for LLMs (JSON mode, function calling, constrained decoding, validation)"
license: "MIT"
capabilities:
  - apply structured output methods within explicit ai boundaries
  - analyze structured output for llms (json mode, function calling, constrained decoding, validation) with assumptions, constraints, and failure modes
  - produce and validate a ai artifact with evidence, decisions, and next steps
outputs: "output schema + prompt + validation harness + retry discipline."
sideEffects: []
dependencies: []
stopCondition: "Structured output green on acceptance suite with validation harness."
risk: "low"
trustTier: "1"
maxIterations: "6"
promptVersion: "2.0"
artifactType: "ai"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: .agents/skills/platform/fixtures/behavioral/structured-output.json
diataxis: "how-to"
tags: ["ai"]
compatibility: []
approvalRequired: "false"
approvalFor: []
---

## Contract

- Input: task description, output schema, acceptance criteria, edge cases.
- Output: output schema + prompt + validation harness + retry discipline.
- Scope: designs and validates structured output; does not deploy to production.
- Rule: designs and validates structured output; does not deploy to production.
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

Emit `StructuredOutputArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/structured-output/{identifier}.json`
- Markdown view: same filename with `.md` extension


# Structured Output

Produce reliable, parseable structured output from LLMs with validation and fallback.

## Process

### 1. Output schema
Define: JSON Schema or TypeScript type; required, optional, enum, format.
Examples: minimal, typical, edge, error; examples with schema.

**Completion criterion:** output schema with examples and validation rules.

### 2. Prompt and contract
System: intent, constraints, format instructions, schema.
User: task, inputs, examples, output format.
Function: name, description, parameters with type and enum.
Format: JSON, Markdown, list, or type.

**Completion criterion:** prompt and contract with schema, function, format instructions.

### 3. Constrained decoding
Grammar: context-free or regex; production rules for schema.
Stop tokens: EOS, eot, end of JSON, end of function.
Retry: exponential backoff, retry budget, circuit breaker, pager.

**Completion criterion:** grammar or regex with stop tokens and retry discipline.

### 4. Validation harness
Unit: schema, type, format, required, enum.
Integration: end-to-end with LLM and contract.
Property: multiple examples with schema and edge cases.
Business: business rule, semantic check, human approval.

**Completion criterion:** validation harness with unit, integration, property, business checks.

### 5. Retry and fallback
Parse failure: retry with repair, fallback to simpler model, circuit breaker, pager.
Fallback: simpler output, human, template, or rule.
Retry: exponential backoff, retry budget, circuit breaker, pager.

**Completion criterion:** retry and fallback discipline with retry, fallback, circuit breaker, pager.

## Rules

- No structured output accepted without validation green.
- No grammar accepted without coverage on edge cases.
- No retry discipline accepted without circuit breaker and pager.
- No fallback accepted without human or template escalation.

## Reproducibility and Safety Contract

- Version schemas, prompts, examples, model/provider, tool definitions, datasets, validators, and fixtures in a digest-based manifest with provenance, ACLs, and compatibility status.
- Define additive/breaking schema evolution, required/optional fields, unknown-field policy, migration/version negotiation, and citation/source fields where claims require evidence.
- Include negative/adversarial fixtures for prompt/tool injection, PII leakage, malformed JSON, type confusion, truncation, refusal, hallucinated citations, and partial outputs.
- Use bounded repair retries and explicit token/cost/latency/tool-call budgets. Stop on repeated invalid output, unsafe content, missing provenance, incompatible schema, or budget exhaustion. Mark validation as `planned` unless execution evidence exists.

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off
---
@include .agents/skills/platform/contract-base.xml
## Invocation

- Use when: The task involves model design, evaluation, prompting, RAG, MLOps, or AI system behavior.
- Do not use when: The request is ordinary application work with no model-specific decision.
- First action: Define task, data, model boundary, evaluation rubric, failure modes, and cost budget.
- Delegation: Use specialized evaluators or independent baselines; one model judgment is not proof.
- Evidence: return the declared artifact, validation result, blockers, and next consumer; never claim execution that did not occur.

## Evidence

- Confirm that the structured-output result satisfies its declared output contract and record the checks, assumptions, blockers, and residual risks that support completion.
- Preserve evidence for the structured-output workflow so a later agent can verify the result without relying on an unstated inference.
 