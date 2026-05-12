#!/usr/bin/env python3
import argparse
import base64
import http.cookiejar
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional


WORKLOAD_API_RESOURCES = {
    "deployment": "deployments",
    "statefulset": "statefulsets",
}

PROXY_ENV_VARS = (
    "http_proxy",
    "https_proxy",
    "HTTP_PROXY",
    "HTTPS_PROXY",
    "all_proxy",
    "ALL_PROXY",
)

JSON_PARAMETER_VALUE_FIELDS = {
    "com.datalex.jdkparameter.JavaParameterDefinition": "selectedJDK",
}

DEFAULT_SECRET_FILE = Path.home() / ".codex" / "memories" / "test-env-release.env"
DEFAULT_CONFIG_FILE = Path.home() / ".codex" / "memories" / "test-env-project-map.json"
PLACEHOLDER_CONFIG_FILE = Path(__file__).resolve().parent.parent / "references" / "project-map.json"


def fatal(message: str, exit_code: int = 1) -> None:
    print(f"[ERROR] {message}", file=sys.stderr)
    raise SystemExit(exit_code)


def info(message: str) -> None:
    print(f"[INFO] {message}")


def env_flag_enabled(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in {"1", "true", "yes", "on"}


def proxy_env_keys_present() -> List[str]:
    return [name for name in PROXY_ENV_VARS if os.environ.get(name)]


def configure_proxy_behavior() -> None:
    if env_flag_enabled("TEST_ENV_RELEASE_USE_PROXY"):
        return
    present = proxy_env_keys_present()
    for name in PROXY_ENV_VARS:
        os.environ.pop(name, None)
    if present:
        info(
            "Ignoring proxy environment for test-env-release requests: "
            + ", ".join(sorted(present))
            + ". Set TEST_ENV_RELEASE_USE_PROXY=1 to keep proxy usage."
        )


def load_optional_env_file(path: Path) -> None:
    if not path.exists():
        return
    try:
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()
            if not key or key in os.environ:
                continue
            os.environ[key] = value
    except OSError as exc:
        fatal(f"Failed to read local secret file {path}: {exc}")


def resolve_default_secret_file() -> Path:
    return DEFAULT_SECRET_FILE


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fatal(
            f"Config file not found: {path}. Keep the real release map outside the skill repository. "
            f"Use {PLACEHOLDER_CONFIG_FILE} only as a placeholder structure reference."
        )
    except json.JSONDecodeError as exc:
        fatal(f"Invalid JSON in {path}: {exc}")


def load_release_config(path: Path) -> dict:
    config = load_json(path)
    raw_overrides = os.environ.get("TEST_ENV_RELEASE_PROJECT_OVERRIDES_JSON")
    if raw_overrides:
        try:
            overrides = json.loads(raw_overrides)
        except json.JSONDecodeError as exc:
            fatal(f"Invalid TEST_ENV_RELEASE_PROJECT_OVERRIDES_JSON: {exc}")
        config.setdefault("projects", {}).update(overrides)
    return config


def api_json_url(base: str, tree: Optional[str] = None) -> str:
    url = f"{base.rstrip('/')}/api/json"
    if tree:
        query = urllib.parse.urlencode({"tree": tree}, safe=",[]{}")
        url = f"{url}?{query}"
    return url


def job_url(base_url: str, job_name: str) -> str:
    base = base_url.rstrip("/")
    parts = [urllib.parse.quote(part, safe="") for part in job_name.split("/") if part]
    return base + "/" + "/".join(f"job/{part}" for part in parts)


def build_url(base_url: str, job_name: str, build_number: int) -> str:
    return f"{job_url(base_url, job_name)}/{build_number}"


def format_job_name(pattern: str, project: str) -> str:
    return pattern.format(project=project)


def plural_workload_type(workload_type: str) -> str:
    normalized = workload_type.lower()
    if normalized not in WORKLOAD_API_RESOURCES:
        fatal(f"Unsupported workload_type for automation: {workload_type}")
    return WORKLOAD_API_RESOURCES[normalized]


class JenkinsClient:
    def __init__(self, base_url: str, user: str, secret: str):
        self.base_url = base_url.rstrip("/")
        creds = base64.b64encode(f"{user}:{secret}".encode("utf-8")).decode("ascii")
        self._auth_header = {"Authorization": f"Basic {creds}"}
        self._crumb = None
        self._cookie_jar = http.cookiejar.CookieJar()
        self._opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self._cookie_jar))

    def _request(self, url: str, method: str = "GET", data: bytes = None, headers: dict = None):
        merged_headers = {"User-Agent": "Codex-Test-Env-Release"}
        merged_headers.update(self._auth_header)
        if headers:
            merged_headers.update(headers)
        request = urllib.request.Request(url, data=data, headers=merged_headers, method=method)
        try:
            return self._opener.open(request, timeout=30)
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="ignore")
            fatal(f"Jenkins request failed: {method} {url} -> HTTP {exc.code}: {body[:300]}")
        except urllib.error.URLError as exc:
            fatal(f"Jenkins request failed: {method} {url} -> {exc}")

    def crumb_headers(self) -> dict:
        if self._crumb is not None:
            return self._crumb
        url = f"{self.base_url}/crumbIssuer/api/json"
        try:
            with self._request(url) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
                self._crumb = {payload["crumbRequestField"]: payload["crumb"]}
        except SystemExit:
            raise
        except Exception:
            self._crumb = {}
        return self._crumb

    def _post_build(self, url: str, encoded_form: Optional[str] = None) -> str:
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        headers.update(self.crumb_headers())
        data = encoded_form.encode("utf-8") if encoded_form is not None else None
        with self._request(url, method="POST", data=data, headers=headers) as resp:
            location = resp.headers.get("Location")
            if not location:
                fatal("Jenkins did not return a queue location after triggering the build")
            return location.rstrip("/")

    def get_job_parameter_definitions(self, job_name: str) -> List[dict]:
        payload = self.get_job_json(job_name, "property[parameterDefinitions[_class,name]]")
        definitions: List[dict] = []
        for prop in payload.get("property", []):
            for definition in prop.get("parameterDefinitions", []) or []:
                if definition.get("name"):
                    definitions.append(definition)
        return definitions

    def trigger_build(self, job_name: str, params: dict) -> str:
        if not params:
            url = f"{job_url(self.base_url, job_name)}/build?delay=0sec"
            return self._post_build(url)

        definitions = self.get_job_parameter_definitions(job_name)
        if not definitions:
            encoded = urllib.parse.urlencode(params)
            url = f"{job_url(self.base_url, job_name)}/buildWithParameters"
            return self._post_build(url, encoded)

        # Legacy Jenkins plugins such as JDK_Parameter_Plugin only populate
        # ParameterValue correctly when the request uses the structured JSON form.
        json_parameters = []
        handled = set()
        for definition in definitions:
            name = definition.get("name")
            if not name or name not in params:
                continue
            field_name = JSON_PARAMETER_VALUE_FIELDS.get(definition.get("_class"), "value")
            json_parameters.append({"name": name, field_name: params[name]})
            handled.add(name)

        for name, value in params.items():
            if name in handled:
                continue
            json_parameters.append({"name": name, "value": value})

        encoded = urllib.parse.urlencode({
            "json": json.dumps({"parameter": json_parameters}, separators=(",", ":"))
        })
        url = f"{job_url(self.base_url, job_name)}/build?delay=0sec"
        return self._post_build(url, encoded)

    def get_json(self, url: str) -> dict:
        with self._request(url) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def get_text(self, url: str) -> str:
        with self._request(url) as resp:
            return resp.read().decode("utf-8", errors="ignore")

    def get_job_json(self, job_name: str, tree: Optional[str] = None) -> dict:
        return self.get_json(api_json_url(job_url(self.base_url, job_name), tree))

    def get_build_json(self, job_name: str, build_number: int, tree: Optional[str] = None) -> dict:
        return self.get_json(api_json_url(build_url(self.base_url, job_name, build_number), tree))

    def get_console_text(self, job_name: str, build_number: int) -> str:
        return self.get_text(f"{build_url(self.base_url, job_name, build_number)}/consoleText")


