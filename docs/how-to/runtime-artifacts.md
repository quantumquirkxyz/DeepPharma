# Runtime artifact directories

The following directories contain local workflow evidence produced by review and maintenance tooling:

- `.agents/skills/platform/artifacts/engineering-preflight/`
- `.agents/skills/platform/artifacts/issue-operations/`
- `.agents/skills/platform/artifacts/maintenance/`
- `.agents/skills/platform/artifacts/review-fix-loop/`

They are intentionally kept on disk for local auditability and recovery, and are ignored by Git. They are not canonical skill content, generated projections, or release inputs. Do not add them with `git add -A` and do not commit their contents.

If a workstation needs cleanup, move the directories to an access-controlled temporary location or remove them after confirming that no active review or maintenance workflow needs the evidence. Regenerating them is safe; losing an active workflow's evidence is not. Repository validation checks the tracked change set, so these local artifacts must remain outside commits and releases.
