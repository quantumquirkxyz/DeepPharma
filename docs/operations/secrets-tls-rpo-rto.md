# Secrets, TLS, RPO and RTO

## Secrets

- `.env` is local-only and ignored; `.env.example` contains placeholders only.
- Production secrets must come from an approved secret manager or orchestrator secret store.
- `POSTGRES_PASSWORD` and `SECRET_KEY` must be generated per environment, rotated under an approved change, and never passed as build arguments.
- Logs, CI output, Compose config artifacts, and backup filenames must not contain secret values.

## TLS

TLS terminates at the production reverse proxy or load balancer. The proxy owns certificates, private keys, renewal, HSTS and HTTP-to-HTTPS redirects. The Compose stack binds to loopback by default and does not ship certificates. If end-to-end TLS is required, use a separately reviewed network policy and mounted secret files; never commit PEM material.

## Recovery objectives

These are initial operating targets, not a guarantee:

| Environment | RPO | RTO | Backup policy |
| --- | --- | --- | --- |
| Local/dev | 24 hours | 4 hours | On-demand, disposable |
| Production baseline | 1 hour | 4 hours | Hourly encrypted dumps, daily retention verification |

The service owner must approve stricter values. A backup is valid only after `scripts/backup-restore-smoke.sh` or an equivalent isolated restore succeeds. Keep checksums, source version, schema revision, operator, timestamp and restore result as evidence. Restore tests must use an isolated database and must never overwrite production.
