# Backup and Recovery

**Status:** Accepted design; environment parameters pending.

## Requirements

- database and ML artifact backup;
- encryption and access control;
- documented retention;
- tested restoration;
- record of date, version, operator, and result;
- separation between synthetic and institutional data.

## Minimum Evidence

1. create a backup;
2. restore in an isolated environment;
3. run compatible migrations;
4. verify health checks and expected data;
5. record the result and limitations.

RPO/RTO values will be determined per environment and will not be assumed
during the academic phase.
