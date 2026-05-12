---
name: test-elk-log-investigator
description: Use when the user wants to search test-environment ELK/Kibana/Elasticsearch logs to investigate orders, request chains, provider calls, retries, or failures. Read test ELK connection settings from $HOME/.codex/memories/test-env-release.env, ask the user for the target indices when they are not already provided, then query logs and produce a timestamped timeline with root cause evidence.
---

# Test ELK Log Investigator

Use this skill for the test environment configured in `$HOME/.codex/memories/test-env-release.env`.

这是测试环境专用 skill：

- 只允许使用外部 env 文件中配置的测试 Kibana 主机
- 禁止混用生产或其他非测试地址
- 当前测试环境的 Kibana Console 地址必须从 `TEST_ENV_ELK_URL` 读取
- 实际搜索请求走同一台测试 Kibana 主机的 `/elasticsearch/<index>/_search` 代理

## Inputs to collect

Get these from the user or surrounding context:

- Target indices, for example `product_invoice-server*,product_invoice-aisino*`
- One or more business keys, for example `payRecordId`, `merchantOrderNo`, `fpqqlsh`, `userNo`
- A time window. Prefer exact timestamps or a tight incident window.

Do not assume index names if the user did not give them.
如果用户只给了服务名而没有给索引，可先建议测试环境常见模式 `k8s_test_<service>-*`，但要标明这是测试环境索引约定，不是通用规则。

## Credentials

Read ELK connection settings from the external env file:

- `$HOME/.codex/memories/test-env-release.env`

Required variables:

- `TEST_ENV_ELK_URL`
- `TEST_ENV_ELK_USER`
- `TEST_ENV_ELK_PASSWORD`
- `TEST_ENV_ELK_REQUIRED_HOST` or `TEST_ENV_ELK_ALLOWED_HOST` when host pinning is required

`TEST_ENV_ELK_URL` 推荐直接保存测试 Kibana Console 地址，不要把真实地址写进 skill 文件。

如果测试环境当前无需 Basic Auth，`TEST_ENV_ELK_USER` 和 `TEST_ENV_ELK_PASSWORD` 可以同时留空。

Do not hardcode credentials in commands or in output when the env file is available.

## Default workflow

1. Search the provided indices by the most stable business key in ascending timestamp order.
2. Extract secondary identifiers from the hits, such as merchant order number, provider流水号, account username, or callback transaction id.
3. Pivot with focused follow-up searches around those identifiers.
4. Separate these log types:
   - Entry and validation logs
   - Internal service-to-service calls
   - Provider request and provider response logs
   - Retry, remake, polling, and callback/backfill logs
5. Build a short timeline with concrete timestamps.
6. State the confirmed failure point and include the raw upstream error payload when available.

## Tooling

Use the bundled script:

- `scripts/elk_search.py`

Example:

```bash
python3 scripts/elk_search.py \
  --env-file "$HOME/.codex/memories/test-env-release.env" \
  --indices 'k8s_test_<service>-*' \
  --query '"business-key" and "error"' \
  --start '<UTC start>' \
  --end '<UTC end>' \
  --size 50
```

Use `--full-message` when the message body itself is the evidence.

脚本会自动把 `and/or/not` 规范成 Elasticsearch `query_string` 需要的大写布尔操作符，避免把它们误当普通词。

## Reporting

Prefer this structure:

- Search scope: indices, keys, time window
- Timeline: timestamped events in order
- Confirmed root cause: the exact service and exact upstream response
- Open items: anything still requiring manual confirmation
