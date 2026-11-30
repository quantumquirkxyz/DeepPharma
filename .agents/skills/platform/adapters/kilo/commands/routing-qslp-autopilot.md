---
description: "Run a bounded, vendor-neutral QSLP delivery workflow from a target and objective, producing auditable planning, review, research, implementation, validation, versioning, release, publication, and post-merge artifacts without assuming a particular agent runtime."
---
# qslp-autopilot

When to use: Run a bounded, vendor-neutral QSLP delivery workflow from a target and objective, producing auditable planning, review, research, implementation, validation, versioning, release, publication, and post-merge artifacts without assuming a particular agent runtime.

## Workflow

1. Read the canonical skill at .agents/skills/routing/qslp-autopilot/SKILL.md and execute its Process.

## Deliverables

- qslp-autopilot artifact

## Guardrails

- risk: high; trust tier: 4; approval required: yes
- side effects: delegated-local-repository-effects-only, delegated-remote-effects-only-with-explicit-approval
- isolation: none; model tier: router

Stop when: Return one schema-valid QslpAutopilotArtifact when the workflow reaches a terminal status, a declared handoff, an approval boundary, a stale or unknown outcome, or an exhausted budget; never continue after a terminal condition.
