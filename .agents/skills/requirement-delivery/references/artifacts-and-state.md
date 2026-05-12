# Artifacts And State

Use this reference when initializing, resuming, or auditing a `requirement-delivery` task.

## Artifact Layout

Create artifacts under a task-local directory:

```text
.task/<task-slug>/
  requirement.md
  prd.md
  design.md
  test-plan.md
  implementation-log.md
  review-1.md
  fix-log.md
  release-plan.md
  final-report.md
  state.json
```

Use a short lowercase slug based on the requirement. If the repository already has a task directory convention, follow the repository convention instead and record the chosen path.

## State Fields

`state.json` should be compact and machine-readable:

```json
{
  "task_slug": "example-feature",
  "status": "in_progress",
  "phase": "intake",
  "started_at": "YYYY-MM-DDTHH:mm:ssZ",
  "updated_at": "YYYY-MM-DDTHH:mm:ssZ",
  "max_runtime_hours": 5,
  "max_fix_cycles": 5,
  "same_failure_limit": 3,
  "fix_cycle": 0,
  "same_failure_count": 0,
  "base_branch": "",
  "working_branch": "feature/example-feature",
  "worktree_path": "",
  "workspace_isolated": false,
  "workspace_isolation_method": "worktree|branch|existing",
  "requirement_source": "user prompt",
  "artifacts": {
    "requirement": ".task/example-feature/requirement.md",
    "prd": ".task/example-feature/prd.md",
    "design": ".task/example-feature/design.md",
    "test_plan": ".task/example-feature/test-plan.md",
    "implementation_log": ".task/example-feature/implementation-log.md",
    "release_plan": ".task/example-feature/release-plan.md",
    "final_report": ".task/example-feature/final-report.md"
  },
  "confirmed_paths": [],
  "assumptions": [],
  "open_questions": [],
  "blocking_gates": [],
  "validation": [],
  "review_findings": [],
  "next_action": ""
}
```

Valid `phase` values:

```text
intake
workspace-isolation
trace-current-state
prd
design
test-design
write-tests
implementation
validation
self-review
independent-review
fix
release-readiness
test-env-verification
final-report
blocked
done
```

## State Update Rules

- Update `phase`, `updated_at`, `next_action`, and relevant evidence after every major step.
- Record exact commands, important outputs, changed files, traced entrypoints, and skipped checks.
- Keep `confirmed_paths`, `assumptions`, `open_questions`, and `blocking_gates` separate.
- If interrupted, resume from `state.json` instead of restarting from memory.

## Loop Rules

- Run at most 5 fix cycles unless the user provided a different limit.
- If the same failure appears 3 times, stop and report the blocking reason.
- If tests fail because of missing environment or dependency access, record the command and failure separately from product behavior.
- Stop immediately on destructive operations, database migrations, production release, security-sensitive ambiguity, or business contradictions.

## Worktree Guidance

Before writing tests or product code, isolate the workspace.

Preferred option:

```bash
git worktree add ../<repo>-<task-slug> -b feature/<task-slug>
```

If the environment cannot write to the parent directory, request approval for the worktree path or use an approved writable path. If worktree creation is not available, create a feature branch in the current tree:

```bash
git checkout -b feature/<task-slug>
```

Protected base branches include `main`, `master`, `trunk`, `develop`, `dev`, `release/*`, and `hotfix/*`. Do not write tests or product code on these branches unless the user explicitly asked for that exact branch.

If working in the current tree after creating a branch, inspect `git status --short` first and do not overwrite unrelated user changes.

Record the isolation result in `state.json`:

- `base_branch`: branch used as the starting point.
- `working_branch`: feature branch used for edits.
- `worktree_path`: path used for the isolated worktree, if any.
- `workspace_isolated`: `true` only after branch or worktree isolation is confirmed.
- `workspace_isolation_method`: `worktree`, `branch`, or `existing`.
