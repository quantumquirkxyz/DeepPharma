---
name: "networking-protocols"
category: "networking"
maturity: "stable"
version: "1"
description: "Analyze network protocols — packet formats, handshakes, congestion control, routing, and transport behavior — with explicit timing and failure assumptions."
license: "MIT"
capabilities:
  - apply networking protocols methods within explicit networking boundaries
  - analyze network protocols — packet formats, handshakes, congestion control, routing, and transport behavior — with explicit timing and failure assumptions
  - produce and validate a networking artifact with evidence, decisions, and next steps
outputs: "protocol explanation, state machine or flow, timing assumptions, and likely failure modes."
sideEffects: []
dependencies: []
stopCondition: "Protocol state, message flow, and failure assumptions are explicit."
risk: "low"
trustTier: "1"
maxIterations: "6"
promptVersion: "2.0"
artifactType: "networking"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: tests/quality-warning-batch-b.json
diataxis: "how-to"
tags: ["networking"]
compatibility: []
approvalRequired: "false"
approvalFor: []
---

## Invocation

- Use when: The request materially matches this networking skill's declared capability and requires its procedure or artifact.
- Do not use when: The request is only adjacent, asks for a different artifact, or lacks the context required by this skill.
- First action: State the matched objective, inspect declared inputs, and report missing context before acting.
- Delegation: Delegate only bounded independent work with an explicit output, scope, and verification contract.
- Evidence: return the declared artifact, validation result, blockers, and next consumer; never claim execution that did not occur.

## Contract

- Input: protocol, actors, message sequence, network assumptions, captures/logs if available, and observed behavior.
- Output: protocol explanation, state machine or flow, timing assumptions, and likely failure modes.
- Scope: distinguish what the protocol guarantees from what an implementation happens to do.
- Rule: distinguish what the protocol guarantees from what an implementation happens to do.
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

Emit `NetworkingProtocolsArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/networking-protocols/{identifier}.json`
- Markdown view: same filename with `.md` extension


# networking-protocols

Use this skill when analyzing packet formats, handshakes, transport behavior, routing interactions, congestion control, or protocol-level failure scenarios.


## P1 Controls

- Emit a protocol manifest with version/draft, actors and identities, state machine, packet/message evidence, timing bounds, retry budget, capacity/error budget, rollback/abort, and provenance.
- Model QUIC and HTTP/3 separately from TCP/TLS: connection IDs, 0-RTT replay, stream flow control, loss recovery, migration, version negotiation, QPACK, and fallback/downgrade behavior. State what was not observed.
- Include IPv6 path, PMTUD, DNS/SVCB/HTTPS, NAT traversal, and identity/authentication assumptions where relevant; fail closed on unknown peer identity or downgrade policy.
- Preserve immutable capture/log digests and fixtures for loss, reordering, fragmentation, replay, handshake timeout, malformed frames, version negotiation, 0-RTT rejection, and telemetry gaps.

## Rules

- Rule: identify actors, state, and message direction before explaining behavior.
- Rule: separate transport, session, application, and routing concerns.
- Rule: call out retransmission, timeout, ordering, fragmentation, and congestion effects when relevant.
- Rule: use packet captures or logs as evidence, not as a substitute for a protocol model.
- Rule: state security assumptions such as authentication, encryption, and downgrade resistance.

## Steps

1. Define endpoints, intermediaries, protocol layer, and expected state transitions.
2. Trace the normal message flow and handshake.
3. Identify timing, retry, congestion, and ordering behavior.
4. Compare observed packets or logs against expected flow.
5. Analyze failure cases: loss, reordering, MTU, DNS, routing, TLS, and connection resets.
6. Summarize root cause candidates or design implications.

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off
---
@include .agents/skills/platform/contract-base.xml

