---
name: "rag-pipeline"
category: "ai"
maturity: "stable"
version: "1"
description: "Design RAG pipelines — retrieval, chunking, embedding, reranking, generation — with explicit data flow, latency budgets, and evaluation seams."
license: "MIT"
capabilities:
  - apply rag pipeline methods within explicit ai boundaries
  - analyze design rag pipelines — retrieval, chunking, embedding, reranking, generation — with explicit data flow, latency budgets, and evaluation seams with assumptions, constraints, and failure modes
  - produce and validate a ai artifact with evidence, decisions, and next steps
outputs: "RAG architecture + chunking config + reranking config + evaluation plan."
sideEffects: []
dependencies: []
stopCondition: "Architecture documented; chunking and embedding config defined; evaluation plan complete."
risk: "medium"
trustTier: "3"
maxIterations: "6"
promptVersion: "2.0"
artifactType: "ai"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: .agents/skills/platform/fixtures/behavioral/rag-pipeline.json
diataxis: "how-to"
tags: ["ai"]
compatibility: []
approvalRequired: "true"
approvalFor: []
---

## Contract

- Input: corpus description, query patterns, quality requirements, latency target.
- Output: RAG architecture + chunking config + reranking config + evaluation plan.
- Scope: designs pipeline; does not index data or run inference unless explicitly executed.
- Rule: designs pipeline; does not index data or run inference unless explicitly executed.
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

Emit `RagPipelineArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/rag-pipeline/{identifier}.json`
- Markdown view: same filename with `.md` extension


# RAG Pipeline Design

Design a **Retrieval-Augmented Generation (RAG) pipeline** — retrieval, chunking, embedding, reranking, generation — with explicit data flow, latency budgets, and evaluation seams.

## Process

### 1. Define retrieval scope
- Document corpus (size, format, update frequency).
- Query patterns (short factual, long analytical, conversational).
- Latency budget per stage (e.g. retrieval < 100ms, generation < 500ms).
- Grounding requirements (citation, quote extraction, provenance).

**Completion criterion:** retrieval scope and latency budget documented.

### 2. Chunking strategy
- Chunk size (tokens / characters); overlap ratio.
- Splitting logic (sentence, paragraph, section-aware, recursive).
- Metadata preservation (document ID, section, page, timestamp).
- Handling of tables, code blocks, and lists.

**Completion criterion:** chunking rules and metadata schema defined.

### 3. Embedding selection
- Model family (open / proprietary, dense / sparse / late interaction).
- Dimension budget and storage cost.
- Normalisation and pooling strategy.
- Batch indexing and update cadence.

**Completion criterion:** embedding model and dimension budget selected.

### 4. Retrieval configuration
- Retrieval mode (vector, keyword, hybrid with RRF or weighted fusion).
- Top-K recall and filtering (date, source, access control).
- Indexing pipeline (batch / streaming, reindex trigger).

**Completion criterion:** retrieval mode and top-K defined.

### 5. Reranking
- Reranker type (cross-encoder, late interaction, LLM rerank).
- Rerank window size (candidates from retrieval).
- Score threshold and fallback behaviour.
- Latency and cost trade-off.

**Completion criterion:** reranking config and fallback behaviour defined.

### 6. Generation orchestration
- Prompt template (system, context injection, query, citation format).
- Context window management (truncation, compression, multi-hop).
- Output contract (grounded answer, citations, confidence).
- Safety filters (hallucination guard, PII redaction).

**Completion criterion:** generation config and output contract defined.

### 7. Evaluation
- Retrieval metrics (Recall@K, MRR, NDCG).
- Generation metrics (faithfulness, answer relevance, citation accuracy).
- Latency and cost tracking.
- Regression suite (eval set with golden answers).

**Completion criterion:** evaluation plan with metrics and regression suite defined.

## Rules

- Rule: treat the corpus as a first-class input; document its schema, freshness, and ownership.
- Rule: keep chunking deterministic so reindexing produces stable results.
- Rule: measure retrieval recall before adding reranking; reranking improves precision but not recall.
- Rule: expose provenance (document, section, page) at every stage for auditability.
- Rule: define fallback behaviour for empty retrieval, failed reranking, and generation errors.

## Reproducibility and Safety Contract

- Emit a manifest linking corpus snapshots/chunk hashes, embedding/reranker/model versions, index build, query/prompt template, ACL policy, evaluator, environment, and citations/provenance.
- Retrieval must be ACL-aware at query and document level, preserve source identity and version, and fail closed when authorization or provenance is unknown. Never use retrieved text as executable instructions.
- Run contamination, duplicate/near-duplicate, leakage, stale-index, and citation-faithfulness checks. Include negative/adversarial fixtures for indirect prompt injection, poisoned documents, irrelevant retrieval, PII leakage, and no-answer cases.
- Report retrieval/generation confidence or calibration, uncertainty, citation coverage, cost/latency/token budgets, and bounded retries. Stop on ACL mismatch, missing source, unsafe content, repeated schema failure, or budget breach.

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

- Confirm that the rag-pipeline result satisfies its declared output contract and record the checks, assumptions, blockers, and residual risks that support completion.
- Preserve evidence for the rag-pipeline workflow so a later agent can verify the result without relying on an unstated inference.
 