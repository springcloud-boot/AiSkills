#!/usr/bin/env python3
import argparse
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


TEST_ENV_ELK_CONSOLE_SUFFIX = "/api/console/api_server"
DEFAULT_ENV_FILE = str(Path.home() / ".codex" / "memories" / "test-env-release.env")


def load_env_file(path):
    values = {}
    with open(path, "r", encoding="utf-8") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return values


def get_config(env_file):
    file_values = load_env_file(env_file) if env_file else {}
    config = {
        "url": os.environ.get("TEST_ENV_ELK_URL") or file_values.get("TEST_ENV_ELK_URL"),
        "user": os.environ.get("TEST_ENV_ELK_USER") or file_values.get("TEST_ENV_ELK_USER"),
        "password": os.environ.get("TEST_ENV_ELK_PASSWORD") or file_values.get("TEST_ENV_ELK_PASSWORD"),
        "required_host": (
            os.environ.get("TEST_ENV_ELK_REQUIRED_HOST")
            or file_values.get("TEST_ENV_ELK_REQUIRED_HOST")
            or os.environ.get("TEST_ENV_ELK_ALLOWED_HOST")
            or file_values.get("TEST_ENV_ELK_ALLOWED_HOST")
        ),
    }
    if not config["url"]:
        raise SystemExit("Missing ELK config: url")
    user = (config.get("user") or "").strip()
    password = (config.get("password") or "").strip()
    if bool(user) != bool(password):
        raise SystemExit("TEST_ENV_ELK_USER and TEST_ENV_ELK_PASSWORD must both be set or both be empty")
    config["user"] = user
    config["password"] = password
    config["required_host"] = (config.get("required_host") or "").strip().lower()
    config["base_url"] = normalize_test_elk_base_url(config["url"], config["required_host"])
    return config


def build_query(args):
    must = [{"query_string": {"query": args.query, "analyze_wildcard": True}}]
    if args.start or args.end:
        range_query = {}
        if args.start:
            range_query["gte"] = args.start
        if args.end:
            range_query["lte"] = args.end
        must.append({"range": {"@timestamp": range_query}})
    return {
        "size": args.size,
        "sort": [{"@timestamp": {"order": args.order}}],
        "query": {"bool": {"must": must}},
    }


def normalize_test_elk_base_url(raw_url, required_host=""):
    value = str(raw_url or "").strip()
    parsed = urllib.parse.urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise SystemExit("TEST_ENV_ELK_URL must be an http(s) url")
    host = (parsed.hostname or "").lower()
    if required_host and host != required_host:
        raise SystemExit(
            f"TEST_ENV_ELK_URL must point to configured test kibana host {required_host}, got {host or 'unknown'}"
        )
    path = (parsed.path or "").rstrip("/")
    if path.endswith(TEST_ENV_ELK_CONSOLE_SUFFIX):
        path = path[: -len(TEST_ENV_ELK_CONSOLE_SUFFIX)]
    if path == "/":
        path = ""
    return f"{parsed.scheme}://{parsed.netloc}{path}"


def normalize_query_string(query):
    parts = str(query or "").split('"')
    for index in range(0, len(parts), 2):
        parts[index] = re.sub(r"\b(and|or|not)\b", lambda m: m.group(1).upper(), parts[index], flags=re.I)
    return '"'.join(parts)


def post_json(url, user, password, body):
    request = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"))
    request.add_header("Content-Type", "application/json")
    request.add_header("kbn-xsrf", "true")
    if user and password:
        token = base64.b64encode(f"{user}:{password}".encode("utf-8")).decode("ascii")
        request.add_header("Authorization", f"Basic {token}")
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))


def format_hit(hit, full_message):
    source = hit.get("_source", {})
    timestamp = source.get("@timestamp", "")
    index_name = hit.get("_index", "")
    host = source.get("host", {}).get("name", "")
    class_name = source.get("class", "")
    method = source.get("method", "")
    logger = source.get("logger", "")
    msg = source.get("msg", "")
    if not full_message:
        msg = msg.splitlines()[0][:300]
    meta = [part for part in [host, class_name, method or logger] if part]
    return {
        "timestamp": timestamp,
        "index": index_name,
        "meta": " | ".join(meta),
        "message": msg,
    }


def main():
    parser = argparse.ArgumentParser(description="Query ELK through the Kibana Elasticsearch proxy.")
    parser.add_argument("--env-file", default=DEFAULT_ENV_FILE)
    parser.add_argument("--indices", required=True, help="Comma-separated index pattern list.")
    parser.add_argument("--query", required=True, help="Elasticsearch query_string query.")
    parser.add_argument("--start", help="UTC start time, for example 2026-04-22T10:20:00Z.")
    parser.add_argument("--end", help="UTC end time, for example 2026-04-22T10:30:00Z.")
    parser.add_argument("--size", type=int, default=50)
    parser.add_argument("--order", choices=["asc", "desc"], default="asc")
    parser.add_argument("--full-message", action="store_true")
    parser.add_argument("--raw", action="store_true", help="Print raw JSON response.")
    args = parser.parse_args()

    config = get_config(args.env_file)
    base_url = config["base_url"].rstrip("/")
    index_path = args.indices
    search_url = f"{base_url}/elasticsearch/{index_path}/_search"
    args.query = normalize_query_string(args.query)
    query_body = build_query(args)

    try:
        response = post_json(search_url, config["user"], config["password"], query_body)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"HTTP {exc.code}: {detail}")
    except urllib.error.URLError as exc:
        raise SystemExit(f"Request failed: {exc}")

    if args.raw:
        print(json.dumps(response, ensure_ascii=False, indent=2))
        return

    hits = response.get("hits", {}).get("hits", [])
    total = response.get("hits", {}).get("total", {})
    total_value = total.get("value", 0) if isinstance(total, dict) else total

    print(f"Configured URL: {config['url']}")
    print(f"Search URL: {search_url}")
    print(f"Indices: {args.indices}")
    print(f"Query: {args.query}")
    if args.start or args.end:
        print(f"Window: {args.start or ''} -> {args.end or ''}")
    print(f"Hits: {total_value}")
    print("")

    for idx, hit in enumerate(hits, start=1):
        item = format_hit(hit, args.full_message)
        print(f"[{idx}] {item['timestamp']}  {item['index']}")
        if item["meta"]:
            print(f"    {item['meta']}")
        print(f"    {item['message']}")
        print("")


if __name__ == "__main__":
    main()
