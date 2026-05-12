#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
RUNTIME_DIR="${SKILL_DIR}/.runtime"
JRE_ARCHIVE="${RUNTIME_DIR}/jre17.tar.gz"
JRE_EXTRACT_DIR="${RUNTIME_DIR}/jre17"
JENKINS_CLI_JAR="${RUNTIME_DIR}/jenkins-cli.jar"
DEFAULT_SECRET_FILE="${HOME}/.codex/memories/test-env-release.env"

mkdir -p "${RUNTIME_DIR}"

if [[ -z "${TEST_ENV_RELEASE_SECRET_FILE:-}" ]]; then
  export TEST_ENV_RELEASE_SECRET_FILE="${DEFAULT_SECRET_FILE}"
fi

if [[ -n "${TEST_ENV_RELEASE_SECRET_FILE:-}" && -f "${TEST_ENV_RELEASE_SECRET_FILE}" ]]; then
  # shellcheck disable=SC1090
  source "${TEST_ENV_RELEASE_SECRET_FILE}"
fi

if [[ ! -x "${JRE_EXTRACT_DIR}/bin/java" ]]; then
  echo "[INFO] Downloading portable Java 17 into ${JRE_EXTRACT_DIR}"
  curl -fL "https://api.adoptium.net/v3/binary/latest/17/ga/linux/x64/jre/hotspot/normal/eclipse" -o "${JRE_ARCHIVE}"
  rm -rf "${JRE_EXTRACT_DIR}"
  mkdir -p "${JRE_EXTRACT_DIR}"
  tar -xf "${JRE_ARCHIVE}" -C "${RUNTIME_DIR}"
  extracted_dir="$(find "${RUNTIME_DIR}" -maxdepth 1 -type d -name 'jdk-17*' | head -n 1)"
  if [[ -z "${extracted_dir}" ]]; then
    echo "[ERROR] Failed to locate extracted Java 17 runtime" >&2
    exit 1
  fi
  rm -rf "${JRE_EXTRACT_DIR}"
  mv "${extracted_dir}" "${JRE_EXTRACT_DIR}"
fi

if [[ -n "${TEST_ENV_JENKINS_URL:-}" && ! -f "${JENKINS_CLI_JAR}" ]]; then
  echo "[INFO] Downloading jenkins-cli.jar into ${JENKINS_CLI_JAR}"
  curl_args=(-fsSL "${TEST_ENV_JENKINS_URL%/}/jnlpJars/jenkins-cli.jar" -o "${JENKINS_CLI_JAR}")
  if [[ "${TEST_ENV_RELEASE_USE_PROXY:-}" != "1" ]]; then
    curl_args=(--noproxy "*" "${curl_args[@]}")
  fi
  if [[ -n "${TEST_ENV_JENKINS_USER:-}" ]]; then
    if [[ -n "${TEST_ENV_JENKINS_TOKEN:-}" ]]; then
      curl_args=(-u "${TEST_ENV_JENKINS_USER}:${TEST_ENV_JENKINS_TOKEN}" "${curl_args[@]}")
    elif [[ -n "${TEST_ENV_JENKINS_PASSWORD:-}" ]]; then
      curl_args=(-u "${TEST_ENV_JENKINS_USER}:${TEST_ENV_JENKINS_PASSWORD}" "${curl_args[@]}")
    fi
  fi
  curl "${curl_args[@]}"
fi

echo "[INFO] Optional runtime is ready"
echo "[INFO] Java: ${JRE_EXTRACT_DIR}/bin/java"
if [[ -f "${JENKINS_CLI_JAR}" ]]; then
  echo "[INFO] Jenkins CLI: ${JENKINS_CLI_JAR}"
else
  echo "[INFO] Jenkins CLI was not downloaded because TEST_ENV_JENKINS_URL is not configured"
fi
