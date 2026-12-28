---
name: "grpc-connect"
category: "backend"
maturity: "stable"
version: "1"
description: "gRPC and Connect (protobuf, ConnectRPC, grpc-gateway, streaming, code generation)."
license: "MIT"
capabilities:
  - apply grpc connect methods within explicit backend boundaries
  - analyze grpc and connect (protobuf, connectrpc, grpc-gateway, streaming, code generation) with assumptions, constraints, and failure modes
  - produce and validate a backend artifact with evidence, decisions, and next steps
outputs: "service contract design with proto definitions, streaming plan, and gateway configuration."
sideEffects: []
dependencies: []
stopCondition: "gRPC/Connect design complete; artifact saved; completion criteria checked."
risk: "medium"
trustTier: "3"
maxIterations: "6"
promptVersion: "2.0"
artifactType: "backend"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: .agents/skills/platform/fixtures/behavioral/grpc-connect.json
diataxis: "how-to"
tags: ["backend"]
compatibility: []
approvalRequired: "true"
approvalFor: []
---

## Contract

- Input: service interface requirements, data shapes, transport constraints, and client ecosystems.
- Output: service contract design with proto definitions, streaming plan, and gateway configuration.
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

Emit `GrpcConnectArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/grpc-connect/{identifier}.json`
- Markdown view: same filename with `.md` extension


# gRPC and Connect

Use this skill when designing gRPC services, ConnectRPC APIs, or gRPC-to-REST gateway layers — protobuf contracts, streaming patterns, code generation, and cross-language compatibility.


## Process

### 1. Define service and method surface
- List RPC methods: unary, server streaming, client streaming, or bidirectional.
- Assign method semantics: idempotent, safe, retriable, or side-effecting.
- Group methods into services by domain boundary and ownership.

**Completion criterion:** service surface documented with method semantics.

### 2. Design protobuf schema
- Define `.proto` file structure: packages, imports, message types, enums.
- Choose field numbering strategy to leave room for future fields.
- Define `google.protobuf` well-known types where applicable (Timestamp, Duration, Struct).

**Completion criterion:** proto schema documented with field numbering and type choices.

### 3. Plan versioning and compatibility
- Define backward-compatible evolution rules: additive fields only, reserved field numbers for removed fields.
- Choose wire compatibility testing strategy.
- Document how consumers detect schema changes (reflection, descriptor sets, or version headers).

**Completion criterion:** versioning and compatibility rules documented.

### 4. Design streaming and long-running operations
- Choose streaming type per use case: server streaming for feeds, client streaming for ingestion, bidi for chat or sync.
- Define flow-control, backpressure, and cancellation semantics.
- Plan timeout and keepalive for long-running streams.

**Completion criterion:** streaming design documented with flow control and timeout behavior.

### 5. Configure ConnectRPC and gateway
- Choose transport layer: pure gRPC, ConnectRPC (HTTP/JSON + gRPC), or both.
- Design `grpc-gateway` annotations for REST mapping if dual-protocol is needed.
- Define error mapping: gRPC status codes to HTTP status codes for REST clients.

**Completion criterion:** transport and gateway configuration documented.

### 6. Plan code generation and CI
- Define generator pipeline: protoc plugins for Go, TypeScript, Python, etc.
- Set up generated code versioning and CI validation.
- Document client SDK packaging and distribution strategy.

**Completion criterion:** code generation pipeline and CI integration documented.

## Rules

- Rule: never reuse field numbers; reserve removed numbers immediately.
- Rule: treat proto files as public API contracts; review changes with the same rigor as REST API changes.
- Rule: use packages and import boundaries to prevent schema sprawl across teams.
- Rule: document retry budgets, idempotency keys, and safe-for-retry semantics per method.
- Rule: enable reflection and health checking for operational visibility.
- Rule: validate proto files in CI with linter, breaking-change detector, and code generation check.

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off
---
@include .agents/skills/platform/contract-base.xml

## P1 Operational Audit Addendum

- Contract: define caller-visible request/response or command contract, ownership, timeout, retry, cancellation, and compatibility rules; include a versioned schema or event envelope with id, type, version, occurredAt, tenantId, traceId, and idempotencyKey where applicable.
- Reliability: make retries and side effects idempotent, and specify a crash/replay fixture proving no duplicate effect after timeout, restart, or redelivery.
- Security: define ACL checks, tenant isolation, least privilege, PII classification/redaction, and negative cases for cross-tenant access, missing claims, malformed envelopes, replayed keys, and unauthorized admin paths.
- SLOs and evidence: state latency, error, throughput, and cost SLOs; capture a pre-change baseline of metrics, trace, schema digest, load assumptions, and post-change evidence.
- Provenance: record source requirements, assumptions, versions, fixture IDs, evidence timestamps, and residual unknowns; do not claim runtime behavior from design-only evidence.
- Completion gate: cover normal, timeout, crash/restart, duplicate, overload, dead-letter, authorization, PII, and dependency-outage cases with rollback or forward-fix ownership.
## Invocation

- Use when: The request materially matches this backend skill's declared capability and requires its procedure or artifact.
- Do not use when: The request is only adjacent, asks for a different artifact, or lacks the context required by this skill.
- First action: State the matched objective, inspect declared inputs, and report missing context before acting.
- Delegation: Delegate only bounded independent work with an explicit output, scope, and verification contract.
- Evidence: return the declared artifact, validation result, blockers, and next consumer; never claim execution that did not occur.

## Evidence

- Confirm that the grpc-connect result satisfies its declared output contract and record the checks, assumptions, blockers, and residual risks that support completion.
- Preserve evidence for the grpc-connect workflow so a later agent can verify the result without relying on an unstated inference.
 