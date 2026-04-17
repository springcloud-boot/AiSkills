# AiSkills

项目级 skills 仓库，集中沉淀开发协作中可复用的 Codex 技能，优先服务需求澄清、需求迭代、代码评审、测试环境发布和后续团队协作扩展。

## 目录结构

```text
Ai-Project/
├── .agents/
│   └── skills/
│       ├── clarify-before-build/
│       │   ├── SKILL.md
│       │   ├── agents/openai.yaml
│       │   └── references/
│       ├── project-rules-bootstrap/
│       │   ├── SKILL.md
│       │   ├── agents/openai.yaml
│       │   ├── references/
│       │   └── scripts/
│       ├── requirement-iteration/
│       │   ├── SKILL.md
│       │   ├── agents/openai.yaml
│       │   └── references/
│       ├── code-review/
│       │   ├── SKILL.md
│       │   ├── agents/openai.yaml
│       │   └── references/
│       └── test-env-release/
│           ├── SKILL.md
│           ├── agents/openai.yaml
│           ├── references/
│           └── scripts/
├── AGENTS.md
├── PROJECT_AGENT_GUIDE.md
└── README.md
```

## 当前 Skills

### `clarify-before-build`

用于在编码前先冻结需求边界，适合这些场景：

- 需求里仍有会改变实现方向的阻塞问题
- 变更跨模块、跨仓库，返工成本高
- 接口形态、兼容性承诺、灰度或回滚策略需要先确认
- 希望先把问题一次性问清楚，再开始开发

Skill 内置内容：

- `SKILL.md`：阻塞问题批量澄清与需求冻结流程
- `references/blocking-checklist.md`：开发前阻塞项清单
- `references/freeze-template.md`：冻结后的实现确认模板

### `requirement-iteration`

用于把模糊输入收敛成可执行迭代方案，适合以下场景：

- 需求还不够清晰，需要先拆范围、非目标、风险和验收标准
- 需要先做一轮方案梳理，再决定是否进入编码
- 希望把一个大需求拆成多个可合并、可验证的小迭代

Skill 内置内容：

- `SKILL.md`：需求迭代工作流
- `references/iteration-template.md`：标准迭代输出模板
- `references/readiness-checklist.md`：编码前检查清单

### `project-rules-bootstrap`

用于先扫描当前仓库代码和文档，再生成或刷新项目级 AI 编码约束，适合这些场景：

- 想为一个新仓库快速建立 `AGENTS.md + docs/agent/*.md` 结构
- 现有项目规则文档过时，需要按当前代码重新取证后刷新
- 希望减少“靠文件名猜规则”，把编码约束建立在真实代码扫描结果上

Skill 内置内容：

- `SKILL.md`：先扫描、先出计划、再落盘的工作流
- `references/evidence-scan-checklist.md`：仓库取证检查清单
- `references/*-template.md`：各类 routed docs 模板
- `scripts/scan_repo_basics.sh`：基础仓库扫描脚本
- `scripts/init_layout.sh`：初始化 `docs/agent` 目录结构

### `code-review`

用于做问题导向的代码评审，重点关注缺陷、回归、兼容性、测试缺口和上线风险，适合以下场景：

- 审查本地改动、提交、PR 或补丁
- 用户明确要求 review、风险判断或合并前质量把关
- 需要统一严重级别判断和评审输出格式

Skill 内置内容：

- `SKILL.md`：评审工作流与输出要求
- `references/severity-rubric.md`：P0-P3 严重级别判断
- `references/review-checklist.md`：代码评审检查清单

### `test-env-release`

用于按“项目名 + 分支”触发 Jenkins 测试镜像构建，并在具备 `kubectl` 访问能力时自动更新测试环境工作负载。

当前已确认规则：

- Jenkins 镜像任务命名规则：`testbp-{project}`
- Jenkins 打包任务命名规则通常为：`package_{project}`
- 旧参数插件场景优先走结构化 `/build?delay=0sec` JSON 提交
- Jenkins 控制台会输出 `IMAGE_NAME=...`，脚本会自动提取
- 已确认项目映射：
  - `channel-center`
  - `engineering-server`
  - `push-server`

Skill 内置内容：

- `SKILL.md`：发布流程与输出规则
- `references/project-map.json`：项目与工作负载映射
- `references/project-map.example.json`：可转交配置示例
- `references/setup.md`：环境变量与执行前准备
- `references/manual-kuboard-checklist.md`：无法自动部署时的手工兜底步骤
- `references/jenkins-troubleshooting.md`：常见 Jenkins 构建失败诊断
- `scripts/release_test_env.py`：Jenkins 触发、镜像提取和可选 kubectl 部署脚本
- `scripts/run_release.sh`：推荐入口脚本
- `scripts/bootstrap_optional_tools.sh`：可选诊断依赖自举

## 使用方式

在 Codex 中显式提到 skill 名称即可触发，例如：

- `使用 $clarify-before-build 先把阻塞问题问清楚，再进入开发`
- `使用 $project-rules-bootstrap 先扫描当前仓库，再生成编码约束文档`
- `使用 $requirement-iteration 把这个想法拆成可交付的需求迭代`
- `使用 $code-review 评审这个改动，重点找 bug 和回归风险`
- `使用 $test-env-release 发布 channel-center 的 origin/pro 到测试环境`

项目级规则见 `AGENTS.md` 与 `PROJECT_AGENT_GUIDE.md`。

## 新增或修改 Skill 的约定

- 统一放在 `./.agents/skills/<skill-name>/`
- `SKILL.md` 保持精炼，细节优先放入 `references/`
- 仅在确有必要时再添加 `scripts/` 或 `assets/`
- 新增或修改后先做结构校验，再决定是否继续扩展

## 校验命令

```bash
python3 /mnt/c/Users/G006631/.codex/skills/.system/skill-creator/scripts/quick_validate.py /home/likeke/myProject/Ai-Project/.agents/skills/clarify-before-build
python3 /mnt/c/Users/G006631/.codex/skills/.system/skill-creator/scripts/quick_validate.py /home/likeke/myProject/Ai-Project/.agents/skills/project-rules-bootstrap
python3 /mnt/c/Users/G006631/.codex/skills/.system/skill-creator/scripts/quick_validate.py /home/likeke/myProject/Ai-Project/.agents/skills/requirement-iteration
python3 /mnt/c/Users/G006631/.codex/skills/.system/skill-creator/scripts/quick_validate.py /home/likeke/myProject/Ai-Project/.agents/skills/code-review
python3 /mnt/c/Users/G006631/.codex/skills/.system/skill-creator/scripts/quick_validate.py /home/likeke/myProject/Ai-Project/.agents/skills/test-env-release
```

## 远端仓库

当前目标仓库：

- `https://github.com/springcloud-boot/Ai-Project.git`

本地仓库已经初始化并绑定了该远端，后续可继续提交更多项目级 skills。
