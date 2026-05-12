# RESULT_GUIDE Template

Use this template when the repository wants stricter rules for deterministic conclusions and review outputs.

## Suggested Sections

1. threshold for deterministic conclusions
2. review output order
3. downgrade language when evidence is incomplete
4. field / persistence verification order
5. dependency wiring review
6. risk reminders for large or complex systems

## Minimum Rules to Consider

- require the five checks before `已确认`
- require entry evidence plus call-chain or final-point evidence
- keep `findings` limited to verified issues
- downgrade unverified items to `待核实` or `需人工确认`
- do not present repository-specific facts unless they were confirmed during the current scan
- include dependency-wiring checks in code reviews and final verification when the diff adds or changes service, mapper, client, facade, RPC, MQ, scheduler, or repository dependencies

## Dependency Wiring Review To Consider

When reviewing or summarizing code changes in Spring / Dubbo / DI-heavy repositories:

- Check newly added dependency fields for the project-correct wiring mechanism: `@Autowired`, `@Resource`, constructor injection, `@Reference`, `@DubboReference`, mapper scan, explicit bean registration, or another confirmed local convention.
- Do not decide Spring vs Dubbo from the interface name alone; compare existing injection examples for the same interface, package, or integration layer.
- A missing or wrong injection annotation can be a confirmed finding only when the actual entry/call path reaches that dependency use and the field would be null or miswired at runtime.
- If the dependency field is suspicious but the entry/call path or container registration is not confirmed, put it under open questions / `待核实`, not findings.
- For final delivery, state whether dependency wiring was checked when the change added or modified dependencies.
