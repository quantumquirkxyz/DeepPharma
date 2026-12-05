#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

required=(Dockerfile.api Dockerfile.web docker-compose.yml .env.example scripts/backup-postgres.sh scripts/restore-postgres.sh scripts/backup-restore-smoke.sh scripts/infra-worker.sh)
for path in "${required[@]}"; do
  [[ -f "$path" ]] || { printf 'Missing required infrastructure file: %s\n' "$path" >&2; exit 1; }
done

shell_scripts=(scripts/backup-postgres.sh scripts/restore-postgres.sh scripts/backup-restore-smoke.sh scripts/infra-worker.sh scripts/validate-infrastructure.sh)
if command -v shellcheck >/dev/null 2>&1; then
  shellcheck "${shell_scripts[@]}"
else
  printf '%s\n' 'shellcheck not installed; skipped shell lint' >&2
fi

if command -v docker >/dev/null 2>&1; then
  POSTGRES_DB="${POSTGRES_DB:-deeppharma}"
  POSTGRES_USER="${POSTGRES_USER:-deeppharma}"
  POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-validation-only-password}"
  SECRET_KEY="${SECRET_KEY:-validation-only-secret-key}"
  FORWARDED_ALLOW_IPS="${FORWARDED_ALLOW_IPS:-127.0.0.1}"
  export POSTGRES_DB POSTGRES_USER POSTGRES_PASSWORD SECRET_KEY FORWARDED_ALLOW_IPS
  docker compose config --quiet
else
  printf '%s\n' 'docker not installed; skipped compose config validation' >&2
fi

# Reject credentials, private keys, and non-placeholder secret assignments in infra files.
if rg --no-ignore -n -P --glob 'Dockerfile*' --glob 'docker-compose*.yml' --glob '.env.example' --glob '.github/workflows/*.yml' --glob 'scripts/*' \
  'BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY|(?i)(?:password|secret[_-]?key)\s*(?:=|:\s+)(?!["\x27]?\$\{)(?!(?:CHANGE_ME|validation-only|ci-only))[^[:space:]]+' .; then
  printf '%s\n' 'Potential secret found in infrastructure files.' >&2
  exit 1
fi

git diff --check
printf '%s\n' 'Infrastructure validation passed.'
