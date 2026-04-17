# RESULT_GUIDE Template

Use this template when the repository wants stricter rules for deterministic conclusions and review outputs.

## Suggested Sections

1. threshold for deterministic conclusions
2. review output order
3. downgrade language when evidence is incomplete
4. field / persistence verification order
5. risk reminders for large or complex systems

## Minimum Rules to Consider

- require the five checks before `已确认`
- require entry evidence plus call-chain or final-point evidence
- keep `findings` limited to verified issues
- downgrade unverified items to `待核实` or `需人工确认`
- do not present repository-specific facts unless they were confirmed during the current scan
