# CODE_CHANGE_GUIDE Template

Use this template when the repository needs a routed doc for implementation workflow.

## Suggested Sections

1. applicable scenarios
2. code-change default workflow
3. validation and test expectations
4. quality and text requirements
5. Git and staging requirements
6. document archival rules

## Minimum Rules to Consider

- minimal safe change
- reuse before creating new helpers
- validate after changes
- explain what changed and what remains unverified
- run `git status --short`
- do not stage unrelated changes
- keep project-specific implementation notes tied to current code evidence, not generic assumptions
