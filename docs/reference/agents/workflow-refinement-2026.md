# Software-delivery workflow refinement (2026-12-27)

## Campaign fixed point

- Campaign: `qslp-workflow-refinement-20261227`
- Base revision: `a7b145523d0d85f2508699a86c065cc4bd211698`
- Branch: `feat/qslp-workflow-refinement`
- QSLP profile: `all-skills`; mode: `audit` followed by an approved local implementation batch
- Canonical inventory: 288 Skills (273 bundle, 15 platform), all covered by four QSLP slices
- Research window: 2026-11-27 through 2026-12-27; four qualifying fresh sources

## Problem and decision

The conventional delivery route already enforces roles, side-effect policy,
bounded review repair, fixed-point checkpoints, and runtime-neutral adapters.
Its workflow and graph nodes did not, however, carry an explicit typed artifact
frontier. A consumer could therefore be structurally connected while its
producer/consumer artifact contract remained implicit.

The approved refinement is deliberately narrow:

1. Add `inputArtifacts` and `outputArtifacts` to every workflow node.
2. Mirror those declarations in the graph projection.
3. Make the compiler reject missing, duplicate, unproduced, or mismatched
   artifact declarations.
4. Add positive and negative compiler tests and document the handoff contract.

No canonical Skill body, permission, remote-effect authority, conventional
sequence, review-fix budget, or runtime adapter capability is changed.

## Compatibility and rollback

Existing node IDs, dependencies, conditions, roles, effects, timeouts, retry
limits, terminal states, and generated-manifest workflow identity remain
unchanged. The change is additive to the declarative contract. Rollback is a
single revert of the workflow/graph/compiler/test/documentation batch followed
by regeneration of `orchestration/generated/software-delivery.manifest.json`
and the workflow compile gate.

## Evidence and gates

- QSLP audit completed with fresh research and four complete slice manifests;
  no Skill transformation was proposed.
- `npm run workflow:compile` passed after regeneration.
- `npm run workflow:validate` passed with `sideEffectsExecuted: false`.
- `node --test tests/delivery-control-plane.test.mjs` passed all 10 tests,
  including a negative unproduced-artifact handoff case.
- `git diff --check` passed.

The next consumer is the independent repository quality gate. Remote effects
remain out of scope and require separate publication authority.