def resolve_config(config: dict, project: str, config_path: Path) -> dict:
    defaults = config.get("defaults", {})
    projects = config.get("projects", {})
    project_cfg = projects.get(project)
    if not project_cfg:
        fatal(
            f"Project '{project}' is not configured in the release map: {config_path}. "
            "Add the mapping to that external JSON file, not to the skill repository."
        )
    merged = dict(defaults)
    merged.update(project_cfg)
    merged["project"] = project
    merged.setdefault("branch_param", "branch")
    merged.setdefault("jenkins_release_strategy", "image_only")
    image_pattern = merged.get("jenkins_image_job_pattern", "testbp-{project}")
    merged.setdefault("jenkins_image_job", format_job_name(image_pattern, project))
    if (
        merged.get("jenkins_release_strategy") == "package_then_image"
        or merged.get("jenkins_package_job")
        or merged.get("jenkins_package_job_pattern")
    ):
        package_pattern = merged.get("jenkins_package_job_pattern", "package_{project}")
        merged.setdefault("jenkins_package_job", format_job_name(package_pattern, project))
    merged.setdefault("jenkins_timeout_seconds", 1800)
    merged.setdefault("jenkins_downstream_timeout_seconds", merged["jenkins_timeout_seconds"])
    merged.setdefault("rollout_timeout_seconds", 600)
    return merged


