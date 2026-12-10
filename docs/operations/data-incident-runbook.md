# Data Incident Runbook

- **Status:** Accepted
- **Owner:** Project maintainer
- **Date:** 2026-12-10
- **Scope:** Local and repository-level data incidents
- **Verification:** Review against DEC-003, DEC-006, and DEC-008; retain a redacted incident record

Use this flow for suspected exposure, corruption, unauthorized access, or
incorrect data handling:

1. Assign an incident identifier and record `traceId` where available.
2. Contain the affected access, process, credential, or environment.
3. Preserve logs, hashes, versions, and relevant evidence.
4. Determine affected data classes, users, environments, and operations.
5. Notify the project maintainer and applicable security or privacy owner.
6. Restore only from a verified copy when recovery is required.
7. Record impact, cause, actions, verification, and follow-up work.

Do not delete evidence to clean up an environment. Do not put affected data,
secrets, or tokens in tickets, logs, commits, or public reports. Follow
[DEC-003](../decisions/DEC-003-data-policy.md) and deny-by-default access from
[DEC-006](../decisions/DEC-006-authorization.md).
