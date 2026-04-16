# AiSkills

项目级 skills 仓库，集中沉淀开发协作中可复用的 Codex 技能，优先服务需求澄清、需求迭代、代码评审和后续团队协作扩展。

## 目录结构

```text
Ai-Project/
├── .agents/
│   └── skills/
│       ├── requirement-iteration/
│       │   ├── SKILL.md
│       │   ├── agents/openai.yaml
│       │   └── references/
│       └── code-review/
│           ├── SKILL.md
│           ├── agents/openai.yaml
│           └── references/
├── AGENTS.md
├── PROJECT_AGENT_GUIDE.md
└── README.md
```

## 当前 Skills

### `requirement-iteration`

用于把模糊输入收敛成可执行迭代方案，适合以下场景：

- 需求还不够清晰，需要先拆范围、非目标、风险和验收标准
- 需要先做一轮方案梳理，再决定是否进入编码
- 希望把一个大需求拆成多个可合并、可验证的小迭代

Skill 内置内容：

- `SKILL.md`：需求迭代工作流
- `references/iteration-template.md`：标准迭代输出模板
- `references/readiness-checklist.md`：编码前检查清单

### `code-review`

用于做问题导向的代码评审，重点关注缺陷、回归、兼容性、测试缺口和上线风险，适合以下场景：

- 审查本地改动、提交、PR 或补丁
- 用户明确要求 review、风险判断或合并前质量把关
- 需要统一严重级别判断和评审输出格式

Skill 内置内容：

- `SKILL.md`：评审工作流与输出要求
- `references/severity-rubric.md`：P0-P3 严重级别判断
- `references/review-checklist.md`：代码评审检查清单

## 使用方式

在 Codex 中显式提到 skill 名称即可触发，例如：

- `使用 $requirement-iteration 把这个想法拆成可交付的需求迭代`
- `使用 $code-review 评审这个改动，重点找 bug 和回归风险`

项目级规则见 `AGENTS.md` 与 `PROJECT_AGENT_GUIDE.md`。

## 新增或修改 Skill 的约定

- 统一放在 `./.agents/skills/<skill-name>/`
- `SKILL.md` 保持精炼，细节优先放入 `references/`
- 仅在确有必要时再添加 `scripts/` 或 `assets/`
- 新增或修改后先做结构校验，再决定是否继续扩展

## 校验命令

```bash
python3 /mnt/c/Users/G006631/.codex/skills/.system/skill-creator/scripts/quick_validate.py /home/likeke/myProject/Ai-Project/.agents/skills/requirement-iteration
python3 /mnt/c/Users/G006631/.codex/skills/.system/skill-creator/scripts/quick_validate.py /home/likeke/myProject/Ai-Project/.agents/skills/code-review
```

## 远端仓库

当前目标仓库：

- `https://github.com/springcloud-boot/Ai-Project.git`

本地仓库已经初始化并绑定了该远端，后续可继续提交更多项目级 skills。