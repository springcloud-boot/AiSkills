---
name: review-session-b
description: Run an independent Session B code review using a Session A handoff, diff, and real code paths. Use when a fresh review session needs to verify execution chains, challenge Session A assumptions, and emit findings, open questions, and residual risks in a fixed review format.
---

# Review Session B

## Overview

Review a completed change from a fresh session after Session A has produced a handoff. Treat the handoff as a lead, not as proof. Session B should verify the real code paths, find merge-blocking defects, and output findings in a fixed structure.

## Workflow

### 1. Establish the review unit

- Read the handoff, diff, changed files, and any linked requirement or test evidence.
- Freeze the review target: repository, branch, diff range, and exact files under review.
- If the handoff mixes unrelated changes, split the review mentally into separate units before judging risk.

### 2. Re-verify the real execution path

- Reconstruct the actual entrypoint, validation or conversion, orchestration, write path, and async or downstream effects touched by the change.
- Do not trust Session A's statements until the code path is independently checked.
- If a path cannot be verified, downgrade the concern to `open questions / assumptions` instead of calling it a confirmed defect.

### 3. Hunt issues in priority order

- Check for:
  1. Data corruption, permission, or availability risks
  2. Core correctness bugs and regressions
  3. Contract, schema, or configuration compatibility breaks
  4. Missing coverage in update, query, callback, retry, or multi-branch paths
  5. Deployment or rollout hazards
- Use [../code-review/references/review-checklist.md](../code-review/references/review-checklist.md) for a broader pass.

### 4. Classify only verified issues as findings

- A finding must have a verified execution path, concrete trigger condition, impact, and affected location.
- Use [../code-review/references/severity-rubric.md](../code-review/references/severity-rubric.md) for severity and confidence labels.
- If evidence is incomplete, move the concern into `open questions / assumptions`.

### 5. Emit the fixed review output

- Use [references/review-session-b-template.md](references/review-session-b-template.md).
- Output order is fixed:
  1. `findings`
  2. `open questions / assumptions`
  3. `brief summary`
- If there are no confirmed defects, say so explicitly and still mention residual risk, missing tests, or unverified paths.

## Output Rules

- Findings come first and must be ordered by severity.
- Each finding should include severity, confidence, file and line, trigger condition, impact, and why the current change is unsafe.
- Do not spend tokens on style or refactor suggestions unless they affect correctness, safety, compatibility, or reviewability.
- Do not let Session A's intended design replace actual code behavior.
- Mark every unverified conclusion as `待核实`, `当前仅从局部代码推断`, or `需人工确认`.

## Example Triggers

- `用 $review-session-b 基于 handoff 和 diff 做独立评审`
- `这是 Session A 的交接包，按 review-session-b 输出 findings`
- `新开 session 做 code review，不要复述实现思路`
- `根据这份 handoff 对改动做第二视角审查`

## References

- Read [references/review-session-b-template.md](references/review-session-b-template.md) when formatting the review output.
- Read [../code-review/references/severity-rubric.md](../code-review/references/severity-rubric.md) when assigning severity and confidence.
- Read [../code-review/references/review-checklist.md](../code-review/references/review-checklist.md) when broadening the review pass.
