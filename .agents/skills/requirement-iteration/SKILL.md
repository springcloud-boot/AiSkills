---
name: requirement-iteration
description: Turn rough requests into executable iteration plans with scope, assumptions, risks, acceptance criteria, and validation strategy. Use when Codex needs to clarify ambiguous requirements, split work into phases, prepare implementation-ready tasks, assess change impact before coding, or summarize what the next iteration should deliver.
---

# Requirement Iteration

## Overview

Turn a vague request into an implementation-ready iteration package before coding. Separate confirmed facts, working assumptions, and open questions, then drive the smallest safe increment.

## Workflow

### 1. Build the current-state context

- Read the repository and identify the real entrypoint, orchestration layer, write path, side effects, and validation points.
- Prefer executed behavior over names, comments, and directory guesses.
- Mark anything not verified as `待核实`, `当前仅从局部代码推断`, or `需人工确认`.

### 2. Frame the iteration target

- Capture the problem statement, target user, desired outcome, constraints, deadline pressure, and explicit non-goals.
- Ask one focused question only when a missing detail would change implementation direction or create hidden risk.
- If the work can proceed safely, state the assumption and continue instead of blocking.

### 3. Produce an iteration package

- Use the template in [references/iteration-template.md](references/iteration-template.md).
- Fill in these sections in order:
  1. Goal
  2. Current state
  3. Scope
  4. Non-goals
  5. Proposed change
  6. Risks and unknowns
  7. Acceptance criteria
  8. Validation plan
  9. Next slice

### 4. Choose the smallest safe slice

- Prefer one mergeable iteration over a large all-or-nothing plan.
- Split large requests into baseline, core path, and hardening or follow-up phases.
- State clearly what is deferred and why it is safe to defer.

### 5. Gate implementation readiness

- Read [references/readiness-checklist.md](references/readiness-checklist.md) before moving into code changes.
- Do not start broad edits until the entrypoint, storage or side effects, dependency boundaries, and verification approach are understood.

### 6. Close the loop after delivery

- Compare the implemented change with the acceptance criteria.
- Record what was verified automatically, what still needs manual confirmation, and what should become the next iteration.

## Output Rules

- Lead with the conclusions that unblock action.
- Keep facts, assumptions, and open questions separate.
- Convert high-level ideas into file, module, process, or data impact when possible.
- Prefer the smallest safe plan that can be validated quickly.
- Surface rollback, migration, or compatibility concerns early.

## Example Triggers

- `先帮我把这个需求梳理成一个迭代`
- `这次改动先别写代码，先拆范围和验收`
- `把这个想法变成能落地的开发任务`
- `帮我看看这件事要分几期做`

## References

- Read [references/iteration-template.md](references/iteration-template.md) when drafting a standard output.
- Read [references/readiness-checklist.md](references/readiness-checklist.md) before moving from analysis into implementation.