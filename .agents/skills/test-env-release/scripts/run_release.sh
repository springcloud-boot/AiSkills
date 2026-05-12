#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEFAULT_SECRET_FILE="${HOME}/.codex/memories/test-env-release.env"

if ! command -v python3 >/dev/null 2>&1; then
  echo "[ERROR] python3 is required to run test-env-release" >&2
  exit 1
fi

if [[ -z "${TEST_ENV_RELEASE_SECRET_FILE:-}" ]]; then
  export TEST_ENV_RELEASE_SECRET_FILE="${DEFAULT_SECRET_FILE}"
fi

exec python3 "${SCRIPT_DIR}/release_test_env.py" "$@"
