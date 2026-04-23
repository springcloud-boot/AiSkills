# Session B Review Output Template

> 目的：基于 handoff、diff 和真实代码链路做第二视角 review。
>
> 使用原则：
> - `findings` 里只能放已确认问题
> - 未追实的线索放到 `open questions / assumptions`
> - 如果没有已确认问题，也要明确写 `未发现已确认缺陷`

## Findings

按严重级别从高到低列出。每条建议至少包含：

- 严重级别：
- 置信度：
- 文件与行号：
- 触发条件：
- 影响面：
- 为什么当前实现不安全：

## Open Questions / Assumptions

- 待核实的执行链路：
- 需要补证据的问题：
- 需人工确认的业务 / 环境事实：
- 未覆盖但值得继续追的风险点：

## Brief Summary

- 是否发现已确认缺陷：
- 已运行或已提供的验证证据：
- 剩余风险 / 测试缺口：

## Optional Reviewer Notes

- 建议追加验证的命令：
- 如需返工，建议先改的入口：
