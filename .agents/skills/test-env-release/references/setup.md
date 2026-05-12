# 环境准备

首次在新机器上执行此 skill 前，优先确认下面这些配置。目标是让仓库只保存通用流程和示例结构，真实测试环境地址、账号、密码、token、项目映射都放在仓库外。

## Jenkins 凭据

优先使用环境变量，而不是把敏感信息写入仓库：

- `TEST_ENV_JENKINS_URL`
- `TEST_ENV_JENKINS_USER`
- `TEST_ENV_JENKINS_TOKEN`
- `TEST_ENV_JENKINS_PASSWORD`
- `TEST_ENV_KUBOARD_URL`
- `TEST_ENV_KUBOARD_TOKEN`
- `TEST_ENV_RELEASE_SECRET_FILE`
- `TEST_ENV_RELEASE_USE_PROXY`

脚本会优先读取 `TEST_ENV_JENKINS_TOKEN`，如果没有，再回退到 `TEST_ENV_JENKINS_PASSWORD`。

默认情况下，发布脚本会忽略当前 shell 里的 `http_proxy`、`https_proxy`、`all_proxy` 及其大写形式，避免 Jenkins、Kuboard 或 Kubernetes 内网地址被本地代理转发后返回 403 或连接失败。如果某个环境确实必须通过代理访问，显式设置：

```bash
TEST_ENV_RELEASE_USE_PROXY=1 bash scripts/run_release.sh --project <project> --branch <branch>
```

推荐做法是把凭据放到仓库外的本地文件里：

- 默认路径：`$HOME/.codex/memories/test-env-release.env`
- 或者通过 `TEST_ENV_RELEASE_SECRET_FILE=/path/to/file` 指定其他仓库外文件

文件格式示例：

```dotenv
TEST_ENV_JENKINS_URL=http://jenkins.example.com/
TEST_ENV_JENKINS_USER=admin
TEST_ENV_JENKINS_TOKEN=replace-with-token
TEST_ENV_KUBOARD_URL=http://kuboard.example.com/
TEST_ENV_KUBOARD_TOKEN=replace-with-kuboard-token
TEST_ENV_RELEASE_CONFIG=/absolute/path/outside/repo/project-map.json
# Optional: keep shell proxy variables instead of bypassing them.
# TEST_ENV_RELEASE_USE_PROXY=1
```

真实凭据文件不应提交到仓库。

## 项目映射

默认读取外部 env 中的：

- `TEST_ENV_RELEASE_CONFIG=/path/to/project-map.json`

如果没有设置 `TEST_ENV_RELEASE_CONFIG`，脚本默认读取仓库外的：

- `$HOME/.codex/memories/test-env-project-map.json`

仓库内的 `./references/project-map.json` 仅保留占位结构，不保存真实项目名、Jenkins job、K8s workload 或历史构建备注。

新增或补齐项目映射时，只能修改 `TEST_ENV_RELEASE_CONFIG` 指向的外部 JSON 文件；未显式指定时，修改 `$HOME/.codex/memories/test-env-project-map.json`。不要把真实项目映射补到 skill 自己的 `references/` 目录。

也可以用 `TEST_ENV_RELEASE_PROJECT_OVERRIDES_JSON` 在 env 文件里补充少量项目映射；值必须是 JSON 对象。

## Kubernetes 访问

当前版本优先使用 `kubectl` 自动部署，而不是直接操作 Kuboard 页面。

建议准备：

- `KUBECONFIG`
- 或者当前 shell 已经能直接执行 `kubectl`
- 或者可用的 `TEST_ENV_KUBOARD_URL` 与 `TEST_ENV_KUBOARD_TOKEN`

如果没有 `kubectl` 访问能力，脚本仍然可以完成：

- 触发 Jenkins 打镜像
- 在已确认 Kuboard token 可用时，通过 Kuboard `/k8s-api` 自动更新工作负载
- 如果连 Kuboard API 也没有，再输出待部署镜像与剩余阻塞项

## 推荐调用方式

优先用 skill 自带入口，而不是直接手工拼 Python 命令：

```bash
bash scripts/run_release.sh --project <project> --branch <branch>
bash scripts/run_release.sh --project <project> --branch <branch> --deploy-mode kuboard
```

如果要直接调核心脚本，也可以：

```bash
python3 scripts/release_test_env.py --project <project> --branch <branch>
python3 scripts/release_test_env.py --project <project> --branch <branch> --deploy-mode kubectl
python3 scripts/release_test_env.py --project <project> --branch <branch> --deploy-mode kuboard
python3 scripts/release_test_env.py --project <project> --branch <branch> --allow-manual-image-trigger
```

## 可选依赖自举

主发布流程当前不依赖 `jenkins-cli`。核心脚本只需要：

- `python3`
- 可选的 `kubectl`
- 或者可用的 Kuboard API 凭据

如果别人需要补齐诊断工具，例如：

- skill 内部的便携 Java 17
- `jenkins-cli.jar`

可执行：

```bash
bash scripts/bootstrap_optional_tools.sh
```

下载结果会放在：

- `./.runtime/jre17`
- `./.runtime/jenkins-cli.jar`

这些文件只存在于 skill 目录内，不会修改系统默认 JDK。
