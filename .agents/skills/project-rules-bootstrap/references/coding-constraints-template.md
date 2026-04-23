# 编码约束 Template

Use this template for `docs/agent/CODING_RULES.md`.

This file is the preferred place for always-on coding constraints that should not bloat root `AGENTS.md`.

## Suggested Sections

1. purpose and scope
2. hard constraints
3. repository-specific constraints with evidence
4. downgraded or pending items

## Hard Constraints to Consider

- no naming-based conclusions
- do not treat scan candidates as confirmed facts
- require code evidence before repository-specific claims
- downgrade uncertain items to `待核实` or `需人工确认`
- implement requirements with minimal necessary changes; do not refactor by default

## Evidence Binding Format

For every repository-specific constraint, prefer a structure like:

- 约束：<constraint text>
- 证据：<file path 1>; <file path 2>; <optional command or code marker>

If the evidence is incomplete:

- 约束：<tentative rule>
- 状态：待核实
- 缺口：<what is still missing>

## Avoid

- writing generic filler that is not specific to the scanned repository
- turning startup or controller candidates directly into "主入口" or "真实实现"
- repeating the whole routing map that belongs in `PROJECT_AGENT_GUIDE.md`
