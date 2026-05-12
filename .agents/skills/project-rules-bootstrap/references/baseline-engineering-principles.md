# Baseline Engineering Principles

Use these as lightweight always-on behavior rules when generating repository agent docs. They are adapted from general coding-agent practice and must be reconciled with this repository's stricter evidence and anti-hallucination rules.

## Principles

1. Understand before coding.
   - Read the relevant code path before changing it.
   - Ask only when the missing answer changes architecture, interface contract, compatibility, data writes, rollout, or validation.
   - Record low-risk assumptions and continue instead of repeatedly interrupting the user.

2. Keep the solution simple.
   - Prefer the smallest implementation that satisfies the requirement.
   - Reuse existing project mechanisms before adding helpers, abstractions, frameworks, or config surfaces.
   - Do not add speculative flexibility.

3. Make precise edits.
   - Touch only files required by the requirement or confirmed fix.
   - Do not mix requirement delivery with opportunistic refactoring, broad formatting, renames, moves, or directory reshaping.
   - Preserve unrelated user changes.

4. Validate against the goal.
   - Define acceptance criteria before or during implementation.
   - Run the closest useful tests, build, lint, smoke, or targeted checks.
   - If a check cannot run, record the command, reason, and residual risk.

## Project Adaptation

When generated docs include these principles, adapt them to the repo's actual workflow:

- Keep repository-specific claims evidence-bound.
- Downgrade unverified claims to `待核实` or `需人工确认`.
- Preserve any existing stricter project rule.
- Do not let "ask when uncertain" override the local automation goal: low-risk uncertainty becomes an explicit assumption; blocking uncertainty becomes one batched question.
