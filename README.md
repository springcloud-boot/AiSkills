# AiSkills

基于 [springcloud-boot/Ai-Project](https://github.com/springcloud-boot/Ai-Project.git) 持续演进的项目级 skills 仓库，用来沉淀工作中高频、可复用的 Codex skill，目标是减少重复沟通、降低手工操作成本、提升需求开发和环境发布效率。

## 项目定位

这个仓库不是业务系统代码仓库，重点是沉淀一套可以长期复用、可直接交给团队其他成员使用的工作技能资产，主要包含：

- 标准化的 `SKILL.md`
- 为 skill 服务的检查清单、模板、说明文档
- 必要时配套的自动化脚本
- 面向团队交接的本地配置示例

当前优先服务这些日常工作场景：

- 编码前澄清需求边界，减少返工
- 把模糊需求收敛成可执行迭代
- 对代码改动做问题导向评审
- 快速为新项目建立项目级 AI 约束文档
- 通过 Jenkins + Kubernetes 自动发布测试环境

## 适合沉淀什么 Skill

适合放进本仓库的 skill，一般满足下面至少一类：

- 工作中会反复执行，且步骤稳定
- 容易因为人工遗漏导致失败
- 需要统一输入、输出和检查顺序
- 适合转交给其他同事直接复用
- 除文档外，还需要脚本或模板配套

不建议放入本仓库的内容：

- 临时一次性脚本
- 强依赖个人本地路径且无法抽象的流程
- 含明文敏感信息的文件
- 与具体业务代码强绑定、无法复用的说明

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
│           ├── local/
│           ├── references/
│           └── scripts/
├── AGENTS.md
├── PROJECT_AGENT_GUIDE.md
└── README.md
```

## 当前 Skills

### `clarify-before-build`

用于在编码前先冻结需求边界，避免“边做边猜”。

适合场景：

- 需求里仍有会改变实现方向的阻塞问题
- 变更跨模块、跨仓库，返工成本高
- 接口形态、兼容性承诺、灰度或回滚策略需要先确认

内置内容：

- `SKILL.md`：阻塞问题澄清与需求冻结流程
- `references/blocking-checklist.md`：开发前阻塞项清单
- `references/freeze-template.md`：冻结后的实现确认模板

### `requirement-iteration`

用于把模糊输入收敛成可执行迭代方案。

适合场景：

- 需求还不够清晰，需要先拆范围、非目标、风险和验收标准
- 需要先做方案梳理，再决定是否进入编码
- 希望把大需求拆成多个可合并、可验证的小迭代

内置内容：

- `SKILL.md`：需求迭代工作流
- `references/iteration-template.md`：标准迭代输出模板
- `references/readiness-checklist.md`：编码前检查清单

### `project-rules-bootstrap`

用于先扫描当前仓库，再生成或刷新项目级 AI 约束和交接文档。

适合场景：

- 新仓库需要快速建立 `AGENTS.md + docs/agent/*.md`
- 现有规则文档过时，需要按当前代码重新取证刷新
- 希望减少“靠命名猜职责”，把约束建立在真实扫描结果上

内置内容：

- `SKILL.md`：先扫描、先计划、再落盘的工作流
- `references/evidence-scan-checklist.md`：仓库取证检查清单
- `references/*-template.md`：项目文档模板
- `scripts/scan_repo_basics.sh`：基础仓库扫描脚本
- `scripts/init_layout.sh`：初始化 `docs/agent` 目录结构

### `code-review`

用于做问题导向的代码评审，优先识别 bug、回归、兼容性和测试缺口。

适合场景：

- 审查本地改动、提交、PR 或补丁
- 用户明确要求 review、风险判断或合并前质量把关
- 需要统一严重级别判断和评审输出格式

内置内容：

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

内置内容：

- `SKILL.md`：发布流程与输出规则
- `references/project-map.json`：项目与工作负载映射
- `references/project-map.example.json`：可转交配置示例
- `references/setup.md`：环境变量与执行前准备
- `references/manual-kuboard-checklist.md`：无法自动部署时的手工兜底步骤
- `references/jenkins-troubleshooting.md`：常见 Jenkins 构建失败诊断
- `scripts/release_test_env.py`：Jenkins 触发、镜像提取和可选 kubectl 部署脚本
- `scripts/run_release.sh`：推荐入口脚本
- `scripts/bootstrap_optional_tools.sh`：可选诊断依赖自举

## 推荐使用方式

在 Codex 中显式提到 skill 名称即可触发，例如：

- `使用 $clarify-before-build 先把阻塞问题问清楚，再进入开发`
- `使用 $project-rules-bootstrap 先扫描当前仓库，再生成编码约束文档`
- `使用 $requirement-iteration 把这个想法拆成可交付的需求迭代`
- `使用 $code-review 评审这个改动，重点找 bug 和回归风险`
- `使用 $test-env-release 发布 channel-center 的 origin/pro 到测试环境`

项目级约束见 `AGENTS.md` 与 `PROJECT_AGENT_GUIDE.md`。

## 给别人复用时怎么交付

这个仓库可以直接发给其他同事使用，但要区分“可提交内容”和“本地私有配置”。

建议交付步骤：

1. 让对方 clone 这个仓库。
2. 按需配置 skill 的本地私有文件，不要把账号密码提交进仓库。
3. 先执行结构校验，确认 skill 可用。
4. 再在 Codex 中按 skill 名称直接调用。

以 `test-env-release` 为例，建议这样交付：

- 复制 `./.agents/skills/test-env-release/local/test-env-release.env.example`
- 本地另存为 `./.agents/skills/test-env-release/local/test-env-release.env`
- 按 `references/setup.md` 填写 Jenkins、Kuboard、kubectl 等本地配置
- 如需项目映射，可参考 `references/project-map.example.json`

## 敏感信息约束

仓库默认不提交明文敏感信息。

当前约束：

- `test-env-release/local/test-env-release.env` 只保留在本地
- `.runtime/` 等运行期产物不入库
- 账号、密码、token 应通过本地私有配置注入

如果后续新增其他 skill 需要依赖外部账号或密钥，也应遵循相同模式：仓库只保留示例文件和说明文档，不保留真实凭据。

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

当前远端仓库：

- `https://github.com/springcloud-boot/Ai-Project.git`

本地仓库已绑定该远端，可继续在此基础上沉淀更多项目级 skills，用于团队协作和工作效率提升。
