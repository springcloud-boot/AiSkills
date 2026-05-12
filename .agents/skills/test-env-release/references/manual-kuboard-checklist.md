# Kuboard 手工兜底清单

当 Jenkins 已经打出镜像，但当前机器还不能自动执行 `kubectl`，或 Kuboard API 自动更新受阻时，可以先按下面步骤手工更新。

## 执行前先确认

- Jenkins 已成功输出 `IMAGE_NAME=...`
- 目标项目在外部 `TEST_ENV_RELEASE_CONFIG` 指向的 project map 中已确认：
  - `namespace`
  - `workload_type`
  - `workload_name`
  - `container_name`
- Kuboard 地址可访问

## 手工更新步骤

1. 从 Jenkins 控制台日志里复制 `IMAGE_NAME=...` 的完整镜像名。
2. 登录 Kuboard。
3. 进入目标命名空间。
4. 打开目标工作负载：
   - `Deployment` 或 `StatefulSet`
5. 打开 `预览/编辑 YAML` 或镜像编辑入口。
6. 找到 `spec.template.spec.containers[].image`。
7. 只替换目标容器的镜像，不要误改其他容器。
8. 保存后观察 Pod 重建和 Ready 状态。

## 建议同时记录

- 项目名
- 分支名
- Jenkins build URL
- 最终镜像名
- Kuboard 中实际修改的 workload

## 常见检查项

- Pod 是否已经拉到新镜像
- `Ready` 是否恢复
- `currentRevision` / `updateRevision` 是否一致
- 若是多容器工作负载，是否改对了容器

## 仍待人工确认的项

- 当前机器是否应补充 `kubectl` 访问，而不是长期依赖手工更新
- 如果自动部署失败，团队期望的回滚动作
