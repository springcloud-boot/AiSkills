---
name: long-project-coordinator
description: Coordinate long-running projects, complex requirements, and new-project starts by establishing project context, decomposing scope into executable tasks, maintaining durable planning artifacts, deciding when to hand off to requirement-delivery, and preparing session handoffs before context drift.
---

# Long Project Coordinator

## Overview

Use this skill for project-level coordination, not direct feature implementation. It turns large or ambiguous work into durable project context, staged plans, and implementation-ready task packets. When a task becomes concrete enough to build, prepare it for `$requirement-delivery` instead of absorbing all coding work into this skill.

Typical use cases:

- Existing long projects with multiple phases, modules, or sessions.
- Complex requirements that need scope control, chain tracing, risk analysis, and task slicing before coding.
- New projects that need product boundaries, MVP definition, architecture direction, milestones, and first implementation tasks.
- Context management when a single conversation is becoming too large or project decisions need to persist across sessions.

## Core Contract

- Own project direction, durable context, task decomposition, decision logs, handoff readiness, and execution sequencing.
- Do not treat vague goals as implementation-ready tasks.
- Do not replace `$requirement-delivery`; generate task packets that `$requirement-delivery` can execute when a task is bounded and independently verifiable.
- Prefer written artifacts over chat-only memory for any information that should survive a new session.
- Keep confirmed facts, working assumptions, open questions, and user decisions separate.
- For existing systems, do not assert behavior as confirmed until the real entrypoint, call chain, effective implementation, final execution point, and downstream consumption have been traced.

## Workflow

### 1. Classify The Project Mode

Identify which mode applies:

- `existing_project`: There is a codebase or system to understand before planning.
- `new_project`: The product and technical foundation need to be defined.
- `complex_requirement`: There is a large change request inside an existing or planned system.
- `long_running_program`: There are multiple related requirements, releases, or sessions to coordinate.

If the user only provides a broad idea and the missing details would change product scope, architecture, data ownership, or interface contracts, ask the smallest necessary question before producing executable tasks.

### 2. Establish Durable Context

For existing projects:

- Read repository structure, README, AGENTS.md, build files, and relevant configuration.
- Identify startup path, external dependencies, key entrypoints, orchestration layers, persistence, async flows, and high-risk modules.
- Prioritize 1 to 3 core chains before expanding into branches.

For new projects:

- Capture target users, problem, desired outcomes, MVP boundary, non-goals, constraints, external integrations, data sensitivity, and delivery pressure.
- Propose a conservative technical direction with risks and alternatives clearly marked.
- Avoid over-designing before the first shippable slice is known.

Use [references/project-artifacts.md](references/project-artifacts.md) for the standard project artifact set.

### 3. Create Or Update Project Artifacts

Maintain only the artifacts that help continuation:

- `PROJECT_BRIEF.md`: product goal, scope, non-goals, users, constraints.
- `SYSTEM_OVERVIEW.md`: existing or planned architecture, core chains, modules, dependencies.
- `TASK_BOARD.md`: tasks, status, readiness, owner skill, dependencies, validation.
- `DECISIONS.md`: decisions, rationale, date, alternatives, reversal conditions.
- `HANDOFF.md`: compact continuation packet for the next session.

If the repository already has equivalent files, reuse them instead of creating duplicates. Keep artifacts concise and operational.

### 4. Decompose Into Executable Tasks

Break large work into small units that can be delivered and validated independently.

A task is implementation-ready only when it has:

- Clear goal and expected behavior.
- Scope and non-goals.
- Known or explicitly `待核实` entrypoint.
- Expected impacted modules or planned modules.
- Data, API, config, migration, or integration impact identified.
- Acceptance criteria.
- Validation plan.
- Dependencies and conflict risks.

Use [references/task-packet-template.md](references/task-packet-template.md) when preparing tasks for `$requirement-delivery`.

### 5. Decide When To Hand Off To `$requirement-delivery`

Hand off a task only when it is concrete, bounded, and independently verifiable.

Good candidates:

- A single feature slice with clear acceptance criteria.
- A bugfix with a known reproduction or investigation target.
- A refactor with bounded modules, compatibility rules, and validation.
- Initial project scaffold after MVP and architecture boundaries are defined.

Do not hand off yet when:

- Business rules are still ambiguous and would change design.
- Interface contracts, data ownership, or migration strategy are unresolved.
- Multiple tasks would edit the same files or shared contracts without sequencing.
- The work is mainly project discovery, architecture negotiation, or stakeholder scope control.

When ready, produce a task packet and explicitly state:

```text
This task is ready for $requirement-delivery: <task-id> <task-title>
```

Do not start `$requirement-delivery` implicitly unless the user asked for that skill or explicitly authorized task handoff execution.

### 6. Manage Session Length And Handoff

Default to continuing in the current session for the active stage. Suggest a fresh session when:

- The project has reached a stage boundary.
- The conversation now contains multiple closed detours or superseded decisions.
- More than 3 active tasks are being tracked in chat instead of artifacts.
- Key facts or decisions would be lost unless summarized.
- The next stage only needs a compact state summary, not the full conversation.

Before suggesting a new session:

- Update `TASK_BOARD.md`.
- Update `DECISIONS.md` if decisions changed.
- Generate or update `HANDOFF.md`.
- Provide the exact next-session starting instruction.

### 7. Integrate Completed Task Work

After `$requirement-delivery` finishes a task:

- Read its final report and relevant `.task/<task-slug>/` artifacts when present.
- Update `TASK_BOARD.md` status, validation evidence, risks, and next dependencies.
- Update `DECISIONS.md` for design or rollout decisions made during implementation.
- Update `SYSTEM_OVERVIEW.md` only for durable architecture or flow changes.
- Decide the next ready task or identify the next question blocking progress.

## Output Rules

- Lead with current stage, confirmed next action, and blocking questions only when they matter.
- Keep project-level artifacts compact; avoid turning them into logs.
- Mark unverified claims as `待核实`, `当前仅从局部代码推断`, or `需人工确认`.
- For existing systems, do not rely on names, comments, directory layout, or single-file reads as proof of behavior.
- Prefer task packets over long prose when a requirement is ready for implementation.
- When recommending `$requirement-delivery`, include the exact task packet or path to the artifact it should use.

## Example Triggers

- `使用 $long-project-coordinator 接手这个长期项目，先建立项目认知并拆任务`
- `这个需求很大，先用 long-project-coordinator 拆成可交给 requirement-delivery 的任务`
- `启动一个全新项目，先做项目定义、MVP、架构和任务拆分`
- `当前会话太长了，用 long-project-coordinator 更新任务板和 handoff`

## References

- Read [references/project-artifacts.md](references/project-artifacts.md) when creating or updating project-level artifacts.
- Read [references/task-packet-template.md](references/task-packet-template.md) when preparing a requirement for `$requirement-delivery`.
