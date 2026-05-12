# 编码约束 Template

Use this template for `docs/agent/CODING_RULES.md`.

This file is the preferred place for always-on coding constraints that should not bloat root `AGENTS.md`.

## Suggested Sections

1. purpose and scope
2. baseline engineering behavior
3. hard constraints
4. repository-specific constraints with evidence
5. downgraded or pending items

## Hard Constraints to Consider

- no naming-based conclusions
- do not treat scan candidates as confirmed facts
- require code evidence before repository-specific claims
- downgrade uncertain items to `待核实` or `需人工确认`
- implement requirements with minimal necessary changes; do not refactor by default
- dependency injection closure: when adding a dependency field, confirm it is wired with the repository's actual mechanism before calling it

## Baseline Engineering Behavior To Consider

Include these unless the repository already has stricter equivalents:

- 先理解再编码：先读真实入口、调用链、最终执行点和验证路径；阻塞问题一次性提问，低风险不确定点记录假设后继续。
- 简洁优先：优先使用能满足需求的最小方案，复用现有机制，不提前添加抽象、框架或配置面。
- 精准修改：只改需求或确认问题要求的文件，不混入顺手重构、格式化、重命名、搬目录或接口重塑。
- 目标驱动验证：先明确验收标准，再跑最贴近改动的测试、构建、lint、smoke 或专项校验；无法执行时记录原因和风险。

## Dependency Injection Closure To Consider

For Spring / Dubbo / DI-heavy repositories, include this when backed by scan evidence:

- 新增依赖字段必须闭环：新增 `Service`、`Mapper`、`Repository`、`Client`、`Facade`、`Adapter`、`Template`、`Producer`、`Consumer` 等字段后，必须确认它通过项目真实机制完成注入或构造器绑定。
- Spring 本地 Bean 按项目既有风格使用 `@Autowired`、`@Resource`、构造器注入或其他本地约定；Dubbo / RPC facade 按项目既有风格使用 `@Reference`、`@DubboReference` 或本地封装注解。
- 不能只根据接口名判断用 Spring 还是 Dubbo；必须查同类型、同包或同调用场景的已有注入示例。
- 收尾前用搜索检查本次新增/修改文件里是否存在裸字段，例如 `private XxxService xxx;`、`private XxxMapper xxx;`、`private XxxClient xxx;`，但缺少注入注解、构造器参数或 setter 绑定。
- 如果无法确认依赖来源，标记为 `待核实`，不要把调用该字段的逻辑当作已验证。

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
