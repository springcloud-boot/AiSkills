# Project Artifacts

Use these artifacts only when they help continuation. If the project already has equivalent files, reuse the existing names and sections.

## PROJECT_BRIEF.md

Use for new projects or major product direction changes.

```markdown
# Project Brief

## Goal

## Target Users

## Problems To Solve

## MVP Scope

## Non-Goals

## Constraints

## External Dependencies

## Success Criteria

## Open Questions
```

## SYSTEM_OVERVIEW.md

Use for durable system understanding. For existing systems, include only traced behavior or clearly mark uncertainty.

```markdown
# System Overview

## Purpose

## How To Run

## Main Entry Points

## Core Chains

## Modules And Responsibilities

## Data And Persistence

## Async Jobs And Integrations

## High-Risk Areas

## New Developer Reading Order

## Need Human Confirmation
```

## TASK_BOARD.md

Keep this operational. Avoid long narratives.

```markdown
# Task Board

| ID | Title | Status | Readiness | Owner Skill | Dependencies | Validation |
| --- | --- | --- | --- | --- | --- | --- |
| TASK-001 |  | proposed | not-ready | long-project-coordinator |  |  |

## Status Legend

- `proposed`: captured but not scoped.
- `ready`: can be handed to `$requirement-delivery`.
- `in-progress`: actively being implemented.
- `blocked`: needs user, environment, or dependency resolution.
- `done`: delivered and validation evidence recorded.

## Active Risks

## Next Recommended Action
```

## DECISIONS.md

Record decisions that future sessions must preserve.

```markdown
# Decisions

| Date | Decision | Rationale | Alternatives | Revisit When |
| --- | --- | --- | --- | --- |
```

## HANDOFF.md

Use before switching sessions or after a stage completes.

```markdown
# Handoff

## Current Stage

## Confirmed Facts

## Working Assumptions

## Completed Work

## Active Tasks

## Blockers

## Validation Evidence

## Files And Artifacts To Read First

## Next Session Start

```text
Continue with $long-project-coordinator using HANDOFF.md, TASK_BOARD.md, and DECISIONS.md. First verify the active task state, then proceed with <next action>.
```
```
