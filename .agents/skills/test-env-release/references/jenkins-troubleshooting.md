# Jenkins 常见失败诊断

当 `test-env-release` 没有顺利走完 `package -> testbp -> deploy` 时，优先按下面顺序判断。

## 1. 先区分失败阶段

- `package_*` 失败：
  - 还没有进入镜像构建
  - 优先看 Maven 编译、依赖、仓库缓存、分支代码本身
- `testbp-*` 失败：
  - 代码已经打包成功
  - 优先看 Docker 构建、镜像推送、镜像仓库认证
- 部署失败：
  - 镜像已经产出
  - 优先看 Kuboard API、工作负载配置、Pod rollout

## 2. 参数问题与代码问题要分开

先确认 Jenkins build API 里是否存在 `ParametersAction`。

- 如果没有 `ParametersAction`：
  - 说明是触发方式或参数插件兼容问题
  - 不要先怀疑业务代码
- 如果有 `ParametersAction` 且参数值正确：
  - 再看编译、依赖或镜像构建日志

## 3. 已知旧插件兼容问题

当前仓库已验证过下面这类 Jenkins 参数插件组合：

- `git-parameter`
- `JDK_Parameter_Plugin`

这类老插件在某些 Jenkins 上用 `buildWithParameters` 会丢参数或生成空参数对象。
当前 skill 已改为优先走结构化 `/build?delay=0sec` JSON 提交。

如果以后又出现：

- 参数页为空
- `ParametersAction` 缺失
- `ParametersAction.isSafeParameter` 空指针

优先回看触发方式，而不是先改项目映射。

## 4. 已知 Jenkins Location 非标准问题

有些 Jenkins 在触发 `/build?delay=0sec` 后返回的 `Location` 不是 `/queue/item/...`，而是 job URL 本身。

当前 skill 已做兼容：

- 若返回的不是 queue item，自动回退到 `lastBuild` 轮询

如果在别的环境复用这个 skill，又出现长时间卡在“等待分配 build 号”，优先检查这一点。

## 5. 常见真实失败样例

### 代码编译错误

表现：

- `package_*` 很快失败
- Maven 控制台出现 `COMPILATION ERROR`

处理：

- 直接看 Jenkins 控制台里首个编译错误
- 不要继续等 `testbp-*`

### 仓库依赖损坏

表现：

- `bad class file`
- `corrupted zip file`
- 指向 Jenkins 机器上的本地 Maven 仓库或私服缓存

处理：

- 清理损坏的 jar
- 或重新发布该依赖
- 再重新触发 package

### 镜像阶段失败

表现：

- `package_*` 成功
- `testbp-*` 失败

处理：

- 看控制台中的 Docker build / push 报错
- 核对镜像仓库连通性和认证

## 6. 建议保留的最终输出

即使发布失败，也建议保留这些信息：

- 项目名
- 分支名
- package job / build number / URL
- image job / build number / URL
- 失败阶段
- 首个有效错误

这样下次重试时可以直接对比，不必重头排查。
