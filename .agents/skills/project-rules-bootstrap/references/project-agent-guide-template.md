# PROJECT_AGENT_GUIDE Template

Use this template to keep `docs/agent/PROJECT_AGENT_GUIDE.md` as a routing file, not a duplicate of all other docs.

## Suggested Sections

1. purpose of the file
2. default reading order
3. suggested project entrypoints
4. common task entrypoints
5. document map

## Keep It Lean

- Route to other docs instead of repeating their full content.
- Link to:
  - `../../AGENTS.md`
  - `CODING_RULES.md`
  - `CODE_CHANGE_GUIDE.md`
  - `RESULT_GUIDE.md`
  - `ISSUE_REPAIR_GUIDE.md`
- When writing project-specific reading entrypoints, only include files, modules, or startup points confirmed from the current code scan.
- Mark missing or unverified repository facts as `待核实`.

## Avoid

- copying full review rules here
- copying full issue-repair workflow here
- writing project facts not backed by code
