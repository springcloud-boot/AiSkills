# Target Layout

Use this layout unless the repository already has a stronger project-specific convention:

```text
/
  AGENTS.md
  README.md
  CLAUDE.md
  docs/
    agent/
      CODING_RULES.md
      PROJECT_AGENT_GUIDE.md
      CODE_CHANGE_GUIDE.md
      RESULT_GUIDE.md
      ISSUE_REPAIR_GUIDE.md
      prompts/
```

## Placement Rules

- Root:
  - keep only repository entry files
  - do not continue adding topic-specific markdown here
- `docs/agent/`:
  - routed rules
  - scenario guides
  - prompt templates
- Out of scope for this skill:
  - `docs/project/`
  - `docs/workitems/`
