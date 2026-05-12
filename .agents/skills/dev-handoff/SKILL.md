---
name: dev-handoff
description: Produce a compact handoff for continuing ongoing development in a brand-new session after the current conversation gets too long. Use when Codex should summarize the real task state, confirmed execution paths, completed work, pending work, validation evidence, and next actions so a fresh session can continue with less context risk.
---

# Dev Handoff

## Overview

Generate a compact continuation packet from the current development session to a brand-new development session. The goal is to reduce long-context drift, not to perform code review.

## Workflow

### 1. Freeze the current development unit

- Identify the exact requirement, bug, or subtask currently in progress.
- Record repository, branch, workspace, and the current stage of work.
- Separate the active goal from side investigations or already-closed detours.

### 2. Reconstruct only verified execution context

- Trace the actual entrypoint, orchestration layer, storage or side effects, and key downstream dependencies touched so far.
- Keep `已确认`, `待核实`, and `需人工确认` separate.
- Do not promote a guess into a fact just because the previous session discussed it repeatedly.

### 3. Capture current implementation state

- Summarize what has already been changed, what remains unchanged, and what is still pending.
- Include exact files, classes, methods, SQL, commands, URLs, IDs, test data, or deployment targets when known.
- Note whether the workspace has uncommitted changes, partial fixes, or released-but-not-yet-verified state.

### 4. Record evidence and constraints

- Capture the exact commands run, important outputs, logs, returned payloads, and environment assumptions.
- Record user constraints, forbidden approaches, rollout constraints, and anything the new session must not redo blindly.
- Do not write raw secrets, tokens, cookies, or long sensitive payloads into the handoff file unless the user explicitly asked for that.

### 5. Define the fresh-session starting point

- State the immediate next action the new session should take first.
- Call out any verification gaps or branches that must be re-checked before further edits.
- Prefer concrete next steps over general advice.

### 6. Emit the handoff with the standard template

- Use [references/dev-handoff-template.md](references/dev-handoff-template.md).
- Keep the output compact, operational, and continuation-focused.

## Output Rules

- Optimize for continuation, not for review or retrospective narrative.
- Include exact local paths, classes, methods, commands, URLs, and data identifiers when known.
- Separate confirmed facts, assumptions, and unknowns.
- Do not copy long logs or giant SQL blocks when a short evidence summary plus identifiers is enough.
- Explicitly mention skipped tests, missing environments, partial deployments, and manual follow-up needs.
- When asked to write to disk and no path is specified, prefer `./SESSION_CONTINUE.md`.

## Example Triggers

- `用 $dev-handoff 生成给新 session 的续接包`
- `当前上下文太长了，用 dev-handoff 落盘后让我开新会话继续`
- `整理一份继续开发用的 handoff，不是 review`
- `把当前开发状态压缩成新 session 可直接接手的文件`

## References

- Read [references/dev-handoff-template.md](references/dev-handoff-template.md) when formatting the continuation handoff.
