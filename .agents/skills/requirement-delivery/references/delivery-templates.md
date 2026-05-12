# Delivery Templates

Use these compact templates for artifacts produced by `requirement-delivery`. Keep facts, assumptions, and unknowns separate.

## Missing Requirement Intake Form

When `$requirement-delivery` is invoked without a concrete requirement, ask the user to fill this once and wait. Do not create worktrees, branches, task artifacts, tests, or code changes yet.

```markdown
请补充这次要自动开发的需求。为了减少后续人工介入，请尽量一次性填完整。

## 必填

1. 背景 / 问题
   - 现在有什么问题，或为什么要做？

2. 目标结果
   - 做完后用户或系统应该看到什么变化？

3. 期望行为 / 验收标准
   - 至少列 1 到 3 条可验证结果。

4. 影响入口
   - 接口 / 页面 / 定时任务 / MQ / 回调 / 数据 / 配置 / 第三方调用，已知哪个就写哪个。

5. 明确不做
   - 本次不希望 agent 改什么，或哪些范围不能碰？

6. 风险授权
   - 是否允许改接口契约：
   - 是否允许改数据库结构：
   - 是否允许生成迁移脚本但不执行：
   - 是否需要发布测试环境：
   - 生产发布是否必须人工确认：

## 可选但有助于减少提问

- 相关文件 / 类 / 接口 / 页面路径：
- 示例请求 / 响应 / 截图 / 日志 / 订单号：
- 兼容性要求：
- 灰度 / 回滚要求：
- 希望最大运行时间和最大修复轮次：
```

After the user responds:

- If the minimum fields are present, record missing low-risk details as assumptions and continue.
- If a required answer is still absent but would not change implementation direction, proceed on a conservative assumption.
- If the missing answer would affect architecture, interface contract, compatibility, data writes, rollout, or validation, ask only that blocking question.

## requirement.md

```markdown
# Requirement

## 原始需求

<paste or summarize the user request>

## 目标

-

## 范围

- 必须做：
- 不做：

## 约束

-

## 初始假设

-

## 需人工确认

-
```

## prd.md

```markdown
# PRD

## 需求目标

## 目标用户 / 调用方

## 用户可见行为

## 业务规则

## 输入输出

## 正常场景

## 异常场景

## 验收标准

## 非目标

## 待确认项
```

## design.md

```markdown
# Technical Design

## 当前链路

- 入口：
- 编排：
- 数据读写：
- 外部依赖：
- 异步 / 回调 / 定时任务：
- 成功后动作：
- 失败后动作：

## 修改方案

## 预计修改文件

## 接口契约影响

## 数据模型 / SQL / 迁移影响

## 配置影响

## 兼容性

## 回滚方案

## 风险与未知项
```

## test-plan.md

```markdown
# Test Plan

## 测试矩阵

| 场景 | 类型 | 预期 | 自动化方式 | 状态 |
| --- | --- | --- | --- | --- |
|  | happy path |  |  | 待写 |
|  | boundary |  |  | 待写 |
|  | failure |  |  | 待写 |
|  | regression |  |  | 待写 |

## 先写失败测试

## 自动化验证命令

## 手工验证

## 无法验证项
```

## implementation-log.md

```markdown
# Implementation Log

## 变更摘要

## 修改文件

## 关键决策

## 命令记录

## 测试结果

## 未完成项
```

## review-N.md

```markdown
# Review N

## Findings

无确认级问题 / 或按严重级别列出。

## Open Questions / Assumptions

## Validation Gaps

## Decision

pass / fix-required / blocked
```

## release-plan.md

```markdown
# Release Plan

## 上线内容

## 发布前检查

## 配置 / 数据 / 环境前置条件

## 发布步骤

## 回滚步骤

## 发布后观察

## 需要人工确认
```

## final-report.md

```markdown
# Final Report

## 结果

完成 / 阻塞 / 部分完成

## 验收标准对照

## 变更文件

## 验证记录

## Review 结论

## 未验证内容

## 风险与回滚

## 下一步
```
