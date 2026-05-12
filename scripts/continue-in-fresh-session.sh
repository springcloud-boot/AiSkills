#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPT_REPO="$(cd "$SCRIPT_DIR/.." && pwd)"

usage() {
  cat <<'EOF'
Usage: scripts/continue-in-fresh-session.sh [options]

Generate a development handoff from an existing Codex session, then open a brand-new Codex
session that reads the handoff and continues the work.

By default, the handoff bundle is stored under the source session working directory:
  <source-cwd>/
    - SESSION_CONTINUE.md
    - START_FRESH_SESSION.sh

Options:
  --session <id|last>     Source Codex session to summarize. Default: last
  --self                  Resolve the current Codex thread from this exact tool invocation
  --handoff <path>        Handoff file path. Relative paths are resolved under the source session cwd.
                          Default: SESSION_CONTINUE.md
  --skill <name>          Skill trigger used for handoff generation. Default: dev-handoff
  --workdir <dir>         Workspace to run in. Default: source session cwd
  --handoff-only          Only generate the handoff file; do not open a new session
  --resolve-only          Only print the resolved source session/thread id, then exit
  --nonce <value>         Correlation token used with --self for reliable thread resolution
  --resume-prompt <text>  Extra instructions appended to the handoff-generation prompt
  --new-prompt <text>     Extra instructions appended to the fresh-session prompt
  -h, --help              Show this help

Examples:
  scripts/continue-in-fresh-session.sh
  scripts/continue-in-fresh-session.sh --self --nonce switch_20260424_1030
  scripts/continue-in-fresh-session.sh --handoff docs/SESSION_CONTINUE.md
  scripts/continue-in-fresh-session.sh --session 123e4567-e89b-12d3-a456-426614174000
  scripts/continue-in-fresh-session.sh --handoff-only
EOF
}

session_selector="last"
handoff_path="SESSION_CONTINUE.md"
skill_name="dev-handoff"
workdir=""
resolve_cwd_hint=""
handoff_only=0
resolve_only=0
resolve_self=0
nonce=""
workdir_explicit=0
resume_prompt_extra=""
new_prompt_extra=""
launcher_name="START_FRESH_SESSION.sh"
launcher_abs=""
skill_prompt_block=""

