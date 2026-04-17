---
name: project-rules-bootstrap
description: Initialize or reorganize a repository into a thin root AGENTS.md plus routed docs structure under docs/agent, docs/project, and docs/workitems. Use when the user wants to reduce root-level clutter, split stable global rules from project-specific rules, migrate scattered markdown files into topic folders, and keep future AI guidance reusable across projects.
---

# Project Rules Bootstrap

## Overview

Use this skill when a repository's AI-facing docs have become scattered, root-level markdown files are piling up, or the user wants one reusable pattern for:

- a thin root `AGENTS.md`
- routed guidance under `docs/agent/`
- project handover docs under `docs/project/`
- topic-specific records under `docs/workitems/`

This skill is for repository initialization and reorganization. It is not a generic documentation pass.

Treat this as a two-phase operation:

1. inspect and propose
2. apply only after explicit confirmation

## Workflow

### 1. Inspect the real current state

- Read the current root `AGENTS.md`, `README.md`, and any AI-facing docs already present.
- Run `scripts/list_root_markdown.sh <repo-root>` when the repository has multiple root-level markdown files.
- Inventory root-level markdown files before deciding what to move.
- Separate files into:
  - stable global or routing rules
  - project-specific operating guides
  - review or issue-repair guides
  - topic-specific requirement, change, and troubleshooting records
- Do not infer file intent from filename alone; read enough content to confirm the role.

### 2. Produce a migration plan before any write

- Before changing files, output a concrete migration plan that includes:
  - root markdown inventory
  - files that will stay in root
  - files that will move and their target paths
  - files that will be newly created
  - unresolved ambiguities or files left in place as `待核实`
- Use a clear old-path -> new-path mapping for every move or rename.
- If the repository already has a strong structure that differs from the default layout, call that out before applying any template.
- Do not move, rewrite, delete, or overwrite files until the user explicitly confirms the plan.

### 3. Apply the target layout only after confirmation

- Read [references/target-layout.md](references/target-layout.md).
- Run `scripts/init_layout.sh <repo-root>` after confirmation to create the base folder structure and any missing placeholder files without overwriting existing files.
- The default target is:
  - root `AGENTS.md` stays thin
  - `docs/agent/` stores routed rules and prompts
  - `docs/project/` stores project handover and system overview docs
  - `docs/workitems/<topic>/` stores topic records with `CURRENT.md`
- Keep root-level markdown limited to repository entry files unless the user explicitly wants otherwise.

### 4. Thin the root AGENTS

- Read [references/root-agents-template.md](references/root-agents-template.md).
- Keep only:
  - default loading order
  - global hard constraints that should always be in context for this repo
  - root/document placement rules
- Move implementation workflow, Git, validation, and other scenario-specific detail into routed docs under `docs/agent/`.
- If the repository already has project-specific hard constraints, preserve them in root `AGENTS.md` instead of blindly replacing the file.
- Prefer editing and preserving existing content over replacing the whole file with a generic version.

### 5. Create or update routed docs with templates

- Read the matching template before creating or rewriting each routed doc:
  - [references/project-agent-guide-template.md](references/project-agent-guide-template.md)
  - [references/code-change-guide-template.md](references/code-change-guide-template.md)
  - [references/result-guide-template.md](references/result-guide-template.md)
  - [references/issue-repair-guide-template.md](references/issue-repair-guide-template.md)
  - [references/workitems-readme-template.md](references/workitems-readme-template.md)
- Create or update `docs/agent/PROJECT_AGENT_GUIDE.md` as the routing entry.
- Create or update `docs/agent/CODE_CHANGE_GUIDE.md` when code-change workflow, validation, Git, or document-archiving rules exist.
- Create or update `docs/agent/RESULT_GUIDE.md` when the repo needs strict evidence rules for reviews or deterministic conclusions.
- Create or update `docs/agent/ISSUE_REPAIR_GUIDE.md` when the repo frequently has black-box debugging, environment mismatch, or API-diff tasks.
- Create or update `docs/workitems/README.md` as the topic index.

### 6. Migrate topic docs by meaning, not filename

- Move requirement plans, change guides, issue-repair notes, and troubleshooting writeups into `docs/workitems/<topic>/`.
- Default the current effective version to `CURRENT.md`.
- If multiple files belong to the same topic, keep them together and use descriptive names such as:
  - `CURRENT.md`
  - `api-plan.md`
  - `message-plan.md`
  - `verify.md`
  - `history/YYYY-MM-DD-*.md`
- Prefer moving files over copying-and-rewriting them when the original file should no longer stay in root.
- Update links after moving files.
- Do not remove the original path until you have updated inbound references or intentionally decided to leave a compatibility stub.

### 7. Validate the reorganization

- Confirm root-level markdown is now limited to entry files unless the user requested otherwise.
- Search for stale references to old paths and update them.
- Re-scan markdown files after the move to confirm the old paths are gone or intentionally preserved.
- Run `git status --short`.
- In the final output, state:
  - what moved
  - what stayed in root and why
  - what still needs manual confirmation

## Output Rules

- Do not perform writes before the migration plan is shown and explicitly confirmed.
- Do not claim the repository uses a route or structure that you did not actually create or verify.
- Do not overwrite unrelated docs just to fit the template.
- Prefer preserving project-specific constraints over forcing a generic layout.
- If a file's ownership or role is ambiguous, mark it `待核实` and leave it in place until clarified.

## Example Triggers

- `Use $project-rules-bootstrap to reorganize this repo's AI docs`
- `把当前仓库的 AGENTS 和需求文档按可复用结构整理`
- `初始化这个项目的 docs/agent 和 docs/workitems 结构`
- `把根目录 AI 约束和专题文档收干净`

## References

- Read [references/target-layout.md](references/target-layout.md) before creating folders or moving files.
- Read [references/root-agents-template.md](references/root-agents-template.md) before rewriting the root `AGENTS.md`.
- Read [references/project-agent-guide-template.md](references/project-agent-guide-template.md) before creating `docs/agent/PROJECT_AGENT_GUIDE.md`.
- Read [references/code-change-guide-template.md](references/code-change-guide-template.md) before creating `docs/agent/CODE_CHANGE_GUIDE.md`.
- Read [references/result-guide-template.md](references/result-guide-template.md) before creating `docs/agent/RESULT_GUIDE.md`.
- Read [references/issue-repair-guide-template.md](references/issue-repair-guide-template.md) before creating `docs/agent/ISSUE_REPAIR_GUIDE.md`.
- Read [references/workitems-readme-template.md](references/workitems-readme-template.md) before creating `docs/workitems/README.md`.
