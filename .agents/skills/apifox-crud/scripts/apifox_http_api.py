#!/usr/bin/env python3
"""
Apifox HTTP API helper.

Supports querying, deleting, and importing Apifox HTTP API docs by using the
Apifox Open API directly.
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


DEFAULT_BASE_URL = "https://api.apifox.com"
DEFAULT_API_VERSION = "2024-03-28"


class ApiError(RuntimeError):
    def __init__(self, status, body):
        self.status = status
        self.body = body
        super().__init__(f"Apifox API request failed: HTTP {status}")


def load_settings(args):
    token = args.token or os.environ.get("APIFOX_ACCESS_TOKEN")
    project_id = args.project_id or os.environ.get("APIFOX_PROJECT_ID")
    base_url = (args.base_url or os.environ.get("APIFOX_API_BASE") or DEFAULT_BASE_URL).rstrip("/")
    api_version = args.api_version or os.environ.get("APIFOX_API_VERSION") or DEFAULT_API_VERSION

    if not token:
        raise SystemExit("Missing access token. Use --token or APIFOX_ACCESS_TOKEN.")
    if not project_id:
        raise SystemExit("Missing project ID. Use --project-id or APIFOX_PROJECT_ID.")
    return token, str(project_id), base_url, api_version


def request_json(method, url, token, api_version, payload=None):
    headers = {
        "Authorization": f"Bearer {token}",
        "X-Apifox-Api-Version": api_version,
    }
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        try:
            body = json.loads(raw) if raw else None
        except json.JSONDecodeError:
            body = {"raw": raw}
        raise ApiError(exc.code, body)


def print_json(data):
    print(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=False))


def print_items(items):
    for item in items:
        method = str(item.get("method", "")).upper()
        print(
            "{id}\t{method}\t{path}\t{name}".format(
                id=item.get("id"),
                method=method,
                path=item.get("path"),
                name=item.get("name"),
            )
        )


def build_import_options(args):
    return {
        "targetEndpointFolderId": args.target_folder_id,
        "endpointOverwriteBehavior": args.endpoint_overwrite_behavior,
        "endpointCaseOverwriteBehavior": args.endpoint_case_overwrite_behavior,
        "updateFolderOfChangedEndpoint": args.update_folder_of_changed_endpoint,
    }


def list_http_apis(args):
    token, project_id, base_url, api_version = load_settings(args)
    query = urllib.parse.urlencode({"limit": args.limit, "page": args.page})
    url = f"{base_url}/api/v1/projects/{project_id}/http-apis?{query}"
    _, body = request_json("GET", url, token, api_version)
    items = body.get("data", []) if body else []
    if args.output == "summary":
        print_items(items)
    else:
        print_json(body)


def matches(item, args):
    name = item.get("name") or ""
    path = item.get("path") or ""
    method = (item.get("method") or "").upper()
    if args.name and args.name not in name:
        return False
    if args.exact_name and name != args.exact_name:
        return False
    if args.path and args.path not in path:
        return False
    if args.exact_path and path != args.exact_path:
        return False
    if args.method and method != args.method.upper():
        return False
    return True


def find_http_apis(args):
    token, project_id, base_url, api_version = load_settings(args)
    matched = []
    for page in range(1, args.max_pages + 1):
        query = urllib.parse.urlencode({"limit": args.limit, "page": page})
        url = f"{base_url}/api/v1/projects/{project_id}/http-apis?{query}"
        _, body = request_json("GET", url, token, api_version)
        items = body.get("data", []) if body else []
        if not items:
            break
        matched.extend(item for item in items if matches(item, args))

    if args.output == "summary":
        print_items(matched)
    else:
        print_json(matched)


def get_http_api(args):
    token, project_id, base_url, api_version = load_settings(args)
    url = f"{base_url}/api/v1/projects/{project_id}/http-apis/{args.api_id}"
    _, body = request_json("GET", url, token, api_version)
    print_json(body)


def delete_http_api(args):
    token, project_id, base_url, api_version = load_settings(args)
    get_url = f"{base_url}/api/v1/projects/{project_id}/http-apis/{args.api_id}"
    _, current = request_json("GET", get_url, token, api_version)
    target = current.get("data", {}) if current else {}

    if not args.yes:
        print_json(
            {
                "message": "Deletion requires --yes. Verified target shown below.",
                "projectId": project_id,
                "target": {
                    "id": target.get("id"),
                    "name": target.get("name"),
                    "method": target.get("method"),
                    "path": target.get("path"),
                },
            }
        )
        raise SystemExit(2)

    delete_url = f"{base_url}/api/v1/projects/{project_id}/http-apis/{args.api_id}"
    _, body = request_json("DELETE", delete_url, token, api_version)
    print_json(
        {
            "projectId": project_id,
            "deletedApiId": args.api_id,
            "target": {
                "name": target.get("name"),
                "method": target.get("method"),
                "path": target.get("path"),
            },
            "response": body,
        }
    )


def import_postman(args):
    token, project_id, base_url, api_version = load_settings(args)
    collection_text = Path(args.file).read_text(encoding="utf-8")
    payload = {
        "input": collection_text,
        "options": build_import_options(args),
    }
    url = f"{base_url}/v1/projects/{project_id}/import-postman-collection"
    _, body = request_json("POST", url, token, api_version, payload)
    print_json(
        {
            "projectId": project_id,
            "importType": "postman-collection",
            "sourceFile": str(Path(args.file).resolve()),
            "response": body,
        }
    )


def import_openapi_url(args):
    token, project_id, base_url, api_version = load_settings(args)
    payload = {
        "input": {
            "url": args.url,
        },
        "options": build_import_options(args),
    }
    url = f"{base_url}/v1/projects/{project_id}/import-openapi"
    _, body = request_json("POST", url, token, api_version, payload)
    print_json(
        {
            "projectId": project_id,
            "importType": "openapi-url",
            "sourceUrl": args.url,
            "response": body,
        }
    )


def add_common(parser):
    parser.add_argument("--token", help="Apifox access token. Defaults to APIFOX_ACCESS_TOKEN.")
    parser.add_argument("--project-id", help="Apifox project ID. Defaults to APIFOX_PROJECT_ID.")
    parser.add_argument("--base-url", help="Apifox API base URL. Defaults to APIFOX_API_BASE or https://api.apifox.com.")
    parser.add_argument("--api-version", help="Apifox API version header. Defaults to APIFOX_API_VERSION or 2024-03-28.")


def add_import_options(parser):
    parser.add_argument("--target-folder-id", type=int, default=0)
    parser.add_argument("--endpoint-overwrite-behavior", default="OVERWRITE_EXISTING")
    parser.add_argument("--endpoint-case-overwrite-behavior", default="OVERWRITE_EXISTING")
    parser.add_argument("--update-folder-of-changed-endpoint", action="store_true")


def build_parser():
    parser = argparse.ArgumentParser(description="Operate Apifox HTTP APIs through the Apifox Open API.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list", help="List HTTP APIs in one Apifox project page.")
    add_common(list_parser)
    list_parser.add_argument("--limit", type=int, default=100)
    list_parser.add_argument("--page", type=int, default=1)
    list_parser.add_argument("--output", choices=["summary", "json"], default="summary")
    list_parser.set_defaults(func=list_http_apis)

    find_parser = subparsers.add_parser("find", help="Find HTTP APIs by name, path, and method across pages.")
    add_common(find_parser)
    find_parser.add_argument("--name", help="Substring match for name.")
    find_parser.add_argument("--exact-name", help="Exact match for name.")
    find_parser.add_argument("--path", help="Substring match for path.")
    find_parser.add_argument("--exact-path", help="Exact match for path.")
    find_parser.add_argument("--method", help="HTTP method filter, for example POST.")
    find_parser.add_argument("--limit", type=int, default=100)
    find_parser.add_argument("--max-pages", type=int, default=10)
    find_parser.add_argument("--output", choices=["summary", "json"], default="summary")
    find_parser.set_defaults(func=find_http_apis)

    get_parser = subparsers.add_parser("get", help="Get one HTTP API by apiId.")
    add_common(get_parser)
    get_parser.add_argument("--api-id", required=True, type=int)
    get_parser.set_defaults(func=get_http_api)

    delete_parser = subparsers.add_parser("delete", help="Delete one HTTP API by apiId.")
    add_common(delete_parser)
    delete_parser.add_argument("--api-id", required=True, type=int)
    delete_parser.add_argument("--yes", action="store_true", help="Required to perform the delete.")
    delete_parser.set_defaults(func=delete_http_api)

    postman_parser = subparsers.add_parser("import-postman", help="Create or update endpoints by importing a Postman Collection file.")
    add_common(postman_parser)
    postman_parser.add_argument("--file", required=True, help="Path to a Postman Collection JSON file.")
    add_import_options(postman_parser)
    postman_parser.set_defaults(func=import_postman)

    openapi_parser = subparsers.add_parser("import-openapi-url", help="Create or update endpoints by importing an OpenAPI URL.")
    add_common(openapi_parser)
    openapi_parser.add_argument("--url", required=True, help="Reachable OpenAPI URL.")
    add_import_options(openapi_parser)
    openapi_parser.set_defaults(func=import_openapi_url)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    try:
        args.func(args)
    except ApiError as exc:
        print_json(
            {
                "error": str(exc),
                "status": exc.status,
                "body": exc.body,
            }
        )
        raise SystemExit(1)


if __name__ == "__main__":
    main()
