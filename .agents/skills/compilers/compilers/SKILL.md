---
name: "compilers"
category: "compilers"
maturity: "stable"
version: "1"
description: "Design and implement compilers and interpreters — lexer, parser, AST, type checking, code generation, optimization — with correctness and modularity."
license: "MIT"
capabilities:
  - apply compilers methods within explicit compilers boundaries
  - analyze design and implement compilers and interpreters — lexer, parser, ast, type checking, code generation, optimization — with correctness and modularity with assumptions, constraints, and failure modes
  - produce and validate a compilers artifact with evidence, decisions, and next steps
outputs: "compilers artifact containing the scoped result, supporting evidence, validation status, and residual risks required by this skill's contract."
sideEffects: []
dependencies: []
stopCondition: "Design and implement compilers and interpreters complete; artifact saved; completion criteria checked."
risk: "low"
trustTier: "1"
maxIterations: "6"
promptVersion: "2.0"
artifactType: "compilers"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: tests/skill-output-migration-auxiliary-cms-compilers-cs-db.test.mjs
diataxis: "how-to"
tags: ["compilers"]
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

Emit `CompilersArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/compilers/{identifier}.json`
- Markdown view: same filename with `.md` extension


# compilers

Design and implement compilers and interpreters — lexer, parser, AST, type checking, code generation, optimization — with correctness and modularity.

## Goals
- Build a correct front-end (lexer → parser → AST)
- Implement type checking or interpretation
- Generate valid output (bytecode, IR, machine code)
- Structure the compiler for extension and testing


## Compiler Phases

```
Source → Lexer → Tokens → Parser → AST
                               ↓
                    Semantic Analysis (type check)
                               ↓
                    Optimization (optional)
                               ↓
                    Code Generation → Target
```

## Steps

1. **Define the grammar** — EBNF, ensure it is unambiguous
2. **Implement the lexer** — token stream, handle lexing errors
3. **Implement the parser** — recursive descent, LL(1), or LR
4. **Build the AST** — visitor pattern for traversal
5. **Add semantic analysis** — scope, type checking, symbol table
6. **Generate output** — bytecode, IR, or native code
7. **Add optimization passes** — dead code elimination, constant folding
8. **Write tests** — golden tests, fuzzing, property-based testing

## Rules

- Rule: define grammar and semantics before selecting parser or IR implementation details.
- Rule: keep lexer, parser, semantic analysis, and code generation boundaries explicit.
- Rule: validate each phase with a narrow oracle before testing the full pipeline.
- Rule: preserve source spans and diagnostics through transformations.
- Rule: do not add optimization passes until correctness and observability are stable.

## References
- `../os/SKILL.md` — system calls for code execution
- `../../cs/cs-algorithms/SKILL.md` — parsing algorithms
- `../../math/math-formal-proof/SKILL.md` — correctness proofs

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off
---
## Implementation Boundaries

- Preserve explicit hand-offs: `compiler-design` supplies grammar, representations, invariants, and recovery policy; this skill implements stages and runtime integration; `compiler-testing` supplies fixtures, differential/property/fuzz/conformance execution, and oracles.
- Enforce deterministic outputs and diagnostics by pinning toolchain/input ordering, isolating environment state, and comparing repeated-run manifests and digests.
- Implement recovery with bounded progress, synchronization sets, error nodes, source spans, stable diagnostic codes, and no silent continuation after invalid state.
- Sandbox compiler input, macros/plugins, and generated code with least-privilege capabilities, CPU/memory/time/output limits, cancellation, and no implicit network or filesystem access.
- Completion requires stage invariants, negative/recovery fixtures, differential/property/fuzz/conformance evidence, and explicit residual unknowns.
@include .agents/skills/platform/contract-base.xml
## Invocation

- Use when: The request materially matches this compilers skill's declared capability and requires its procedure or artifact.
- Do not use when: The request is only adjacent, asks for a different artifact, or lacks the context required by this skill.
- First action: State the matched objective, inspect declared inputs, and report missing context before acting.
- Delegation: Delegate only bounded independent work with an explicit output, scope, and verification contract.
- Evidence: return the declared artifact, validation result, blockers, and next consumer; never claim execution that did not occur.

## Evidence

- Confirm that the compilers result satisfies its declared output contract and record the checks, assumptions, blockers, and residual risks that support completion.
- Preserve evidence for the compilers workflow so a later agent can verify the result without relying on an unstated inference.
 