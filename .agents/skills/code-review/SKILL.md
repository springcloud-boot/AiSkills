---
name: code-review
description: Perform issue-focused code review for diffs, commits, pull requests, and local changes. Use when Codex needs to find bugs, regressions, unsafe behavior, missing tests, compatibility risks, or rollout hazards before merge, and when the user asks for a review or risk assessment rather than implementation.
---

# Code Review

## Overview

Review changes with a bug-finding mindset. Prioritize correctness, regressions, data safety, compatibility, and missing validation over style commentary.

## Review Workflow

### 1. Establish the review unit

- Read the diff, changed files, and surrounding code needed to understand execution.
- If the change set is broad or unclear, identify the entrypoint and user-visible behavior first.

### 2. Reconstruct the real behavior

- Trace request entry, parameter validation, orchestration, storage or side effects, and failure handling.
- Verify the concrete implementation behind interfaces, adapters, and dependency injection.
- Mark any unverified conclusion explicitly instead of upgrading it to a fact.

### 3. Hunt high-signal issues first

- Check in this order:
  1. Data loss or corruption
  2. Security and permission gaps
  3. Correctness bugs and regressions
  4. API, schema, or contract compatibility
  5. Concurrency, retry, and idempotency problems
  6. Performance cliffs
  7. Missing tests or observability gaps

### 4. Write actionable findings

- Prefer findings over summaries.
- For each finding, include severity, file and line, trigger condition, impact, and why the current change is unsafe.
- Use `::code-comment{...}` when emitting inline review comments in the app.
- Use [references/severity-rubric.md](references/severity-rubric.md) to keep severity judgments consistent.

### 5. Close with residual risk

- State open questions, missing validation, and tests not run.
- If no findings are discovered, say that explicitly and mention any residual risk or coverage gap.

## Output Rules

- Do not spend tokens on style nits unless they affect correctness or maintainability.
- Do not infer behavior from naming alone.
- Do not call an issue confirmed until the execution path is traced.
- Prefer precise, merge-blocking concerns over speculative suggestions.

## Example Triggers

- `帮我 review 这个改动`
- `看下这波提交有没有风险`
- `做一次代码评审，先找 bug 和回归`
- `帮我判断这个 PR 能不能合`

## References

- Read [references/severity-rubric.md](references/severity-rubric.md) when classifying findings.
- Read [references/review-checklist.md](references/review-checklist.md) when you need a broader pass across behavior, rollback, compatibility, and testing.