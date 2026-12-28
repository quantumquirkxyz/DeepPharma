# Release-notes agent

- Status: Phase 4 pilot, Ticket #156
- Owner: Project maintainer
- Date: 2026-12-28
- Scope: Human-review-only changelog and evidence draft generation
- Verification: `npm run agents:test`, `npm run agents:lint`,
  `npm run agents:typecheck`, and the agents OpenAPI drift check

The release-notes graph accepts a typed `PullRequestMetadata` value containing
the repository, PR title and description, changed files, linked issue, commits,
checks, status, and trace/correlation IDs. It does not retrieve or infer
metadata. Missing or conflicting metadata is rendered as `REVIEW NEEDED`;
evidence is never invented.

The graph has exactly one registered tool:
`draft_changelog_entry(text) -> draft text`. The tool returns text and has no
filesystem, process, shell, Git, GitHub, commit, branch, pull-request, merge,
release, or write capability. The compiled graph returns only a
copy/paste-ready plain-text draft. Any approved documentation change must be
performed outside the graph by a human.

`POST /api/v1/agents/release-notes` is disabled unless
`RELEASE_NOTES_AGENT_ENABLED` is explicitly set to `true`, `1`, or `yes`.
The flag is evaluated while the FastAPI application is constructed: when unset
or false, the route is not registered and is absent from that application's
OpenAPI schema (and requests receive the normal 404 for an unknown route).
When enabled, the route is registered, returns `text/plain`, preserves the
request's trace/correlation IDs, and remains a proposal boundary rather than a
publishing boundary. The checked OpenAPI artifact is exported from an explicitly
enabled application so it documents the opt-in route.
