# Root AGENTS Template

The root `AGENTS.md` should stay thin. Keep only three categories:

## 1. Loading Order

- which routed docs to read by default
- route to `docs/agent/CODING_RULES.md` as the main always-on constraint document
- which routed docs to load only for review, issue repair, code change, or project handover tasks

## 2. Global Hard Constraints

- understand before coding
- keep changes simple and goal-driven
- make targeted edits only
- validate against acceptance criteria
- no naming-based conclusions
- complete the five checks before deterministic claims
- use black-box comparison first for mismatch and parameter-effect issues
- downgrade to `待核实` or `需人工确认` when evidence is incomplete
- keep most detailed hard constraints in `docs/agent/CODING_RULES.md` instead of expanding root `AGENTS.md`

## 3. Root and Document Rules

- which files are allowed to remain in root
- where routed docs live
- keep root `AGENTS.md` free of project facts unless they are always-on hard constraints backed by current code

## What to Move Out of Root AGENTS

Move these into routed docs unless the repository truly needs them always loaded:

- detailed code-change workflow
- build, test, lint, and validation rules
- Git staging or commit workflow
- document naming and archival conventions
- review evidence details
- issue-repair comparison workflow
- project-specific reading entrypoints better suited for `docs/agent/PROJECT_AGENT_GUIDE.md`
- anti-hallucination and evidence-binding detail better suited for `docs/agent/CODING_RULES.md`

## Rewrite Rule

Do not blindly replace an existing root `AGENTS.md`.

First preserve any repository-specific hard constraint that truly must stay always-on.