def get_last_build_number(client: JenkinsClient, job_name: str) -> Optional[int]:
    payload = client.get_job_json(job_name, "lastBuild[number]")
    last_build = payload.get("lastBuild")
    if last_build and last_build.get("number") is not None:
        return int(last_build["number"])
    return None


def package_auto_triggers_image(client: JenkinsClient, package_job: str, image_job: str) -> bool:
    package_payload = client.get_job_json(package_job, "downstreamProjects[name]")
    image_payload = client.get_job_json(image_job, "upstreamProjects[name]")
    package_downstream = {
        project.get("name")
        for project in package_payload.get("downstreamProjects", [])
        if project.get("name")
    }
    image_upstream = {
        project.get("name")
        for project in image_payload.get("upstreamProjects", [])
        if project.get("name")
    }
    return image_job in package_downstream or package_job in image_upstream


def wait_for_queue_executable(
    client: JenkinsClient,
    queue_url: str,
    timeout_seconds: int,
    job_name: Optional[str] = None,
    previous_last_build_number: Optional[int] = None,
) -> int:
    api_url = f"{queue_url}/api/json"
    deadline = time.time() + timeout_seconds
    queue_api_failed = "/queue/item/" not in queue_url
    if queue_api_failed and job_name:
        info(f"Jenkins returned a non-queue Location for {job_name}; falling back to lastBuild polling")
    while time.time() < deadline:
        if not queue_api_failed:
            try:
                payload = client.get_json(api_url)
                if payload.get("cancelled"):
                    fatal("Jenkins queue item was cancelled before a build started")
                executable = payload.get("executable")
                if executable and executable.get("number") is not None:
                    return int(executable["number"])
            except SystemExit:
                if job_name:
                    info(f"Queue API failed for {job_name}; falling back to lastBuild polling")
                    queue_api_failed = True
                else:
                    raise
        if queue_api_failed and job_name:
            current_last_build = get_last_build_number(client, job_name)
            if current_last_build is not None and (
                previous_last_build_number is None or current_last_build > previous_last_build_number
            ):
                return current_last_build
        time.sleep(3)
    fatal("Timed out while waiting for Jenkins to assign a build number")


def wait_for_build_result(client: JenkinsClient, job_name: str, build_number: int, timeout_seconds: int) -> dict:
    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        payload = client.get_build_json(job_name, build_number)
        if not payload.get("building", False):
            return payload
        time.sleep(5)
    fatal(f"Timed out while waiting for Jenkins build #{build_number} to finish")


