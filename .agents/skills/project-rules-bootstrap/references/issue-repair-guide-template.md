# ISSUE_REPAIR_GUIDE Template

Use this template when the repository often handles environment mismatch, black-box debugging, or API result diffs.

## Suggested Sections

1. applicable scenarios
2. black-box first principles
3. minimum reproduction inputs
4. diff and elimination workflow
5. environment and deployment checks
6. required output order

## Minimum Rules to Consider

- compare real requests before code guesses
- verify method, path, params, headers, cookies, account, tenant, and environment
- do elimination tests for suspicious parameters
- do not claim a fix is live without deployment or cache confirmation
- only add repository-specific issue patterns when they are backed by current code or black-box evidence
