# Task Packet Template

Use this when a project-level slice is ready to hand off to `$requirement-delivery`.

````markdown
# Task Packet: TASK-XXX <Title>

## Handoff Target

This task is ready for `$requirement-delivery`.

## Goal

## Background

## Scope

## Non-Goals

## Existing Context

- Entrypoint: <confirmed path/class/method or 待核实>
- Main chain: <confirmed chain or 待核实>
- Final execution point: <SQL/RPC/HTTP/MQ/state write or 待核实>
- Downstream consumption: <confirmed consumers or 待核实>

## Expected Behavior

## Affected Areas

## Data / API / Config Impact

## Acceptance Criteria

## Validation Plan

## Dependencies

## Risks And Unknowns

## Recommended `$requirement-delivery` Prompt

```text
Use $requirement-delivery to implement TASK-XXX <Title>.
Read this task packet first, then create or reuse an isolated feature branch/worktree.
Proceed through intake, trace, PRD/design, tests, implementation, validation, review/fix loop, and final report.
Do not expand scope beyond the packet without marking assumptions or asking for confirmation when required.
```
````

## Readiness Checklist

A task is ready only if all items are satisfied or explicitly marked `待核实` with a validation path:

- The goal is specific.
- Scope and non-goals are stated.
- Acceptance criteria are testable.
- Entry points or discovery targets are named.
- Data, API, config, migration, and integration impacts are considered.
- Dependencies and file ownership conflicts are identified.
- A validation plan exists.
- The task can be delivered without completing unrelated tasks first.
