#!/usr/bin/env bash
set -euo pipefail

repo_root="${1:-.}"

mkdir -p \
  "$repo_root/docs/agent/prompts" \
  "$repo_root/doc/requirements"

ensure_file() {
  local path="$1"
  local title="$2"
  if [ -e "$path" ]; then
    printf 'exists  %s\n' "$path"
    return 0
  fi
  mkdir -p "$(dirname "$path")"
  printf '# %s\n' "$title" > "$path"
  printf 'created %s\n' "$path"
}

ensure_file "$repo_root/AGENTS.md" "AGENTS.md"
ensure_file "$repo_root/docs/agent/CODING_RULES.md" "编码约束"
ensure_file "$repo_root/docs/agent/PROJECT_AGENT_GUIDE.md" "PROJECT_AGENT_GUIDE.md"
ensure_file "$repo_root/docs/agent/CODE_CHANGE_GUIDE.md" "CODE_CHANGE_GUIDE.md"
ensure_file "$repo_root/docs/agent/RESULT_GUIDE.md" "RESULT_GUIDE.md"
ensure_file "$repo_root/docs/agent/ISSUE_REPAIR_GUIDE.md" "ISSUE_REPAIR_GUIDE.md"
ensure_file "$repo_root/doc/requirements/INDEX.md" "Requirements Index"
