# Kuboard 手工兜底清单

当 Jenkins 已经打出镜像，但当前机器还不能自动执行 `kubectl` 时，可以先按下面步骤在 Kuboard 手工更新。

## 已确认信息

- 集群地址：`http://kuboard.test-new.eslink.net.cn:32080/`
- `channel-center` 当前在命名空间 `eslink`
- 工作负载类型：`StatefulSet`
- 工作负载名称：`channel-center`

## 手工更新步骤

1. 从 Jenkins 控制台日志里复制 `IMAGE_NAME=...` 的完整镜像名。
2. 登录 Kuboard。
3. 进入目标命名空间和对应工作负载。
4. 打开 `预览/编辑 YAML` 或镜像编辑入口。
5. 找到 `spec.template.spec.containers[].image`。
6. 替换成 Jenkins 输出的完整镜像。
7. 保存后观察 Pod 重建和 Ready 状态。

## 仍待补充的信息

- `channel-center` 的容器名称
- 当前机器是否能拿到可用的 `kubeconfig`
- 如果自动部署失败，团队期望的回滚动作