def ensure_successful_build(job_name: str, build_number: int, build_url_value: str, payload: dict) -> None:
    result = payload.get("result")
    if result != "SUCCESS":
        fatal(f"Jenkins build failed: job={job_name} build=#{build_number} result={result}. See {build_url_value}/console")


def wait_for_downstream_build(
    client: JenkinsClient,
    downstream_job: str,
    upstream_job: str,
    upstream_build_number: int,
    timeout_seconds: int,
    min_build_number: Optional[int] = None,
    scan_limit: int = 20,
) -> int:
    deadline = time.time() + timeout_seconds
    min_build_number = min_build_number or 1
    checked: Dict[int, bool] = {}
    while time.time() < deadline:
        tree = f"builds[number]{{,{scan_limit}}}"
        builds = client.get_job_json(downstream_job, tree).get("builds", [])
        for build in builds:
            number = int(build["number"])
            if number < min_build_number or number in checked:
                continue
            payload = client.get_build_json(
                downstream_job,
                number,
                "number,actions[causes[shortDescription,upstreamProject,upstreamBuild]]",
            )
            checked[number] = True
            for action in payload.get("actions", []):
                for cause in action.get("causes", []) or []:
                    if cause.get("upstreamProject") != upstream_job:
                        continue
                    try:
                        upstream_build = int(cause.get("upstreamBuild"))
                    except (TypeError, ValueError):
                        continue
                    if upstream_build == upstream_build_number:
                        return number
        time.sleep(5)
    fatal(
        "Timed out while waiting for downstream job "
        f"{downstream_job} triggered by {upstream_job} #{upstream_build_number}"
    )


def extract_image_name(console_text: str) -> str:
    match = re.search(r"(?:^|\s)IMAGE_NAME=([^\s]+)", console_text, flags=re.MULTILINE)
    if not match:
        fatal("Could not find IMAGE_NAME=... in the Jenkins console log")
    return match.group(1).strip()


def kubectl_available() -> bool:
    return shutil.which("kubectl") is not None


def kuboard_available() -> bool:
    return bool(os.environ.get("TEST_ENV_KUBOARD_URL") and os.environ.get("TEST_ENV_KUBOARD_TOKEN"))


def run_command(args: List[str]) -> str:
    completed = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if completed.returncode != 0:
        fatal(f"Command failed: {' '.join(args)}\n{completed.stderr.strip()}")
    return completed.stdout.strip()


def kuboard_request(path: str, method: str = "GET", data: bytes = None, headers: dict = None) -> dict:
    base_url = os.environ.get("TEST_ENV_KUBOARD_URL")
    token = os.environ.get("TEST_ENV_KUBOARD_TOKEN")
    if not base_url or not token:
        fatal("Missing TEST_ENV_KUBOARD_URL or TEST_ENV_KUBOARD_TOKEN for Kuboard API deployment")
    merged_headers = {"Authorization": f"Bearer {token}"}
    if headers:
        merged_headers.update(headers)
    url = f"{base_url.rstrip('/')}/k8s-api{path}"
    request = urllib.request.Request(url, data=data, headers=merged_headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=30) as resp:
            body = resp.read().decode("utf-8", errors="ignore")
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        fatal(f"Kuboard request failed: {method} {url} -> HTTP {exc.code}: {body[:300]}")
    except urllib.error.URLError as exc:
        fatal(f"Kuboard request failed: {method} {url} -> {exc}")


def workload_api_path(cfg: dict) -> str:
    namespace = cfg.get("namespace")
    workload_type = cfg.get("workload_type")
    workload_name = cfg.get("workload_name")
    if not namespace or not workload_type or not workload_name:
        fatal("Missing namespace/workload_type/workload_name in project config")
    resource_name = plural_workload_type(workload_type)
    return f"/apis/apps/v1/namespaces/{namespace}/{resource_name}/{workload_name}"


def infer_container_name_from_payload(payload: dict) -> str:
    containers = payload.get("spec", {}).get("template", {}).get("spec", {}).get("containers", [])
    if len(containers) == 1:
        name = containers[0].get("name")
        if name:
            return name
    fatal("container_name is missing and the workload does not have exactly one container")


