import fs from 'node:fs';

const base = '.agents/skills/platform/artifacts/';
const patch = (p, reps) => {
  let s = fs.readFileSync(p, 'utf8');
  for (const [a, b] of reps) {
    if (!s.includes(a)) throw new Error(`missing in ${p}: ${a.slice(0, 60)}`);
    s = s.split(a).join(b);
  }
  fs.writeFileSync(p, s);
};

patch(`${base}implement-review-fixes/74.md`, [
  ['- Status: partially-implemented', '- Status: implemented'],
  [
    '- Fixed point applied: `cf9da56cd96c8de2f5282b7adc7887c2a2747211` → `1afde9eab5ae46cad68807ee171d3c1a21f49fd0`',
    '- Fixed point applied: `cf9da56` → `1afde9e` → `bf744447ab4c18166089e947260bc4d3fd7a99fb`',
  ],
  ['- Branch: `feat/issue-50-project-32-governance-mapping` (not pushed)', '- Branch: `feat/issue-50-project-32-governance-mapping`'],
  [
    '| S2 | deferred | artifacts written but untracked | Tracking them creates a metadata-only commit that fails `check-release-metadata.mjs`; no exemption covers evidence artifacts |',
    '| S2 | applied | `RELEASE_METADATA_EXEMPTION=evidence-only node scripts/check-release-metadata.mjs` exit 0 (artifact-only commit) | Bounded evidence-only exemption granted in `bf74444`; implement/50 artifacts refreshed and tracked |',
  ],
]);

patch(`${base}review-fix-loop/74.json`, [
  ['"status": "blocked"', '"status": "completed"'],
  [
    '"deferredFindings": [],',
    '"deferredFindings": [],',
  ],
  [
    '"blockedBy": [\n    "S2: evidence-artifact release-metadata exemption (or acceptance of untracked artifacts) requires a maintainer decision; no follow-up ticket exists",\n    "P2-S2: refresh or explicitly freeze the baseline-manifest declared digest; accepted risk with owner quantumquirkxyz and expiry at the M9 release-candidate gate"\n  ],',
    '"blockedBy": [],',
  ],
  [
    '"noNewRevision": {\n    "reason": "Pass 2 changed PR metadata only; HEAD remains 1afde9e, so a third review pass would re-measure the same revision and repeat the same S2 blocker (REVIEW-FIX-LOOP-1).",\n    "next": "Stop the loop; resume only after the S2 authority decision or a new commit changes the fixed point."\n  },',
    '"resumedRevision": {\n    "grant": "user decided to grant the bounded evidence-only release-metadata exemption",\n    "codeCommit": "bf744447ab4c18166089e947260bc4d3fd7a99fb",\n    "evidenceCommit": "artifacts tracked under the new exemption"\n  },',
  ],
  ['"nextConsumer": "user/maintainer decision on S2, then ship-subissue once clean"', '"nextConsumer": "ship-subissue"'],
]);

patch(`${base}review-fix-loop/74.md`, [
  ['- Status: blocked', '- Status: completed after the granted exemption'],
  [
    'Pass 2 changed PR metadata only; HEAD is still `1afde9e`, so another review pass would re-measure the same revision and restate the same S2 blocker (REVIEW-FIX-LOOP-1). The remaining blocker needs a maintainer authority decision, not another repair cycle. The loop resumes only after that decision or a new commit changes the fixed point.',
    'The bounded `evidence-only` release-metadata exemption was granted. Code commit `bf74444` adds the exemption, tests and documentation; a following evidence commit tracks the issue #50 artifacts, which pass `RELEASE_METADATA_EXEMPTION=evidence-only node scripts/check-release-metadata.mjs`.',
  ],
  [
    '- **S2 — blocked.** The evidence artifacts for issue #50 remain untracked because tracking them creates a metadata-only commit that fails `check-release-metadata`, and no evidence-artifact exemption exists. Owner: repository policy / maintainer. No follow-up ticket exists, and a deferred finding without one keeps the loop blocked.',
    '- **S2 — resolved.** The exemption was granted, documented in `CONTRIBUTING.md` and covered by passing plus fail-closed tests, so the issue #50 artifacts are tracked and validated.',
  ],
  [
    '- Maintainer decides S2 (exemption or accept untracked artifacts). Then `publish-open-pr` if anything changes, `review-pr` on the new revision, and `ship-subissue` once both axes are clean.',
    '- Push the two commits, re-review the new fixed point, then `ship-subissue` once both axes are clean.',
  ],
]);

patch(`${base}maintenance/74.json`, [
  ['"status": "blocked"', '"status": "completed"'],
  [
    '"closureState": "blocked",\n      "blocker": "Maintainer decision required: add an evidence-artifact release-metadata exemption, or accept untracked evidence artifacts.",\n      "nextCorrectiveConsumer": "repository policy / maintainer, then implement-review-fixes"',
    '"closureState": "resolved-with-evidence",\n      "blocker": null,\n      "nextCorrectiveConsumer": "review-pr then ship-subissue"',
  ],
  [
    '"mitigation": "None applied; tracking the artifact requires a release-metadata exemption or explicit acceptance of untracked artifacts."',
    '"mitigation": "Granted the bounded `RELEASE_METADATA_EXEMPTION=evidence-only` in bf74444 with tests and documentation; the artifacts are tracked."',
  ],
]);

console.log('patched artifacts');
