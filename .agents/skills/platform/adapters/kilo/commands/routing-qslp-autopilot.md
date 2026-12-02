---
description: "Run a bounded, vendor-neutral QSLP campaign over every canonical Skill, producing auditable inventory, review, research, prioritization, issue-slicing, dependency-wave, validation, release, and post-release artifacts without assuming a particular agent runtime."
---
# qslp-autopilot

When to use: Run a bounded, vendor-neutral QSLP campaign over every canonical Skill, producing auditable inventory, review, research, prioritization, issue-slicing, dependency-wave, validation, release, and post-release artifacts without assuming a particular agent runtime.

## Workflow

1. Read the canonical skill at .agents/skills/routing/qslp-autopilot/SKILL.md and execute its Process.

## Deliverables

- qslp-autopilot artifact

## Guardrails

- risk: high; trust tier: 4; approval required: yes
- side effects: delegated-local-repository-effects-only, delegated-remote-effects-only-with-explicit-effect-approval
- isolation: none; model tier: router

Stop when: Return one schema-valid QSLP campaign artifact when every canonical Skill has an explicit disposition and required waves are evidenced, or at a declared approval, blocker, stale point, unknown outcome, bounded-budget stop, or other terminal state; never silently omit a Skill or continue after a terminal condition.