def resolve_container_name(cfg: dict, payload: dict) -> str:
    return cfg.get("container_name") or infer_container_name_from_payload(payload)


def infer_container_name(workload_type: str, workload_name: str, namespace: str) -> str:
    raw = run_command([
        "kubectl",
        "get",
        workload_type,
        workload_name,
        "-n",
        namespace,
        "-o",
        "json",
    ])
    payload = json.loads(raw)
    return infer_container_name_from_payload(payload)


def deploy_with_kubectl(cfg: dict, image_name: str) -> dict:
    namespace = cfg.get("namespace")
    workload_type = cfg.get("workload_type")
    workload_name = cfg.get("workload_name")
    if not namespace or not workload_type or not workload_name:
        fatal("Missing namespace/workload_type/workload_name in project config")
    workload_type = workload_type.lower()
    container_name = cfg.get("container_name") or infer_container_name(workload_type, workload_name, namespace)
    resource = f"{workload_type}/{workload_name}"
    info(f"Updating {resource} in namespace {namespace} via kubectl -> {container_name}={image_name}")
    run_command([
        "kubectl",
        "set",
        "image",
        resource,
        f"{container_name}={image_name}",
        "-n",
        namespace,
    ])
    timeout = f"{int(cfg.get('rollout_timeout_seconds', 600))}s"
    run_command([
        "kubectl",
        "rollout",
        "status",
        resource,
        "-n",
        namespace,
        f"--timeout={timeout}",
    ])
    return {
        "method": "kubectl",
        "namespace": namespace,
        "resource": resource,
        "container_name": container_name,
        "status": "SUCCESS",
    }


def pod_state(pod: dict, container_name: str) -> dict:
    image = None
    for container in pod.get("spec", {}).get("containers", []):
        if container.get("name") == container_name:
            image = container.get("image")
            break
    ready = False
    for condition in pod.get("status", {}).get("conditions", []):
        if condition.get("type") == "Ready" and condition.get("status") == "True":
            ready = True
            break
    return {
        "name": pod.get("metadata", {}).get("name"),
        "image": image,
        "ready": ready,
        "phase": pod.get("status", {}).get("phase"),
    }


def selector_query(payload: dict) -> str:
    match_labels = payload.get("spec", {}).get("selector", {}).get("matchLabels", {})
    if not match_labels:
        fatal("The workload selector.matchLabels is missing; cannot verify rollout automatically")
    return ",".join(f"{key}={value}" for key, value in match_labels.items())


def rollout_ready(payload: dict, pods: List[dict], container_name: str, target_image: str) -> bool:
    spec = payload.get("spec", {})
    status = payload.get("status", {})
    replicas = int(spec.get("replicas", 1))
    ready_replicas = int(status.get("readyReplicas") or 0)
    updated_replicas = int(status.get("updatedReplicas") or 0)
    available_replicas = int(status.get("availableReplicas") or ready_replicas)
    observed_generation = int(status.get("observedGeneration") or 0)
    generation = int(payload.get("metadata", {}).get("generation") or 0)
    revision_ready = True
    if "currentRevision" in status or "updateRevision" in status:
        revision_ready = status.get("currentRevision") == status.get("updateRevision")
    active_pods = [pod for pod in pods if not pod.get("metadata", {}).get("deletionTimestamp")]
    pod_states = [pod_state(pod, container_name) for pod in active_pods]
    pods_ready = len(active_pods) == replicas and all(
        state["image"] == target_image and state["ready"] for state in pod_states
    )
    return (
        observed_generation >= generation
        and ready_replicas == replicas
        and updated_replicas == replicas
        and available_replicas >= replicas
        and revision_ready
        and pods_ready
    )


