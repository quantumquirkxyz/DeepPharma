# Release workflow

- Status: Current release boundary
- Date: 2026-12-28
- Owner: Project maintainer
- Scope: Container publication, version identity, provenance, and changelog review
- Verification: GitHub Actions workflow checks and GitHub API repository settings

## Registry target and permissions

`.github/workflows/release.yml` publishes three images to GitHub Container
Registry:

```text
ghcr.io/quantumquirkxyz/deeppharma-api
ghcr.io/quantumquirkxyz/deeppharma-agents
ghcr.io/quantumquirkxyz/deeppharma-web
```

The repository is public, Actions are enabled, and the workflow explicitly
requests `packages: write` for its publish job. It authenticates with the
repository-scoped `GITHUB_TOKEN`; no long-lived registry secret is required.
The first push creates the package if it does not already exist. Package
visibility and retention remain GitHub package settings and must be checked
after the first publication; this workflow does not silently claim a package
is public.

Each image includes a version/ref tag, a short immutable `sha-...` tag, OCI
revision/source labels, BuildKit provenance, and an SBOM. The workflow runs
publication only for pushes to `main` or `v*` tags. Pull requests never publish
images.

## Version identity

`VERSION` remains the repository's **Quirk Skills bundle version**, currently
`4.8.0`. It is not the engagement boundary represented by
`v2.0.0-refactor-complete`, and neither scheme is rewritten by this workflow.

- A push to `main` tags images with the current `VERSION`, `main`, and the
  commit SHA.
- A `v*` tag tags images with the exact Git tag and the commit SHA.

Maintainers must approve a version bump to `VERSION` in a normal reviewed PR
before that version is used for a release image. This avoids silently
conflating bundle numbering with engagement or container publication history.

## #156 release-notes integration

On every release-related pull request, the workflow starts the existing
`apps/agents` service locally with `RELEASE_NOTES_AGENT_ENABLED=true` and calls
its `POST /api/v1/agents/release-notes` endpoint. The request is built from
typed GitHub PR metadata: title, description, changed files, conventional
commit subjects, linked issue, checks, and trace/correlation identifiers.

The returned plain-text draft is posted as a PR comment. The comment is
explicitly marked `READY FOR HUMAN REVIEW` or `REVIEW NEEDED`. A maintainer
reviews the source PR, checks the generated claims, and manually edits
`VERSION` and `CHANGELOG.md` in a separate reviewed commit or release PR.
That is the approval boundary. The workflow does not approve the PR, write
either file, create a release, or publish a changelog.

This preserves #156's guarantee: its sole tool returns text and has no
filesystem, Git, GitHub, or release-management capability.

## Branch protection decision

The publication job is intentionally **not** a required branch-protection
context. It runs only after pushes to `main` or version tags, not on every PR;
making it required would create a PR gate that cannot run for the event that
needs to satisfy it. The existing 12 PR contexts remain the blocking quality
boundary. Release publication failures are visible workflow failures requiring
maintainer remediation, not a reason to bypass PR protection.
