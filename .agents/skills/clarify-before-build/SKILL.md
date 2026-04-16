---
name: clarify-before-build
description: Freeze implementation requirements before coding. Use when the user wants Codex to clarify ambiguous scope, compatibility constraints, interfaces, non-goals, ownership, rollout limits, and validation expectations first, then start coding only after blocking questions are answered to avoid rework.
---

# Clarify Before Build

## Overview

Use this skill when the cost of rework is high and coding should not start until the requirement boundary is locked.

This skill is stricter than a normal planning pass:

- ask blocking questions before code changes
- batch the important questions together instead of drip-feeding them
- freeze scope, compatibility promises, and validation before implementation
- do not start broad edits while key decisions are still open

## Workflow

### 1. Read the real current state first

- Identify the real entrypoint, orchestration layer, storage or side effects, external dependencies, and validation path.
- Verify behavior through code and call chains, not naming guesses.
- Mark anything unverified as `待核实`, `当前仅从局部代码推断`, or `需人工确认`.

### 2. Build a blocker list

- Read [references/blocking-checklist.md](references/blocking-checklist.md).
- Separate items into:
  - confirmed facts
  - blocking unknowns that would change implementation direction
  - non-blocking assumptions that can wait
- Treat these as blocking by default when they affect:
  - touched repositories or modules
  - interface shape or parameter style
  - backward compatibility
  - data writes, migrations, or config
  - ownership or naming conventions
  - rollout, fallback, or validation strategy

### 3. Ask questions in one batch

- Ask the smallest complete batch of blocking questions needed to safely start work.
- Prefer one grouped clarification message over repeated one-off questions.
- Make each question decision-oriented, concrete, and tied to an implementation consequence.
- If there is a recommended default, state it briefly, but do not silently assume it for blocking items.

### 4. Freeze the implementation contract

- Use [references/freeze-template.md](references/freeze-template.md).
- Restate the locked requirement as:
  1. goal
  2. confirmed scope
  3. explicit non-goals
  4. compatibility commitments
  5. impacted projects and files or modules
  6. implementation constraints
  7. validation and rollback expectations
- Highlight any unresolved blocker instead of coding through it.

### 5. Start coding only after the gate is clear

- Do not start broad edits until blocking questions are answered or explicitly waived by the user.
- Once the contract is locked, summarize it briefly and then proceed with implementation.
- Prefer changes that stay inside the frozen scope. Do not expand scope implicitly during coding.

### 6. Stop if a new blocker appears

- If code inspection reveals a requirement conflict or a hidden dependency not covered by the frozen contract, stop the affected implementation path.
- Explain what changed in concrete terms.
- Ask only the new blocking question, then continue after confirmation.

## Output Rules

- Keep `已确认`, `待确认`, and `不做` separate.
- Ask questions before code if the answer changes architecture, interface, compatibility, write scope, or rollout.
- Batch blocking questions whenever possible.
- Do not replace a missing decision with a hidden assumption.
- After answers arrive, restate the frozen contract before implementation.

## When This Skill Is Better Than Requirement Iteration

- The user wants implementation, not just planning.
- The change crosses multiple repositories or teams.
- Backward compatibility is sensitive.
- The user explicitly wants fewer retries and less rework.
- The interface shape, parameter style, naming, or ownership rules must be confirmed before coding.

## Example Triggers

- `这个需求先别开发，先把问题一次性问清楚`
- `不确定的地方先提问，确认完再改代码`
- `先把边界和兼容约束锁住，再开始做`
- `这次别靠假设推进，先冻结需求`

## References

- Read [references/blocking-checklist.md](references/blocking-checklist.md) before asking clarification questions.
- Read [references/freeze-template.md](references/freeze-template.md) before moving from clarification into implementation.
