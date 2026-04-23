---
name: elk-log-investigator
description: Use when the user wants to search ELK/Kibana/Elasticsearch logs to investigate orders, request chains, provider calls, retries, or failures. Read ELK credentials from /home/likeke/.codex/memories/test-env-release.env, ask the user for the target indices when they are not already provided, then query logs and produce a timestamped timeline with root cause evidence.
---

# ELK Log Investigator

Use this skill for ELK-based log tracing.

## Inputs to collect

Get these from the user or surrounding context:

- Target indices, for example `product_invoice-server*,product_invoice-aisino*`
- One or more business keys, for example `payRecordId`, `merchantOrderNo`, `fpqqlsh`, `userNo`
- A time window. Prefer exact timestamps or a tight incident window.

Do not assume index names if the user did not give them.

## Credentials

Read ELK connection settings from:

- `/home/likeke/.codex/memories/test-env-release.env`

Required variables:

- `TEST_ENV_ELK_URL`
- `TEST_ENV_ELK_USER`
- `TEST_ENV_ELK_PASSWORD`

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
  --env-file /home/likeke/.codex/memories/test-env-release.env \
  --indices 'product_invoice-server*,product_invoice-aisino*' \
  --query '"202604161542499730107691365582"' \
  --start '2026-04-22T09:30:00Z' \
  --end '2026-04-22T10:30:00Z' \
  --size 50
```

Use `--full-message` when the message body itself is the evidence.

## Reporting

Prefer this structure:

- Search scope: indices, keys, time window
- Timeline: timestamped events in order
- Confirmed root cause: the exact service and exact upstream response
- Open items: anything still requiring manual confirmation
