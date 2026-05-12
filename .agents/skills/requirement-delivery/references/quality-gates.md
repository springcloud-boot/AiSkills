# Quality Gates

Use this reference before review, fix-loop decisions, release readiness, or asking the user for confirmation.

## Ask The User Only For Blocking Gates

Stop and ask when any item applies:

- Business requirements conflict or the business rule cannot be inferred safely.
- The task requires schema migration, irreversible data change, or backfill.
- The task requires production release, production credentials, or production external system calls.
- The task requires destructive commands such as reset, force push, delete, truncate, or dropping data.
- The task changes auth, permissions, encryption, payment, billing, audit, compliance, or privacy behavior.
- The implementation would break a public API contract and no compatibility path is clear.

Continue without asking when the missing detail can be handled by a conservative assumption and recorded in the artifacts.

## Workspace Isolation Gate

Before writing tests or product code:

- Run `git status --short` and identify the current branch.
- If on `main`, `master`, `trunk`, `develop`, `dev`, `release/*`, or `hotfix/*`, create an isolated worktree or feature branch first.
- Prefer `git worktree add ../<repo>-<task-slug> -b feature/<task-slug>` when the environment allows it.
- If worktree creation requires approval because of filesystem permissions, request approval instead of silently editing the base branch.
- If falling back to a branch in the current tree, create `feature/<task-slug>` before edits and preserve unrelated user changes.
- If isolation fails, mark the task blocked and do not edit code.

The task is not implementation-ready until `workspace_isolated` is recorded as `true` in `state.json`.

## Readiness Before Coding

Before broad edits, verify:

- Real entrypoint.
- Real orchestration layer.
- Effective implementation behind dependency injection, adapters, or plugin selection.
- Final execution point: SQL, repository write, RPC, HTTP client, MQ, scheduler, callback, or filesystem write.
- How success and failure are consumed by downstream logic.
- Closest useful validation command.

If any item is unverified, label conclusions as `待核实` instead of confirmed.

## TDD Gate

Tests should be meaningful, close to the change, and able to fail for the missing behavior.

Acceptable test types:

- Unit test for pure business rules or mapper logic.
- Service test for orchestration and state transitions.
- Integration test for API, persistence, or external-adapter boundaries.
- Contract or snapshot test for response shape.
- Smoke test for deployed environment.

If tests cannot be written first because the project has no runnable harness or the task is exploratory, record the reason and use the closest validation path.

## Review Gate

Review with a bug-finding mindset. Prioritize:

1. Data loss, corruption, or incorrect persistence.
2. Security, auth, permission, privacy, or audit gaps.
3. Correctness regressions.
4. API, schema, config, or compatibility risk.
5. Concurrency, idempotency, retry, and async ordering risk.
6. Missing validation or observability.
7. Test coverage gaps for changed behavior.

A finding is confirmed only when these are traced:

- Entry evidence: Controller, RPC, MQ, scheduler, callback, CLI, or UI route.
- Chain evidence: Service, Handler, UseCase, Router, dependency injection, adapter, or plugin selection.
- Landing evidence: SQL, repository, HTTP client, RPC call, MQ publish, state persistence, or downstream consumer.

If the evidence is incomplete, put it under open questions or validation gaps instead of findings.

## Fix Loop Exit Rules

Exit successfully when:

- Acceptance criteria are satisfied.
- Required tests and validation commands pass, or skipped checks are explained.
- Review has no confirmed blocking findings.
- Release plan and rollback notes exist when deployment is relevant.

Exit as blocked when:

- A blocking gate needs human confirmation.
- Max fix cycles are exhausted.
- The same failure repeats 3 times.
- Required dependencies, credentials, environments, or test data are unavailable.
- The task scope expands beyond the original safe boundary.

## Release Gate

The agent can prepare a change to be release-ready. Production deployment requires explicit human confirmation unless the user already gave exact authorization for the target and command.

Release readiness requires:

- Diff summary.
- Validation evidence.
- Config and data prerequisites.
- Rollout steps.
- Rollback steps.
- Post-release smoke checks or log checks.
- Manual confirmation items.
