#!/usr/bin/env bash
set -Eeuo pipefail

: "${DATABASE_URL:?DATABASE_URL must be set}"
poll_seconds="${WORKER_POLL_SECONDS:-10}"
python_bin="${PYTHON_BIN:-python}"
queue_path="${JOB_QUEUE_PATH:-/var/lib/deeppharma/jobs.sqlite3}"
[[ "$poll_seconds" =~ ^[1-9][0-9]*$ ]] || {
  printf '%s\n' 'WORKER_POLL_SECONDS must be a positive integer.' >&2
  exit 2
}
command -v "$python_bin" >/dev/null 2>&1 || {
  printf 'Configured Python interpreter not found: %s\n' "$python_bin" >&2
  exit 2
}

if [[ "${1:-}" == healthcheck ]]; then
  exec "$python_bin" - "$queue_path" <<'PY'
import sqlite3
import sys
import time
import uuid

from app.job_queue import JobStatus, SQLiteJobStore

path = sys.argv[1]
key = f"infra-healthcheck-{uuid.uuid4()}"
store = SQLiteJobStore(path)
try:
    job = store.enqueue("__infra_healthcheck__", {}, idempotency_key=key, max_attempts=1)
    deadline = time.monotonic() + 12
    while time.monotonic() < deadline:
        current = store.get(job.id)
        if current is not None and current.status is JobStatus.SUCCEEDED:
            if current.attempts < 1:
                raise SystemExit("worker did not claim healthcheck job")
            break
        if current is not None and current.status in {
            JobStatus.FAILED,
            JobStatus.CANCELLED,
        }:
            raise SystemExit(
                f"worker healthcheck did not succeed: {current.status.value}"
            )
        time.sleep(0.25)
    else:
        raise SystemExit("worker did not process healthcheck job")
finally:
    store.close()
    with sqlite3.connect(path) as connection:
        connection.execute("DELETE FROM jobs WHERE idempotency_key = ?", (key,))
        connection.commit()
PY
fi

cleanup() { rm -f /tmp/worker-ready /tmp/worker.pid; }
stop() { exit 0; }
trap cleanup EXIT
trap stop INT TERM

printf '%s\n' "$$" > /tmp/worker.pid

# Readiness is published only after the first database connection succeeds.
"$python_bin" -c 'import os, psycopg; psycopg.connect(os.environ["DATABASE_URL"].replace("postgresql+psycopg://", "postgresql://", 1)).close()'
touch /tmp/worker-ready

# The queue implementation owns leases, retries and cancellation; this process
# only supplies the durable consumer loop and does not duplicate queue logic.
exec "$python_bin" -m app.worker
