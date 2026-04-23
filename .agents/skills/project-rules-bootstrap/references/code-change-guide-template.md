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
- default no-refactor-by-default during requirement delivery
- reuse before creating new helpers
- validate after changes
- explain what changed and what remains unverified
- run `git status --short`
- do not stage unrelated changes
- keep project-specific implementation notes tied to current code evidence, not generic assumptions

## Refactor Isolation Rules To Consider

- 需求实现与重构默认隔离：本次任务若是实现需求、修 bug、补字段、接链路，则默认只做完成该目标所需的最小改动。
- 不要把以下内容作为默认动作混入需求交付：
  - 大范围重命名
  - 无明确必要的提取公共层/工具层
  - 模块搬迁、目录重排、接口重塑
  - 纯风格化整理或“顺手优化”
- 如果确实需要局部重构才能安全落地：
  - 先说明阻塞点
  - 只做与阻塞点直接相关的最小重构
  - 在结果里把“需求改动”和“必要重构”分开写
- 如果只是发现可以优化的地方：
  - 不要直接改
  - 在最终结果里单独输出“重构建议 / 后续优化建议”