def deploy_with_kuboard(cfg: dict, image_name: str) -> dict:
    path = workload_api_path(cfg)
    workload = kuboard_request(path)
    container_name = resolve_container_name(cfg, workload)
    containers = workload.get("spec", {}).get("template", {}).get("spec", {}).get("containers", [])
    container_index = None
    current_image = None
    for idx, container in enumerate(containers):
        if container.get("name") == container_name:
            container_index = idx
            current_image = container.get("image")
            break
    if container_index is None:
        fatal(f"Container '{container_name}' does not exist in the target workload")

    resource = f"{cfg['workload_type'].lower()}/{cfg['workload_name']}"
    namespace = cfg["namespace"]
    info(f"Updating {resource} in namespace {namespace} via Kuboard API -> {container_name}={image_name}")

    if current_image != image_name:
        patch = json.dumps([
            {
                "op": "replace",
                "path": f"/spec/template/spec/containers/{container_index}/image",
                "value": image_name,
            }
        ]).encode("utf-8")
        kuboard_request(
            path,
            method="PATCH",
            data=patch,
            headers={"Content-Type": "application/json-patch+json"},
        )

    selector = selector_query(workload)
    deadline = time.time() + int(cfg.get("rollout_timeout_seconds", 600))
    while time.time() < deadline:
        workload = kuboard_request(path)
        query = urllib.parse.urlencode({"labelSelector": selector})
        pods = kuboard_request(f"/api/v1/namespaces/{namespace}/pods?{query}").get("items", [])
        if rollout_ready(workload, pods, container_name, image_name):
            return {
                "method": "kuboard-api",
                "namespace": namespace,
                "resource": resource,
                "container_name": container_name,
                "status": "SUCCESS",
            }
        time.sleep(5)

    fatal(f"Timed out while waiting for Kuboard rollout verification: {resource}")


def release_image_only(client: JenkinsClient, cfg: dict, branch: str) -> dict:
    job_name = cfg["jenkins_image_job"]
    params = dict(cfg.get("image_build_params", cfg.get("build_params", {})))
    params[cfg.get("branch_param", "branch")] = branch
    previous_last_build = get_last_build_number(client, job_name)
    info(f"Jenkins image job: {job_name}")
    queue_url = client.trigger_build(job_name, params)
    info(f"Queued at: {queue_url}")
    build_number = wait_for_queue_executable(
        client,
        queue_url,
        int(cfg.get("jenkins_timeout_seconds", 1800)),
        job_name=job_name,
        previous_last_build_number=previous_last_build,
    )
    build_url_value = build_url(client.base_url, job_name, build_number)
    info(f"Build number: {build_number}")
    info(f"Build URL: {build_url_value}")
    build_payload = wait_for_build_result(client, job_name, build_number, int(cfg.get("jenkins_timeout_seconds", 1800)))
    ensure_successful_build(job_name, build_number, build_url_value, build_payload)
    return {
        "package_job": None,
        "package_build_number": None,
        "package_build_url": None,
        "auto_image_trigger_configured": None,
        "image_job": job_name,
        "image_build_number": build_number,
        "image_build_url": build_url_value,
    }


def trigger_image_job_manually(client: JenkinsClient, cfg: dict) -> dict:
    image_job = cfg["jenkins_image_job"]
    image_params = dict(cfg.get("image_build_params", {}))
    previous_image_build = get_last_build_number(client, image_job)
    info(f"Manually triggering image job: {image_job}")
    image_queue_url = client.trigger_build(image_job, image_params)
    info(f"Image queued at: {image_queue_url}")
    image_build_number = wait_for_queue_executable(
        client,
        image_queue_url,
        int(cfg.get("jenkins_timeout_seconds", 1800)),
        job_name=image_job,
        previous_last_build_number=previous_image_build,
    )
    image_build_url = build_url(client.base_url, image_job, image_build_number)
    info(f"Image build number: {image_build_number}")
    info(f"Image build URL: {image_build_url}")
    image_payload = wait_for_build_result(
        client,
        image_job,
        image_build_number,
        int(cfg.get("jenkins_timeout_seconds", 1800)),
    )
    ensure_successful_build(image_job, image_build_number, image_build_url, image_payload)
    return {
        "image_job": image_job,
        "image_build_number": image_build_number,
        "image_build_url": image_build_url,
    }


