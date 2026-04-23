---
name: apifox-crud
description: Manage Apifox HTTP API documents through the Apifox Open API. Use when Codex needs to create, import, query, update, find, or delete Apifox endpoints after the user provides an Apifox access token and project ID.
---

# Apifox CRUD

## Overview

Operate Apifox HTTP API docs through the Apifox Open API instead of the web UI. This skill is for endpoint-level CRUD in a known Apifox project.

## When To Use

- The user wants to add or update Apifox interface docs directly from Codex.
- The user wants to query an interface by name, path, method, or `apiId`.
- The user wants to delete a specific Apifox interface safely.
- The user gives an `access token` and `projectId`, and manual UI work should be avoided.

## Required Inputs

- `APIFOX_ACCESS_TOKEN`: Apifox API access token.
- `APIFOX_PROJECT_ID`: target Apifox project ID.
- Optional: `APIFOX_API_BASE`, defaults to `https://api.apifox.com`.
- Optional: `APIFOX_API_VERSION`, defaults to `2024-03-28`.

Do not write tokens into repo files. Prefer environment variables or one-off command arguments.

## Workflow

### 1. Verify access before mutating

- Start with `list` against page 1 and limit 1.
- If network calls fail inside the sandbox, rerun with escalated permissions.

### 2. Read the real target first

- Before update or delete, identify the exact interface by `id`, `path`, and `method`.
- Prefer `find` with exact path or exact name, then `get` by returned `apiId`.
- Do not delete based only on fuzzy name matching.

### 3. Create or update

- For one or a few endpoints, prefer importing a minimal Postman Collection and let Apifox create or overwrite matching path+method.
- For OpenAPI specs already hosted somewhere reachable, use the OpenAPI URL import.
- Keep import payloads in temp files or target repo files that the user can inspect.

### 4. Delete safely

- Run `get` first.
- Confirm `id`, `name`, `path`, and `method`.
- Then run `delete --yes`.

## Commands

Use [scripts/apifox_http_api.py](scripts/apifox_http_api.py).

### Read

```bash
python3 scripts/apifox_http_api.py list
python3 scripts/apifox_http_api.py find --path /reserve/encrypt/queryReserveByIdOnly --method POST
python3 scripts/apifox_http_api.py get --api-id 447205489
```

### Create or update by Postman import

```bash
python3 scripts/apifox_http_api.py import-postman \
  --file /tmp/apifox-import-postman.json \
  --target-folder-id 0 \
  --endpoint-overwrite-behavior OVERWRITE_EXISTING \
  --endpoint-case-overwrite-behavior OVERWRITE_EXISTING
```

### Create or update by OpenAPI URL import

```bash
python3 scripts/apifox_http_api.py import-openapi-url \
  --url https://example.com/openapi.json \
  --target-folder-id 0 \
  --endpoint-overwrite-behavior OVERWRITE_EXISTING \
  --endpoint-case-overwrite-behavior OVERWRITE_EXISTING
```

### Delete

```bash
python3 scripts/apifox_http_api.py delete --api-id 447205489 --yes
```

## Output Rules

- After each mutation, report `projectId`, target interface identity, and the Apifox response counters or delete result.
- For delete, explicitly state the removed `apiId`.
- If a mutation was done through import, mention the payload file path or URL used for the import.
- If a query is inconclusive because multiple endpoints share a similar name, say so and continue filtering by `path` and `method`.

## References

- Read [references/apifox-openapi-notes.md](references/apifox-openapi-notes.md) for the verified endpoints and payload shapes.
