# Apifox OpenAPI Notes

These notes capture the endpoints and payload shapes verified during live use on April 21, 2026.

## Verified HTTP API endpoints

- List interfaces:
  - `GET /api/v1/projects/{projectId}/http-apis?limit={n}&page={n}`
- Get one interface:
  - `GET /api/v1/projects/{projectId}/http-apis/{apiId}`
- Delete one interface:
  - `DELETE /api/v1/projects/{projectId}/http-apis/{apiId}`
- Import Postman Collection:
  - `POST /v1/projects/{projectId}/import-postman-collection`
- Import OpenAPI by URL:
  - `POST /v1/projects/{projectId}/import-openapi`

All calls used:

- `Authorization: Bearer <token>`
- `X-Apifox-Api-Version: 2024-03-28`

## Postman import payload

The `input` field is a stringified Postman Collection JSON document.

```json
{
  "input": "{\"info\":{\"name\":\"Example Collection\",\"schema\":\"https://schema.getpostman.com/json/collection/v2.1.0/collection.json\"},\"item\":[]}",
  "options": {
    "targetEndpointFolderId": 0,
    "endpointOverwriteBehavior": "OVERWRITE_EXISTING",
    "endpointCaseOverwriteBehavior": "OVERWRITE_EXISTING",
    "updateFolderOfChangedEndpoint": false
  }
}
```

## OpenAPI import payload

Use a reachable URL instead of local file content when relying on the verified shape.

```json
{
  "input": {
    "url": "https://example.com/openapi.json"
  },
  "options": {
    "targetEndpointFolderId": 0,
    "endpointOverwriteBehavior": "OVERWRITE_EXISTING",
    "endpointCaseOverwriteBehavior": "OVERWRITE_EXISTING",
    "updateFolderOfChangedEndpoint": false
  }
}
```

## Safe deletion pattern

1. `find` or `list` to identify the candidate interface.
2. `get` by `apiId` to confirm `name`, `path`, and `method`.
3. Only then call `delete`.

If multiple interfaces share one name, treat the result as ambiguous until `path` and `method` are also matched.
