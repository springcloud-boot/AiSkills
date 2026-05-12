# CODE_CHANGE_GUIDE Template

Use this template when the repository needs a routed doc for implementation workflow.

## Suggested Sections

1. applicable scenarios
2. code-change default workflow
3. validation and test expectations
4. post-code self-review checklist
5. quality and text requirements
6. Git and staging requirements
7. document archival rules

## Minimum Rules to Consider

- understand the real code path before editing
- minimal safe change
- default no-refactor-by-default during requirement delivery
- reuse before creating new helpers
- keep the implementation as simple as the requirement allows
- make targeted edits only
- validate after changes
- validate against acceptance criteria, not only against "tests pass"
- close dependency injection for any new service, mapper, client, facade, or RPC field
- perform a post-code self-review before final output
- explain what changed and what remains unverified
- run `git status --short`
- do not stage unrelated changes
- keep project-specific implementation notes tied to current code evidence, not generic assumptions
- when the repository has no stronger convention, archive requirement documents under `doc/requirements/` by requirement instead of flat under `doc/`

## Baseline Code Change Workflow To Consider

1. 先理解
   - 找真实入口、核心编排、最终执行点和验证方式。
   - 不因类名、目录名、方法名、SQL 名称直接下结论。
   - 低风险缺口记录为假设；会影响架构、接口、兼容性、数据写入、发布或验证的问题才阻塞提问。

2. 再最小实现
   - 选择能满足验收标准的最小安全改动。
   - 优先复用已有校验、Service、Repository、配置、插件或工具。
   - 不为未来可能需求提前扩展。

3. 精准落地
   - 不改无关文件。
   - 不混入格式化、重命名、搬迁、抽象提取或目录重排。
   - 新增依赖字段时，同步完成注入闭环；Spring 本地 Bean、Dubbo/RPC facade、Mapper/Repository 要按项目已有方式接入。
   - 如果必要重构是阻塞项，先说明原因，并把需求改动和必要重构分开记录。

4. 验证闭环
   - 跑最贴近改动的自动化验证。
   - 对新增依赖执行一次本地搜索：确认没有新增裸 `private XxxService/XxxMapper/XxxClient/XxxFacade/...` 字段缺少注入注解、构造器绑定或项目约定的装配方式。
   - 失败时先定位是产品行为、测试问题还是环境问题。
   - 无法验证时记录命令、失败原因、影响范围和人工确认项。

## Dependency Injection Closure Check To Consider

- 当代码新增或复制 `Service`、`Mapper`、`Repository`、`Client`、`Facade`、`Adapter`、`Template`、`Producer`、`Consumer` 字段时，必须同时确认装配方式。
- Spring Bean：沿用项目既有 `@Autowired`、`@Resource`、构造器注入或配置类注入方式。
- Dubbo / RPC 接口：沿用项目既有 `@Reference`、`@DubboReference` 或封装注解；不能用普通 Spring 注入替代，除非代码证明确实如此。
- Mapper / Repository：确认 mapper scan、接口代理或 repository 注解是否覆盖该类型。
- 收尾搜索建议：查同接口已有用法，再查本次变更文件中是否出现没有注解/构造器绑定的裸依赖字段。
- 如果只能确认字段声明，不能确认容器装配，则该链路必须标为 `待核实`，不得声称已回归。

## Post-Code Self-Review Checklist To Consider

Before final output after code changes, inspect the actual diff and check:

- 新增依赖字段：是否已按项目真实机制完成 `@Autowired`、`@Resource`、构造器注入、`@Reference`、`@DubboReference`、Mapper 扫描或本地注册。
- 新增入口或复制入口：是否已确认请求参数、鉴权上下文、异常处理、返回包装和日志切面符合原链路。
- 新增数据读写：是否已确认 insert/update/select 的最终 SQL、事务边界、默认值和兼容性。
- 新增外部调用或异步动作：是否已确认 RPC/HTTP/MQ/定时任务的装配、超时、异常降级和重试影响。
- 新增配置 key：是否已确认配置来源、默认值、本地/测试/生产差异；无法确认则标 `待核实`。
- 验证声明：只有完成真实调用链和关键落点检查后，才能写“已验证”；否则写明未验证项和人工确认点。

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

## Requirement Document Archival Rules To Consider

- 按需求建目录，不按文档类型平铺。
- 推荐路径：`doc/requirements/<year>/REQ-YYYYMMDD-topic/`
- 单个需求目录下至少包括：
  - `README.md`
  - `PRD.md`
  - `TECH_DESIGN.md`
- 原始材料统一放在 `raw/`
- 总索引建议放在：`doc/requirements/INDEX.md`
- 如果仓库已经有更强的项目级文档归档约定，优先保留，不强制覆盖
