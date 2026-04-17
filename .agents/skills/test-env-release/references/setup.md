# 环境准备

首次在新机器上执行此 skill 前，优先确认下面这些配置。目标是让别人拿到整个 skill 目录后，只填一个本地凭据文件就能直接运行。

## Jenkins 凭据

优先使用环境变量，而不是把敏感信息写入仓库：

- `TEST_ENV_JENKINS_URL`
- `TEST_ENV_JENKINS_USER`
- `TEST_ENV_JENKINS_TOKEN`
- `TEST_ENV_JENKINS_PASSWORD`
- `TEST_ENV_KUBOARD_URL`
- `TEST_ENV_KUBOARD_TOKEN`
- `TEST_ENV_RELEASE_SECRET_FILE`

脚本会优先读取 `TEST_ENV_JENKINS_TOKEN`，如果没有，再回退到 `TEST_ENV_JENKINS_PASSWORD`。

推荐做法是把凭据放到 skill 自带的本地文件里：

- 默认优先路径：`./local/test-env-release.env`
- 模板文件：`./local/test-env-release.env.example`

使用方式：

```bash
cp local/test-env-release.env.example local/test-env-release.env
```

然后按实际环境填写 `local/test-env-release.env`，不要提交该文件。

如果你不想放在 skill 目录里，也可以继续使用仓库外的本地文件：

- 回退路径：`~/.codex/memories/test-env-release.env`
- 或者通过 `TEST_ENV_RELEASE_SECRET_FILE=/path/to/file` 指定其他路径

文件格式示例：

```dotenv
TEST_ENV_JENKINS_URL=http://jenkins.example.com/
TEST_ENV_JENKINS_USER=admin
TEST_ENV_JENKINS_TOKEN=replace-with-token
TEST_ENV_KUBOARD_URL=http://kuboard.example.com/
TEST_ENV_KUBOARD_TOKEN=replace-with-kuboard-token
```

真实凭据文件不应提交到仓库。

## 项目映射

默认读取：

- `./references/project-map.json`

也可以通过环境变量覆盖：

- `TEST_ENV_RELEASE_CONFIG=/path/to/project-map.json`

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
bash scripts/run_release.sh --project channel-center --branch origin/pro
bash scripts/run_release.sh --project channel-center --branch origin/pro --deploy-mode kuboard
```

如果要直接调核心脚本，也可以：

```bash
python3 scripts/release_test_env.py --project channel-center --branch origin/pro
python3 scripts/release_test_env.py --project channel-center --branch origin/pro --deploy-mode kubectl
python3 scripts/release_test_env.py --project channel-center --branch origin/pro --deploy-mode kuboard
python3 scripts/release_test_env.py --project channel-center --branch origin/pro --allow-manual-image-trigger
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