resolve_session_file() {
  local sessions_root file candidate meta_line meta_cwd

  sessions_root="${CODEX_HOME:-$HOME/.codex}/sessions"
  if [[ ! -d "$sessions_root" ]]; then
    echo "Codex sessions directory not found: $sessions_root" >&2
    exit 1
  fi

  if [[ "$session_selector" == "last" ]]; then
    file=""
    while IFS= read -r candidate; do
      if [[ -n "$resolve_cwd_hint" ]]; then
        meta_line="$(sed -n '1p' "$candidate")"
        meta_cwd="$(printf '%s\n' "$meta_line" | sed -n 's/.*"cwd":"\([^"]*\)".*/\1/p')"
        if [[ "$meta_cwd" != "$resolve_cwd_hint" ]]; then
          continue
        fi
      fi
      file="$candidate"
    done < <(find "$sessions_root" -type f -name '*.jsonl' | sort)

    if [[ -z "$file" ]]; then
      if [[ -n "$resolve_cwd_hint" ]]; then
        echo "No Codex session files found under $sessions_root for cwd: $resolve_cwd_hint" >&2
      else
        echo "No Codex session files found under $sessions_root" >&2
      fi
      exit 1
    fi
    printf '%s\n' "$file"
    return 0
  fi

  while IFS= read -r file; do
    if command -v rg >/dev/null 2>&1; then
      if sed -n '1p' "$file" | rg -q --fixed-strings "\"id\":\"$session_selector\""; then
        printf '%s\n' "$file"
        return 0
      fi
    else
      if sed -n '1p' "$file" | grep -Fq -- "\"id\":\"$session_selector\""; then
        printf '%s\n' "$file"
        return 0
      fi
    fi
  done < <(find "$sessions_root" -type f -name '*.jsonl' | sort)

  echo "Could not find Codex session file for session id: $session_selector" >&2
  exit 1
}

extract_session_meta() {
  local session_file meta_line meta_id meta_cwd

  session_file="$1"
  meta_line="$(sed -n '1p' "$session_file")"
  meta_id="$(printf '%s\n' "$meta_line" | sed -n 's/.*"id":"\([^"]*\)".*/\1/p')"
  meta_cwd="$(printf '%s\n' "$meta_line" | sed -n 's/.*"cwd":"\([^"]*\)".*/\1/p')"

  if [[ -z "$meta_id" || -z "$meta_cwd" ]]; then
    echo "Failed to parse session metadata from $session_file" >&2
    exit 1
  fi

  printf '%s\n%s\n' "$meta_id" "$meta_cwd"
}

write_launcher_script() {
  local target workdir_for_launcher handoff_for_launcher

  target="$1"
  workdir_for_launcher="$2"
  handoff_for_launcher="$3"

  cat >"$target" <<EOF
#!/usr/bin/env bash
set -euo pipefail

WORKDIR=$(printf '%q' "$workdir_for_launcher")

PROMPT=\$(cat <<'PROMPT_EOF'
读取 \`$handoff_for_launcher\`。你是一个全新的开发会话，旧会话上下文不可见。
要求：
1. 先基于 handoff 总结当前目标、已完成、未完成、下一步。
2. 只把 handoff 中标记为 \`已确认\` 的内容当事实；其余内容要继续核实。
3. 先从 handoff 指向的真实文件、命令和链路恢复上下文，再继续当前任务。
4. 不要默认复用旧会话的推断；对待核实项先补证据。
$new_prompt_extra
PROMPT_EOF
)

exec codex -C "\$WORKDIR" "\$PROMPT"
EOF
  chmod +x "$target"
}

print_bundle_summary() {
  local source_session handoff_file launcher_file

  source_session="$1"
  handoff_file="$2"
  launcher_file="$3"

  printf 'Source session: %s\n' "$source_session"
  printf 'Handoff bundle: %s\n' "$(dirname "$handoff_file")"
  printf 'Handoff file: %s\n' "$handoff_file"
  printf 'Launcher script: %s\n' "$launcher_file"
}

resolve_skill_dir() {
  local project_skill_dir script_repo_skill_dir global_skill_dir

  project_skill_dir="$workdir/.agents/skills/$skill_name"
  script_repo_skill_dir="$SCRIPT_REPO/.agents/skills/$skill_name"
  global_skill_dir="${CODEX_HOME:-$HOME/.codex}/skills/$skill_name"

  if [[ -f "$project_skill_dir/SKILL.md" ]]; then
    printf '%s\n' "$project_skill_dir"
    return 0
  fi

  if [[ -f "$script_repo_skill_dir/SKILL.md" ]]; then
    printf '%s\n' "$script_repo_skill_dir"
    return 0
  fi

  if [[ -f "$global_skill_dir/SKILL.md" ]]; then
    printf '%s\n' "$global_skill_dir"
    return 0
  fi

  echo "Skill not found: $skill_name" >&2
  echo "Checked project skill path: $project_skill_dir/SKILL.md" >&2
  echo "Checked script repo skill path: $script_repo_skill_dir/SKILL.md" >&2
  echo "Checked global skill path: $global_skill_dir/SKILL.md" >&2
  exit 1
}

build_skill_prompt_block() {
  local skill_dir skill_md template_md

  skill_dir="$1"
  skill_md="$skill_dir/SKILL.md"
  template_md="$skill_dir/references/dev-handoff-template.md"

  if [[ ! -f "$skill_md" ]]; then
    echo "Skill file not found: $skill_md" >&2
    exit 1
  fi

  {
    printf '%s\n' "请直接遵循以下 handoff 规则执行，不要依赖当前会话是否已注册名为 \`$skill_name\` 的 skill。"
    printf '\n%s\n' "## Handoff Skill"
    cat "$skill_md"
    if [[ -f "$template_md" ]]; then
      printf '\n%s\n' "## Handoff Template"
      cat "$template_md"
    fi
  }
}

resolve_self_thread() {
  local log_file line thread_id

  log_file="${CODEX_HOME:-$HOME/.codex}/log/codex-tui.log"
  if [[ ! -f "$log_file" ]]; then
    echo "Cannot resolve current Codex thread: log file not found at $log_file" >&2
    exit 1
  fi

  if [[ -n "$nonce" ]]; then
    if command -v rg >/dev/null 2>&1; then
      line="$(
        rg -a -n --fixed-strings "continue-in-fresh-session.sh" "$log_file" \
          | rg -a --fixed-strings "$nonce" \
          | tail -n 1
      )"
    else
      line="$(
        grep -aFn -- "continue-in-fresh-session.sh" "$log_file" \
          | grep -aF -- "$nonce" \
          | tail -n 1
      )"
    fi
  else
    if command -v rg >/dev/null 2>&1; then
      line="$(
        rg -a -n --fixed-strings "continue-in-fresh-session.sh" "$log_file" \
          | rg -a --fixed-strings "ToolCall: exec_command" \
          | tail -n 1
      )"
    else
      line="$(
        grep -aFn -- "continue-in-fresh-session.sh" "$log_file" \
          | grep -aF -- "ToolCall: exec_command" \
          | tail -n 1
      )"
    fi
  fi

  thread_id="$(printf '%s\n' "$line" | sed -n 's/.*thread_id=\([0-9a-f-]\{36\}\).*/\1/p' | tail -n 1)"
  if [[ -z "$thread_id" ]]; then
    echo "Failed to resolve current Codex thread from $log_file" >&2
    if [[ -n "$nonce" ]]; then
      echo "Tried to match nonce: $nonce" >&2
    fi
    echo "Pass --session <thread-id> explicitly, or rerun from Codex with --self --nonce <unique>." >&2
    exit 1
  fi

  printf '%s\n' "$thread_id"
}

try_resolve_self_thread() {
  local log_file line thread_id

  log_file="${CODEX_HOME:-$HOME/.codex}/log/codex-tui.log"
  if [[ ! -f "$log_file" ]]; then
    return 1
  fi

  if [[ -n "$nonce" ]]; then
    if command -v rg >/dev/null 2>&1; then
      line="$(
        rg -a -n --fixed-strings "continue-in-fresh-session.sh" "$log_file" \
          | rg -a --fixed-strings "$nonce" \
          | tail -n 1
      )"
    else
      line="$(
        grep -aFn -- "continue-in-fresh-session.sh" "$log_file" \
          | grep -aF -- "$nonce" \
          | tail -n 1
      )"
    fi
  else
    if command -v rg >/dev/null 2>&1; then
      line="$(
        rg -a -n --fixed-strings "continue-in-fresh-session.sh" "$log_file" \
          | rg -a --fixed-strings "ToolCall: exec_command" \
          | tail -n 1
      )"
    else
      line="$(
        grep -aFn -- "continue-in-fresh-session.sh" "$log_file" \
          | grep -aF -- "ToolCall: exec_command" \
          | tail -n 1
      )"
    fi
  fi

  thread_id="$(printf '%s\n' "$line" | sed -n 's/.*thread_id=\([0-9a-f-]\{36\}\).*/\1/p' | tail -n 1)"
  if [[ -z "$thread_id" ]]; then
    return 1
  fi

  printf '%s\n' "$thread_id"
}

while (($# > 0)); do
  case "$1" in
    --session)
      session_selector="${2:?missing value for --session}"
      shift 2
      ;;
    --self)
      resolve_self=1
      shift
      ;;
    --handoff)
      handoff_path="${2:?missing value for --handoff}"
      shift 2
      ;;
    --skill)
      skill_name="${2:?missing value for --skill}"
      shift 2
      ;;
    --workdir)
      workdir="${2:?missing value for --workdir}"
      workdir_explicit=1
      shift 2
      ;;
    --handoff-only)
      handoff_only=1
      shift
      ;;
    --resolve-only)
      resolve_only=1
      shift
      ;;
    --nonce)
      nonce="${2:?missing value for --nonce}"
      shift 2
      ;;
    --resume-prompt)
      resume_prompt_extra="${2:?missing value for --resume-prompt}"
      shift 2
      ;;
    --new-prompt)
      new_prompt_extra="${2:?missing value for --new-prompt}"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

if ! command -v codex >/dev/null 2>&1; then
  echo "codex command not found in PATH" >&2
  exit 1
fi

if (( workdir_explicit == 1 )); then
  resolve_cwd_hint="$(cd "$workdir" && pwd)"
else
  resolve_cwd_hint="$(pwd -P)"
fi

if (( resolve_self == 1 )); then
  session_selector="$(resolve_self_thread)"
elif [[ "$session_selector" == "last" ]]; then
  if session_auto="$(try_resolve_self_thread)"; then
    session_selector="$session_auto"
  fi
fi

if (( resolve_only == 1 )); then
  if [[ "$session_selector" == "last" ]]; then
    session_file="$(resolve_session_file)"
    mapfile -t session_meta < <(extract_session_meta "$session_file")
    session_selector="${session_meta[0]}"
  fi
  printf '%s\n' "$session_selector"
  exit 0
fi

session_file="$(resolve_session_file)"
mapfile -t session_meta < <(extract_session_meta "$session_file")
session_selector="${session_meta[0]}"

if (( workdir_explicit == 0 )); then
  workdir="${session_meta[1]}"
fi

workdir="$(cd "$workdir" && pwd)"
skill_dir="$(resolve_skill_dir)"
skill_prompt_block="$(build_skill_prompt_block "$skill_dir")"

if [[ "$handoff_path" = /* ]]; then
  handoff_abs="$handoff_path"
else
  handoff_abs="$workdir/$handoff_path"
fi
launcher_abs="$(dirname "$handoff_abs")/$launcher_name"

mkdir -p "$(dirname "$handoff_abs")"
mkdir -p "$(dirname "$launcher_abs")"
cd "$workdir"

resume_prompt=$(
  cat <<EOF
为当前未完成开发生成续接交接包，并落盘到 \`${handoff_abs}\`。
要求：
1. 这是给全新开发 session 继续推进工作用，不是 review。
2. 只保留高信号上下文：当前目标、已确认链路、已完成工作、未完成事项、下一步、验证证据、风险、用户约束。
3. 严格区分 \`已确认\`、\`待核实\`、\`需人工确认\`。
4. 引用真实文件路径、类名、方法名、命令、URL、订单号等；不要贴长日志。
5. 不要把明文密钥、token、cookie 直接写入 handoff 文件；如果后续需要，标记为需人工重新提供或注明来源。
6. 最终回复只需简短说明 \`${handoff_abs}\` 是否已写入。
${resume_prompt_extra}

${skill_prompt_block}
EOF
)

codex exec resume "$session_selector" --full-auto "$resume_prompt"

if [[ ! -f "$handoff_abs" ]]; then
  echo "Expected handoff file was not created: $handoff_abs" >&2
  exit 1
fi

if (( handoff_only == 1 )); then
  write_launcher_script "$launcher_abs" "$workdir" "$handoff_abs"
  print_bundle_summary "$session_selector" "$handoff_abs" "$launcher_abs"
  exit 0
fi

write_launcher_script "$launcher_abs" "$workdir" "$handoff_abs"
print_bundle_summary "$session_selector" "$handoff_abs" "$launcher_abs"
exec "$launcher_abs"
