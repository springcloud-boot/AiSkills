---
name: review-handoff
description: Produce a Session A to Session B review handoff package after implementation. Use when Codex has finished coding and needs to generate a review-focused checklist with verified entrypoints, affected chains, validation evidence, open risks, and exact files or commands so a fresh session can review independently.
---

# Review Handoff

## Overview

Generate a compact handoff packet from the implementation session to an independent review session. The goal is to give Session B enough verified execution context and evidence to review the change without inheriting Session A's assumptions.

## Workflow

### 1. Freeze the review unit

- Identify the exact review target: requirement link, repository, branch, commit or diff range, and changed files.
- If the change mixes unrelated edits, split them into separate review units instead of forcing one broad summary.

### 2. Reconstruct the real behavior touched

- Trace the real entrypoint, orchestration layer, storage or side effects, async paths, and downstream integrations touched by the change.
- Keep `已确认`, `待核实`, and `当前仅从局部代码推断` separate. Do not upgrade an assumption into a fact just because Session A made the change.

### 3. Summarize the behavioral delta

- State what behavior is intended to change and what behavior is explicitly not intended to change.
- Group the change by business slice or execution path, not by "I edited file A then file B".

### 4. Capture validation evidence

- Record the exact commands run, important outputs, test data or environment assumptions, and any deploy result.
- Record failed checks, skipped checks, and missing environments explicitly.

### 5. Aim Session B at the highest-signal review areas

- Call out the paths most likely to hide regressions: update flows, query flows, callbacks, retries, multi-tenant or config-driven branches, schema compatibility, and deployment impact.
- Prefer specific review questions over broad statements like "please review carefully".

### 6. Emit the handoff with the standard template

- Use [references/review-handoff-template.md](references/review-handoff-template.md).
- Keep the output compact but evidence-heavy. A good handoff helps Session B inspect code, not trust Session A.

## Output Rules

- Optimize for independent review, not for implementation self-justification.
- Include exact file paths, class or method names, configuration keys, SQL or API names when known.
- Separate confirmed facts, assumptions, and unknowns.
- Do not hide failed tests, skipped validations, deployment blockers, or known tradeoffs.
- If a section is not applicable, mark it `N/A` instead of silently dropping it.

## Example Triggers

- `用 $review-handoff 给这次改动生成 Session B review 清单`
- `我写完了，输出一份给新 session 的 review handoff`
- `根据这次 diff 产出一份独立评审交接包`
- `帮我整理一份让 reviewer 直接接手的 checklist`

## References

- Read [references/review-handoff-template.md](references/review-handoff-template.md) when drafting the standard handoff output.
