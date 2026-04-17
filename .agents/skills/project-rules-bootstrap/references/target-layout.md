# Target Layout

Use this layout unless the repository already has a stronger project-specific convention:

```text
/
  AGENTS.md
  README.md
  CLAUDE.md
  docs/
    agent/
      PROJECT_AGENT_GUIDE.md
      CODE_CHANGE_GUIDE.md
      RESULT_GUIDE.md
      ISSUE_REPAIR_GUIDE.md
      prompts/
    project/
      PROJECT_HANDOVER.md
    workitems/
      README.md
      <topic>/
        CURRENT.md
        history/
```

## Placement Rules

- Root:
  - keep only repository entry files
  - do not continue adding topic-specific markdown here
- `docs/agent/`:
  - routed rules
  - scenario guides
  - prompt templates
- `docs/project/`:
  - project handover
  - system overview
  - newcomer onboarding
- `docs/workitems/`:
  - requirement plans
  - issue-repair notes
  - change records
  - verification records

## Topic Folder Rules

- One topic, one folder.
- `CURRENT.md` is the current effective version.
- Keep history only when the topic actually evolves across iterations.
- Prefer stable business-oriented topic names over branch names.
