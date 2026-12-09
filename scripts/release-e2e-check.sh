#!/usr/bin/env bash
set -Eeuo pipefail

library_root="${PLAYWRIGHT_RUNTIME_LIBS:-/tmp/opencode/nspr-lib/usr/lib/x86_64-linux-gnu}"
[[ -d "$library_root" ]] || {
  echo "missing browser runtime libraries at $library_root" >&2
  exit 2
}
LD_LIBRARY_PATH="$library_root${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
  WEB_TEST_PORT="${WEB_TEST_PORT:-3102}" \
  bun --cwd apps/web run test:e2e -- "$@"