def release_package_then_image(
    client: JenkinsClient,
    cfg: dict,
    branch: str,
    allow_manual_image_trigger: bool = False,
) -> dict:
    package_job = cfg.get("jenkins_package_job")
    image_job = cfg["jenkins_image_job"]
    if not package_job:
        fatal("Missing jenkins_package_job for package_then_image strategy")

    package_params = dict(cfg.get("package_build_params", cfg.get("build_params", {})))
    package_params[cfg.get("branch_param", "branch")] = branch
    previous_package_build = get_last_build_number(client, package_job)
    previous_image_build = get_last_build_number(client, image_job)
    auto_image_trigger_configured = package_auto_triggers_image(client, package_job, image_job)

    info(f"Jenkins package job: {package_job}")
    info(f"Jenkins downstream image job: {image_job}")
    info(f"Package auto-triggers image job: {'yes' if auto_image_trigger_configured else 'no'}")
    package_queue_url = client.trigger_build(package_job, package_params)
    info(f"Package queued at: {package_queue_url}")
    package_build_number = wait_for_queue_executable(
        client,
        package_queue_url,
        int(cfg.get("jenkins_timeout_seconds", 1800)),
        job_name=package_job,
        previous_last_build_number=previous_package_build,
    )
    package_build_url = build_url(client.base_url, package_job, package_build_number)
    info(f"Package build number: {package_build_number}")
    info(f"Package build URL: {package_build_url}")
    package_payload = wait_for_build_result(
        client,
        package_job,
        package_build_number,
        int(cfg.get("jenkins_timeout_seconds", 1800)),
    )
    ensure_successful_build(package_job, package_build_number, package_build_url, package_payload)

    if not auto_image_trigger_configured and not allow_manual_image_trigger:
        print("AUTO_IMAGE_TRIGGER_CONFIGURED=0")
        print(f"PACKAGE_JOB={package_job}")
        print(f"PACKAGE_BUILD_NUMBER={package_build_number}")
        print(f"PACKAGE_BUILD_URL={package_build_url}")
        fatal(
            f"Package job {package_job} does not appear to auto-trigger {image_job}. "
            "Package has completed successfully. Stop here and decide whether to continue by manually triggering testbp."
        )

    if auto_image_trigger_configured:
        min_image_build_number = None if previous_image_build is None else previous_image_build + 1
        info(
            "Waiting for downstream image build "
            f"{image_job} triggered by {package_job} #{package_build_number}"
        )
        image_build_number = wait_for_downstream_build(
            client,
            image_job,
            package_job,
            package_build_number,
            int(cfg.get("jenkins_downstream_timeout_seconds", cfg.get("jenkins_timeout_seconds", 1800))),
            min_build_number=min_image_build_number,
        )
        image_build_url = build_url(client.base_url, image_job, image_build_number)
        info(f"Image build number: {image_build_number}")
        info(f"Image build URL: {image_build_url}")
        image_payload = wait_for_build_result(
            client,
            image_job,
            image_build_number,
            int(cfg.get("jenkins_timeout_seconds", 1800)),
        )
        ensure_successful_build(image_job, image_build_number, image_build_url, image_payload)
    else:
        manual_image_result = trigger_image_job_manually(client, cfg)
        image_build_number = manual_image_result["image_build_number"]
        image_build_url = manual_image_result["image_build_url"]

    return {
        "package_job": package_job,
        "package_build_number": package_build_number,
        "package_build_url": package_build_url,
        "auto_image_trigger_configured": auto_image_trigger_configured,
        "image_job": image_job,
        "image_build_number": image_build_number,
        "image_build_url": image_build_url,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Trigger Jenkins test image build and optionally deploy it")
    parser.add_argument("--project", required=True)
    parser.add_argument("--branch", required=True)
    parser.add_argument("--config", default=None)
    parser.add_argument("--deploy-mode", choices=["auto", "kubectl", "kuboard", "never"], default="auto")
    parser.add_argument("--allow-manual-image-trigger", action="store_true")
    args = parser.parse_args()

    secret_file_override = os.environ.get("TEST_ENV_RELEASE_SECRET_FILE")
    secret_file = Path(secret_file_override) if secret_file_override else resolve_default_secret_file()
    load_optional_env_file(secret_file)
    configure_proxy_behavior()

    config_path = Path(args.config or os.environ.get("TEST_ENV_RELEASE_CONFIG", str(DEFAULT_CONFIG_FILE)))
    config = load_release_config(config_path)
    cfg = resolve_config(config, args.project, config_path)

    jenkins_url = os.environ.get("TEST_ENV_JENKINS_URL")
    jenkins_user = os.environ.get("TEST_ENV_JENKINS_USER")
    jenkins_secret = os.environ.get("TEST_ENV_JENKINS_TOKEN") or os.environ.get("TEST_ENV_JENKINS_PASSWORD")
    if not jenkins_url or not jenkins_user or not jenkins_secret:
        fatal(
            "Missing Jenkins credentials. Set TEST_ENV_JENKINS_URL, TEST_ENV_JENKINS_USER, "
            "and TEST_ENV_JENKINS_TOKEN or TEST_ENV_JENKINS_PASSWORD"
        )

    client = JenkinsClient(jenkins_url, jenkins_user, jenkins_secret)
    strategy = cfg.get("jenkins_release_strategy", "image_only")

    info(f"Project: {args.project}")
    info(f"Branch: {args.branch}")

    if strategy == "package_then_image":
        release_result = release_package_then_image(
            client,
            cfg,
            args.branch,
            allow_manual_image_trigger=args.allow_manual_image_trigger,
        )
    elif strategy == "image_only":
        release_result = release_image_only(client, cfg, args.branch)
    else:
        fatal(f"Unsupported jenkins_release_strategy: {strategy}")

    image_job = release_result["image_job"]
    image_build_number = release_result["image_build_number"]
    console_text = client.get_console_text(image_job, image_build_number)
    image_name = extract_image_name(console_text)

    if release_result["package_job"]:
        auto_image_trigger_configured = release_result.get("auto_image_trigger_configured")
        if auto_image_trigger_configured is not None:
            print(f"AUTO_IMAGE_TRIGGER_CONFIGURED={1 if auto_image_trigger_configured else 0}")
        print(f"PACKAGE_JOB={release_result['package_job']}")
        print(f"PACKAGE_BUILD_NUMBER={release_result['package_build_number']}")
        print(f"PACKAGE_BUILD_URL={release_result['package_build_url']}")
    print(f"IMAGE_JOB={release_result['image_job']}")
    print(f"IMAGE_BUILD_NUMBER={release_result['image_build_number']}")
    print(f"IMAGE_BUILD_URL={release_result['image_build_url']}")
    print(f"IMAGE_NAME={image_name}")

    deploy_mode = args.deploy_mode if args.deploy_mode != "auto" else cfg.get("deploy_mode", "auto")
    if deploy_mode == "never":
        info("Skipping deployment because deploy mode is 'never'")
        return

    deploy_result = None
    if deploy_mode == "kubectl":
        if not kubectl_available():
            fatal("kubectl deploy mode requested, but kubectl is not available")
        deploy_result = deploy_with_kubectl(cfg, image_name)
    elif deploy_mode == "kuboard":
        if not kuboard_available():
            fatal("kuboard deploy mode requested, but Kuboard credentials are not available")
        deploy_result = deploy_with_kuboard(cfg, image_name)
    else:
        if kubectl_available():
            deploy_result = deploy_with_kubectl(cfg, image_name)
        elif kuboard_available():
            deploy_result = deploy_with_kuboard(cfg, image_name)
        else:
            info("Neither kubectl nor Kuboard API credentials are available; skipping deployment")
            return

    info(
        "Deployment succeeded via "
        f"{deploy_result['method']}: {deploy_result['resource']} in namespace {deploy_result['namespace']}"
    )


if __name__ == "__main__":
    main()
