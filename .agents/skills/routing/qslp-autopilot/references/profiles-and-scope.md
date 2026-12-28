# Profiles And Scope

Load this reference before inventorying or creating work items. A profile changes scope and completion criteria; it never widens authority.

## Profile Matrix

| Profile | Scope authority | Objective | Required work | Completion boundary |
|---|---|---|---|---|
| `all-skills` | Full `scripts/skill-inventory.mjs` entries, including classified platform entries | `modify-all` by default | Assess every entry; implement selected changes sequentially; run full bundle gates | Every entry has a disposition; selected changes and release/no-release decision reconcile |
| `bundle-audit` | Full bundle entries, excluding platform infrastructure only when inventory classification proves the exclusion | `evaluate-all` unless explicitly changed | Research and assess every entry; no edits by default | Complete dispositions and audit artifact; no release unless explicitly converted to `modify-all` |
| `skill-change` | Explicit `skillIds` and canonical paths supplied by the request/Issue | `modify-all` for only that set | Assess selected Skills plus transitive consumers/dependencies; implement only selected paths | Selected scope and dependents validate; unrelated Skills remain out of scope |
| `incident-hotfix` | Explicit incident-linked Skill paths and emergency policy scope | Targeted `modify-all` | Minimize time-to-fix, preserve incident evidence, run required security/regression checks | Hotfix verification and approved publication/recovery evidence; no unrelated modernization |
| `release` | Existing merged candidate and its recorded changed Skill set | Release-only | Reconcile version surfaces, gates, approvals, tag/release, and post-release state | Release candidate and provider state reconcile; no Skill edits |

## Scope Rules

1. The profile and `scopeDigest` are immutable after intake. A profile cannot silently fall back to `all-skills`.
2. `all-skills` inventory authority is the sorted `entries` output from `scripts/skill-inventory.mjs`; record its count, bundle/platform counts, and digest. `validate-skills` is a validator over its executable bundle set, not a replacement inventory. Any denominator difference must be listed as an explicit reconciliation record with paths and reason.
3. A scoped profile must list unique canonical `skillIds` and paths, the selecting Issue/request, rationale, and excluded-scope statement. Dependencies/consumers may be read and validated, but edits outside scope require a new approval and scope digest.
4. `release` cannot create or edit a Skill. It consumes a merged candidate and rejects missing child PR, candidate digest, version, changelog, lock/projection, gate, or approval evidence.
5. Profile-specific completion criteria override generic campaign criteria only by narrowing them. They cannot waive independent verification, fixed-point checks, exact effect approval, or provider reconciliation.

## Intake Record

At intake record:

```text
profile
objective
scope.kind
scope.skillIds
scope.skillPaths
scope.scopeDigest
inventoryArtifactRef
inventoryCount
inventoryClassification
selectedIssueOrRequest
excludedScope
profileAcceptanceCriteria
```

Reject intake when profile, objective, inventory authority, or scope digest is missing or contradictory. Preserve the rejection as a typed `BLOCKED`/`VALIDATION_FAILED` artifact with the next action.
