# PROJECT_AGENT_GUIDE.md

本仓库当前优先作为项目级 AI 协作工作区使用，重点内容放在 `./.agents/skills`。

## 主要工作区

- 新建或修改 skill 时，优先落在 `./.agents/skills/<skill-name>/`
- 每个 skill 至少包含 `SKILL.md`
- 仅在确有必要时再添加 `agents/`、`references/`、`scripts/`、`assets/`

## 当前任务优先级

- 如果用户需求围绕 skill、agent 工具、评审流程、需求迭代流程，优先修改 `./.agents/skills`
- 未经用户明确要求，不要默认扩展到其他目录

## 校验方式

- 使用 `python3 /mnt/c/Users/G006631/.codex/skills/.system/skill-creator/scripts/quick_validate.py <skill-dir>` 校验 skill
- 如需重建 `agents/openai.yaml`，使用 `generate_openai_yaml.py`

## 交付要求

- 保持最小安全改动
- skill 内容优先沉淀可复用流程、模板、检查清单
- 结论必须基于真实链路或明确标注为待核实