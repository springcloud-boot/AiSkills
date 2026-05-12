---
name: project-rules-bootstrap
description: Generate evidence-based repository coding constraints by scanning the current codebase first, then planning and only after confirmation writing a thin root AGENTS.md plus docs/agent/*.md. Use when the user says things like "用这个 skills 生成当前项目编码约束并落盘" and wants code-backed guidance instead of guesses.
---

# Project Rules Bootstrap

## Overview

Use this skill when the user wants one reusable pattern for:

- evidence-based repository coding constraints
- a thin root `AGENTS.md`
- a dedicated `docs/agent/CODING_RULES.md` that carries the anti-hallucination and evidence rules
- a baseline engineering behavior section adapted from lightweight coding-agent principles: understand first, keep it simple, make precise edits, and validate against the goal
- a default implementation rule that keeps requirement delivery separate from refactoring unless the user explicitly asks for refactoring
- routed guidance under `docs/agent/`
- a stable requirement documentation structure under `doc/requirements/`

This skill is for generating or refreshing repository coding constraints. It is not a generic documentation pass.

Treat this as a two-phase operation:

1. inspect and propose
2. apply only after explicit confirmation

## Workflow

### 1. Inspect the real current state

- Read the current root `AGENTS.md`, `README.md`, and any AI-facing docs already present.
- Run `scripts/list_root_markdown.sh <repo-root>` when the repository has multiple root-level markdown files.
- Run `scripts/scan_repo_basics.sh <repo-root>` before drafting any repository-specific constraint.
- Read [references/evidence-scan-checklist.md](references/evidence-scan-checklist.md).
- Inventory root-level markdown files before deciding what to keep or rewrite.
- Use the scan output to inspect not only build files and startup candidates, but also source roots, runtime config, RPC/MQ/scheduler candidates, persistence and migration clues, framework wiring clues, and CI/container/deploy files.
- For Spring / Dubbo / DI-based repositories, inspect dependency injection conventions such as `@Autowired`, `@Resource`, constructor injection, `@Reference`, and `@DubboReference` before drafting code-change constraints.
- Treat the scan output as candidate evidence only; before writing a repository-specific conclusion, open the returned code or config files and confirm the implementation from code.
- Do not infer repository facts from filename alone; use code, config, and scan results as evidence.

### 2. Produce a migration plan before any write

- Before changing files, output a concrete migration plan that includes:
  - root markdown inventory
  - evidence summary from code scan
  - major runtime, integration, persistence, and deploy clues found during the scan
  - files that will stay in root
  - files that will be updated in place
  - files that will be newly created
  - whether `doc/requirements/INDEX.md` and requirement archive rules will be introduced or preserved
  - unresolved ambiguities or repository facts left as `待核实`
- Do not move, rewrite, delete, or overwrite files until the user explicitly confirms the plan.
- This skill only manages:
  - `AGENTS.md`
  - `docs/agent/CODING_RULES.md`
  - `docs/agent/PROJECT_AGENT_GUIDE.md`
  - `docs/agent/CODE_CHANGE_GUIDE.md`
  - `docs/agent/RESULT_GUIDE.md`
  - `docs/agent/ISSUE_REPAIR_GUIDE.md`
  - `doc/requirements/INDEX.md` when requirement archival rules are introduced
- Do not expand into `docs/project/` or `docs/workitems/` unless the user explicitly asks.

### 3. Apply the target layout only after confirmation

- Read [references/target-layout.md](references/target-layout.md).
- Run `scripts/init_layout.sh <repo-root>` after confirmation to create the base folder structure and any missing placeholder files without overwriting existing files.
- The default target is:
  - root `AGENTS.md` stays thin
  - `docs/agent/` stores routed rules and prompts
  - `doc/requirements/` stores requirement bundles and their index
  - repository-specific constraints are written only when backed by current code evidence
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
- Prefer putting anti-hallucination, evidence-threshold, and no-naming-inference rules into `docs/agent/CODING_RULES.md`, then let root `AGENTS.md` route to it.
- When the repository does not already have a stricter rule, add an always-on default that feature implementation must not expand into opportunistic refactoring; refactor ideas may be reported separately after delivery.
- Keep repository facts out of root `AGENTS.md` unless they are always-on hard constraints.

### 5. Create or update routed docs with templates

- Read the matching template before creating or rewriting each routed doc:
  - [references/baseline-engineering-principles.md](references/baseline-engineering-principles.md)
  - [references/coding-constraints-template.md](references/coding-constraints-template.md)
  - [references/project-agent-guide-template.md](references/project-agent-guide-template.md)
  - [references/code-change-guide-template.md](references/code-change-guide-template.md)
  - [references/result-guide-template.md](references/result-guide-template.md)
  - [references/issue-repair-guide-template.md](references/issue-repair-guide-template.md)
- Create or update `docs/agent/CODING_RULES.md` as the main always-on constraints document.
- Create or update `docs/agent/PROJECT_AGENT_GUIDE.md` as the routing entry.
- Create or update `docs/agent/CODE_CHANGE_GUIDE.md` when code-change workflow, validation, Git, or document-archiving rules exist.
- Create or update `docs/agent/RESULT_GUIDE.md` when the repo needs strict evidence rules for reviews or deterministic conclusions.
- Create or update `docs/agent/ISSUE_REPAIR_GUIDE.md` when the repo frequently has black-box debugging, environment mismatch, or API-diff tasks.
- When writing repository-specific details into these docs, only write facts backed by the code scan or explicitly mark them `待核实`.
- In `docs/agent/CODING_RULES.md`, include the baseline engineering behavior rules unless the repository already has stricter equivalents:
  - understand before coding; ask only blocking questions and record low-risk assumptions
  - prefer the simplest sufficient solution and avoid premature abstractions
  - make targeted edits and keep unrelated files, style, and refactors out of scope
  - validate against acceptance criteria with the closest useful tests or explain gaps
- In `docs/agent/CODING_RULES.md` and `docs/agent/CODE_CHANGE_GUIDE.md`, encode the default rule that requirement implementation and refactoring are separate tracks:
  - do not refactor by default while implementing a requirement
  - do not rename, move, extract, merge, or rewrite unrelated code unless it is required to land the requested change safely
  - if a blocking refactor is truly required, explain why it is necessary instead of treating it as optional cleanup
  - if refactor opportunities are found, report them as separate suggestions after implementation instead of mixing them into the delivered change
- In `docs/agent/CODING_RULES.md`, every repository-specific constraint should include explicit evidence binding:
  - the constraint itself
  - one or more evidence paths
  - `待核实` when the evidence is incomplete
- In Spring / Dubbo / DI-based repositories, add a dependency-injection closure rule when evidence exists:
  - every newly added dependency field must use the correct project-local wiring mechanism, for example Spring `@Autowired` / `@Resource`, constructor injection, or Dubbo `@Reference` / `@DubboReference`
  - choose the wiring style by checking existing uses of the same interface or package, not by naming alone
  - before finishing a code change, search for newly added bare dependency fields such as `Service`, `Mapper`, `Repository`, `Client`, `Facade`, `Template`, `Producer`, or `Consumer` without an injection annotation, constructor binding, or project-local registration
- In `docs/agent/CODE_CHANGE_GUIDE.md`, require a post-code self-review checklist:
  - inspect the diff for newly added dependencies, entrypoints, persistence calls, external calls, async hooks, and configuration keys
  - for each new dependency, confirm the injection annotation, constructor binding, mapper scan, or project-local registration is present
  - if dependency wiring cannot be confirmed, mark the change as `待核实` and do not claim it is verified
- In `docs/agent/RESULT_GUIDE.md`, include dependency-wiring review rules for code reviews and final conclusions:
  - a missing or wrong DI/RPC annotation can be a confirmed finding only when the actual entry/call path reaches the dependency use
  - if the path is not confirmed, downgrade it to an open question or `待核实`
- In `docs/agent/CODE_CHANGE_GUIDE.md`, when the repository does not already have a stronger requirement-document convention, add the default archival structure:
  - `doc/requirements/INDEX.md`
  - `doc/requirements/<year>/REQ-YYYYMMDD-topic/README.md`
  - `doc/requirements/<year>/REQ-YYYYMMDD-topic/PRD.md`
  - `doc/requirements/<year>/REQ-YYYYMMDD-topic/TECH_DESIGN.md`
  - `doc/requirements/<year>/REQ-YYYYMMDD-topic/raw/`
  - requirement documents should be grouped by requirement, not flat under `doc/`

### 6. Validate the generated constraints

- Confirm only the targeted files were created or updated.
- Search for stale references to old `docs/agent` paths and update them if needed.
- Re-scan the generated files and check that repository-specific claims can be traced back to current code evidence.
- Run `git status --short`.
- In the final output, state:
  - which files were created or updated
  - which repository facts were confirmed from code
  - which repository facts remain `待核实`
  - what still needs manual confirmation

## Output Rules

- Do not perform writes before the migration plan is shown and explicitly confirmed.
- Do not write repository-specific facts unless they are backed by current code evidence.
- If the code scan is incomplete, downgrade the missing parts to `待核实` instead of filling them with generic prose.
- Do not allow candidate matches from scan scripts to become final claims without human review or additional code reading.
- Do not claim the repository uses a route or structure that you did not actually create or verify.
- Do not overwrite unrelated docs just to fit the template.
- Prefer preserving project-specific constraints over forcing a generic layout.
- If an existing file already contains repository-specific constraints, merge carefully instead of replacing it wholesale.
- Do not omit the default no-refactor-by-default rule from generated constraints unless the repository already has a stricter explicit rule.

## Example Triggers

- `Use $project-rules-bootstrap to generate current repository coding constraints`
- `用这个 skills 生成当前项目编码约束并落盘`
- `先扫描当前代码，再生成这个项目的 AGENTS 和 docs/agent 约束`
- `刷新当前项目的编码约束文档，只改 AGENTS 和 docs/agent`

## References

- Read [references/evidence-scan-checklist.md](references/evidence-scan-checklist.md) before drafting repository-specific constraints.
- Read [references/target-layout.md](references/target-layout.md) before creating folders or writing files.
- Read [references/root-agents-template.md](references/root-agents-template.md) before rewriting the root `AGENTS.md`.
- Read [references/baseline-engineering-principles.md](references/baseline-engineering-principles.md) before writing baseline coding behavior into generated docs.
- Read [references/coding-constraints-template.md](references/coding-constraints-template.md) before creating `docs/agent/CODING_RULES.md`.
- Read [references/project-agent-guide-template.md](references/project-agent-guide-template.md) before creating `docs/agent/PROJECT_AGENT_GUIDE.md`.
- Read [references/code-change-guide-template.md](references/code-change-guide-template.md) before creating `docs/agent/CODE_CHANGE_GUIDE.md`.
- Read [references/result-guide-template.md](references/result-guide-template.md) before creating `docs/agent/RESULT_GUIDE.md`.
- Read [references/issue-repair-guide-template.md](references/issue-repair-guide-template.md) before creating `docs/agent/ISSUE_REPAIR_GUIDE.md`.
