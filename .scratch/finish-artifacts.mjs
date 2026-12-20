import fs from 'node:fs';

const base = '.agents/skills/platform/artifacts/';
const set = (p, a, b) => {
  const s = fs.readFileSync(p, 'utf8');
  if (!s.includes(a)) throw new Error(`missing in ${p}: ${a.slice(0, 60)}`);
  fs.writeFileSync(p, s.split(a).join(b));
};

// review-fix-loop JSON: finish the pass-2 resolution.
set(`${base}review-fix-loop/74.json`, '"status": "blocked",', '"status": "completed",');
set(
  `${base}review-fix-loop/74.json`,
  '"deferredFindings": [\n    {\n      "id": "S2",\n      "owner": "repository policy / maintainer",\n      "followUpTicket": null,\n      "reason": "needs a release-metadata exemption for evidence artifacts or explicit acceptance of untracked artifacts; deferred without a ticket keeps the loop blocked"\n    }\n  ],',
  '"deferredFindings": [],',
);
set(
  `${base}review-fix-loop/74.json`,
  '"blockedBy": [\n    "S2: evidence-artifact release-metadata exemption (or acceptance of untracked artifacts) requires a maintainer decision; no follow-up ticket exists",\n    "P2-S2: refresh or explicitly freeze the baseline-manifest declared digest; accepted risk with owner quantumquirkxyz and expiry at the M9 release-candidate gate"\n  ],',
  '"blockedBy": [],',
);
set(
  `${base}review-fix-loop/74.json`,
  '"noNewRevision": {\n    "reason": "Pass 2 changed PR metadata only; HEAD remains 1afde9e, so a third review pass would re-measure the same revision and repeat the same S2 blocker (REVIEW-FIX-LOOP-1).",\n    "next": "Stop the loop; resume only after the S2 authority decision or a new commit changes the fixed point."\n  },',
  '"resumedRevision": {\n    "grant": "user granted the bounded evidence-only release-metadata exemption",\n    "codeCommit": "2d7c88dcab7e8a1f10377b171d394b7340a1e480",\n    "evidenceCommits": ["77ad077b6f5b3058ad0cccc0685bdf75bdb9e419", "pending artifact-only commit"]\n  },',
);
set(`${base}review-fix-loop/74.json`, '"nextConsumer": "user/maintainer decision on S2, then ship-subissue once clean"', '"nextConsumer": "ship-subissue"');

// review-fix-loop Markdown view.
set(`${base}review-fix-loop/74.md`, '- Status: blocked', '- Status: completed after the granted exemption');
set(
  `${base}review-fix-loop/74.md`,
  '- **S2 — blocked.** The evidence artifacts for issue #50 remain untracked because tracking them creates a metadata-only commit that fails `check-release-metadata`, and no evidence-artifact exemption exists. Owner: repository policy / maintainer. No follow-up ticket exists, and a deferred finding without one keeps the loop blocked.',
  '- **S2 — resolved.** The bounded `evidence-only` exemption was granted, documented in `CONTRIBUTING.md` and covered by passing plus fail-closed tests, so the issue #50 artifacts are tracked and validated.',
);

// Maintenance handoff.
set(`${base}maintenance/74.json`, '"status": "blocked",', '"status": "completed",');
set(
  `${base}maintenance/74.json`,
  '"closureState": "blocked",\n      "blocker": "Maintainer decision required: add an evidence-artifact release-metadata exemption, or accept untracked evidence artifacts.",\n      "nextCorrectiveConsumer": "repository policy / maintainer, then implement-review-fixes"',
  '"closureState": "resolved-with-evidence",\n      "blocker": null,\n      "nextCorrectiveConsumer": "review-pr then ship-subissue"',
);
set(
  `${base}maintenance/74.json`,
  '"mitigation": "None applied; tracking the artifact requires a release-metadata exemption or explicit acceptance of untracked artifacts."',
  '"mitigation": "Granted the bounded `RELEASE_METADATA_EXEMPTION=evidence-only` in `2d7c88d` with tests and documentation; the artifacts are tracked."',
);

console.log('artifacts finished');
