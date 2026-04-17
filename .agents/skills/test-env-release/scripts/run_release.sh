#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
DEFAULT_SECRET_FILE="${SKILL_DIR}/local/test-env-release.env"

if ! command -v python3 >/dev/null 2>&1; then
  echo "[ERROR] python3 is required to run test-env-release" >&2
  exit 1
fi

if [[ -z "${TEST_ENV_RELEASE_SECRET_FILE:-}" && -f "${DEFAULT_SECRET_FILE}" ]]; then
  export TEST_ENV_RELEASE_SECRET_FILE="${DEFAULT_SECRET_FILE}"
fi

exec python3 "${SCRIPT_DIR}/release_test_env.py" "$@"
