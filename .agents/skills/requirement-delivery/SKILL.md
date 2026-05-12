---
name: requirement-delivery
description: Deliver a concrete requirement end to end through intake, PRD, design, TDD, implementation, validation, review, fix cycles, test-environment readiness, and final reporting. Use when the user wants Codex to handle a feature, bugfix, refactor, or implementation-ready task with minimal interruptions, especially after long-project-coordinator has prepared a task packet.
---

# Requirement Delivery

## Overview

Drive a concrete requirement from raw input or a project-level task packet to a reviewable, test-verified, release-ready change. Optimize for autonomous progress, but keep evidence, state, and high-risk gates explicit.

## Autonomy Contract

- Proceed on conservative assumptions when missing details do not change the implementation direction.
- Stop and ask only when blocked by business ambiguity, data migration, destructive commands, production release, paid or production external systems, security-sensitive behavior, or conflicting requirements.
- If invoked without a concrete requirement, do not create branches, worktrees, task artifacts, tests, or code changes. Ask the user to fill one structured intake form, then start only after the minimum requirement is available.
- Keep a task state file and artifacts under `.task/<task-slug>/` for recovery and auditability.
- Do not edit product code on protected base branches such as `main`, `master`, `trunk`, `develop`, `dev`, `release/*`, or `hotfix/*` unless the user explicitly asks for that exact branch.
- Before writing tests or code, create or reuse an isolated feature branch or worktree and record it in `state.json`.
- Do not claim a behavior is confirmed until the real entrypoint, call chain, effective implementation, final execution point, and downstream consumption have been traced.
- Treat production release as a human gate unless the user has explicitly authorized the exact release target and command.

## Workflow

### 0. Require a concrete requirement

- If the user only invokes `$requirement-delivery` without a requirement, stop immediately and ask for the missing requirement using the intake form in [references/delivery-templates.md](references/delivery-templates.md).
- Do not create a branch, worktree, `.task/` directory, test, or code change before the requirement exists.
- Once the user provides the required intake fields, proceed without re-asking for non-blocking details.
- If the user provides a partial requirement, ask only for missing details that would change architecture, interface contract, compatibility, data writes, rollout, or validation.

### 1. Initialize the task

- Inspect the current branch and `git status --short`.
- Create or reuse an isolated feature branch or git worktree before any test or code edits.
- Prefer a sibling or approved external worktree named `<repo>-<task-slug>` on branch `feature/<task-slug>`; fall back to a feature branch in the current tree only when the worktree cannot be created safely.
- If the workspace cannot be isolated, stop and report the blocker instead of editing the base branch.
- Create `.task/<task-slug>/state.json` and core artifacts before implementation.
- Read [references/artifacts-and-state.md](references/artifacts-and-state.md) for the artifact layout, state fields, and loop limits.

### 2. Intake the requirement

- Capture the user goal, affected user, expected behavior, scope, non-goals, constraints, deadline pressure, and acceptance criteria.
- Classify the change as API, page, job, MQ, data, config, rule, integration, or cross-cutting refactor.
- Convert missing low-risk details into explicit assumptions instead of stopping.

### 3. Trace the current system path

- Find the real entrypoint: Controller, RPC, CLI, router, scheduler, MQ listener, callback, or UI route.
- Trace orchestration, validation, persistence, external calls, async side effects, success handling, and failure handling.
- For field propagation or persistence changes, verify request DTO, assignment, service save path, DAO method, final SQL or write call, query path, output path, and create/update coverage.

### 4. Produce PRD and design

- Write PRD, technical design, risks, rollback notes, and acceptance criteria before code changes.
- Keep facts, assumptions, and open questions separate.
- Read [references/delivery-templates.md](references/delivery-templates.md) when writing the artifacts.

### 5. Design and write tests first

- Build a test matrix with happy path, boundary, failure, regression, compatibility, and side-effect cases.
- Write the closest useful tests before implementation when the project test setup allows it.
- Prefer tests that fail for the missing behavior before the implementation.

### 6. Implement the smallest safe change

- Reuse existing project patterns, validation layers, service orchestration, repositories, plugin points, and configuration mechanisms.
- Avoid unrelated refactors and broad formatting churn.
- Update the task state after each meaningful phase.

### 7. Validate automatically

- Run the nearest tests first, then relevant module build, lint, type checks, or smoke checks.
- If a command fails for an environment reason, record it separately from product behavior.
- Do not advance to final reporting while needed test or server sessions are still running.

### 8. Review and fix loop

- Perform a self-review, then an independent review pass when available.
- Only classify a review issue as confirmed when entrypoint, call chain, effective implementation, final execution point, and impact are verified.
- Fix confirmed issues, rerun validation, and repeat until quality gates pass or loop limits are hit.
- Read [references/quality-gates.md](references/quality-gates.md) for review rules, stop gates, and release gates.

### 9. Prepare release readiness

- Generate a release package: diff summary, validation evidence, rollout notes, rollback plan, config or data prerequisites, and unresolved manual checks.
- If a test environment release is authorized and supported, deploy there and run smoke checks before asking for production confirmation.

### 10. Final report

- Compare the delivered change against acceptance criteria.
- Report changed files, validation commands and outcomes, skipped verification, residual risks, rollout notes, and manual confirmation items.
- If loop limits or gates block completion, provide the current state and the exact next action needed.

## Default Limits

- `max_runtime_hours`: 5
- `max_fix_cycles`: 5
- `same_failure_limit`: 3
- `production_release`: manual confirmation required

## Example Triggers

- `用 $requirement-delivery 执行这个需求，尽量不要中途问我`
- `把 $long-project-coordinator 产出的 TASK-003 交给 $requirement-delivery 实施`
- `进入长任务模式，按 PRD、方案、TDD、实现、review、修复闭环跑完`
- `这个需求交给你自动开发到可上线状态`
- `给一个需求，让 agent 自己写方案、写测试、写代码、review 并出最终报告`

## References

- Read [references/artifacts-and-state.md](references/artifacts-and-state.md) when initializing or resuming a task.
- Read [references/delivery-templates.md](references/delivery-templates.md) when producing PRD, design, test plan, review, release, or final-report artifacts.
- Read [references/quality-gates.md](references/quality-gates.md) before review, fix-loop decisions, deployment readiness, or asking the user to confirm a gate.
