---
name: test-env-release
description: Build and release a test environment image by project name and branch using Jenkins job conventions, then optionally deploy the image to the mapped Kubernetes workload. Use when Codex needs to trigger Jenkins test image jobs, parse IMAGE_NAME from console logs, update a test StatefulSet or Deployment, or document the remaining deployment prerequisites.
---

# Test Env Release

## Overview

Release a test environment build from a simple input such as project name and branch. Prefer automation over UI clicking: trigger the correct Jenkins chain, wait for the image build, extract `IMAGE_NAME`, then deploy with `kubectl` or a confirmed Kuboard API path when Kubernetes access is available.

This skill is designed to be shareable: the repository keeps no plaintext credentials or real test-environment addresses. Runtime configuration is read from `$HOME/.codex/memories/test-env-release.env`.

## Workflow

### 1. Resolve the release target

- Read the project map from `TEST_ENV_RELEASE_CONFIG` in `$HOME/.codex/memories/test-env-release.env`.
- If `TEST_ENV_RELEASE_CONFIG` is not set, the default external map path is `$HOME/.codex/memories/test-env-project-map.json`.
- [references/project-map.json](references/project-map.json) is only a placeholder example and must not be treated as a real environment map.
- When a project mapping is missing, add or update it in the external map file pointed to by `TEST_ENV_RELEASE_CONFIG`, or in the default external map path above. Never add real project mappings to this skill repository.
- Resolve the project entry first, then fall back to the defaults section.
- Use the confirmed project strategy instead of assuming every project can start from `testbp-*`.
- When the project config says `package_then_image`, first inspect whether the package job is configured to auto-trigger the image job.
- If auto-trigger is configured, trigger the package job first and treat the downstream `testbp-*` build as the only image source.
- If auto-trigger is not configured, do not continue to `testbp-*` by default; stop after the package build result and let the user decide whether to continue manually.
- When the project config says `image_only`, trigger the image job directly.
- Treat missing workload metadata as a deployment blocker, not as a reason to guess.

### 2. Read credentials from the environment

- Read [references/setup.md](references/setup.md).
- Never write Jenkins passwords, API tokens, Kuboard tokens, or kubeconfig contents into the repository.
- The default credential/config file is `$HOME/.codex/memories/test-env-release.env`.
- Keep Jenkins/Kuboard URLs, credentials, kubeconfig paths, and real project maps outside the repository.
- Prefer these environment variables:
  - `TEST_ENV_JENKINS_URL`
  - `TEST_ENV_JENKINS_USER`
  - `TEST_ENV_JENKINS_TOKEN`
  - `TEST_ENV_JENKINS_PASSWORD`
  - `TEST_ENV_RELEASE_CONFIG`
  - `TEST_ENV_RELEASE_SECRET_FILE`
  - `TEST_ENV_RELEASE_USE_PROXY`
  - `KUBECONFIG`
- Prefer a Jenkins API token over an account password when one is available.
- If environment variables are absent, the script reads `$HOME/.codex/memories/test-env-release.env`, unless `TEST_ENV_RELEASE_SECRET_FILE` explicitly points elsewhere.
- By default the release script ignores `http_proxy` / `https_proxy` / `all_proxy` environment variables for Jenkins, Kuboard, and `kubectl` calls because internal test services are commonly blocked or rejected through the local proxy. Set `TEST_ENV_RELEASE_USE_PROXY=1` only when the target environment must be reached through a proxy.

### 3. Trigger Jenkins and wait for the image build

- Prefer `scripts/run_release.sh` as the human-facing entrypoint. It auto-loads `$HOME/.codex/memories/test-env-release.env` unless `TEST_ENV_RELEASE_SECRET_FILE` is set.
- `scripts/release_test_env.py` remains the core implementation for automation and debugging.
- For legacy Jenkins parameter plugins, prefer the script's structured `/build?delay=0sec` JSON submission path over `buildWithParameters`.
- If the project strategy is `package_then_image`, first inspect whether `package_*` declares a downstream link to `testbp-*`.
- If the downstream link exists, trigger the resolved `package_*` job with the requested branch, wait for it to succeed, then wait for the downstream `testbp-*` build caused by that package build.
- If the downstream link does not exist, trigger `package_*` only, then stop and ask the user whether to continue by manually triggering `testbp-*`.
- If the project strategy is `image_only`, trigger the resolved image job directly.
- Poll the Jenkins queue item until a build number is assigned.
- Poll each required build until it reaches a terminal state.
- Fail fast if Jenkins does not report `SUCCESS`.

### 4. Extract the final image from the console log

- Parse the build console text and extract the first `IMAGE_NAME=` assignment.
- Treat the parsed image as the only deployable image source.
- Do not rebuild the image name from branch, timestamp, or guesswork if Jenkins already emitted it.

### 5. Deploy to Kubernetes when access is ready

- Prefer `kubectl` automation over browser-driven Kuboard operations.
- If `kubectl` is unavailable but confirmed `TEST_ENV_KUBOARD_URL` and `TEST_ENV_KUBOARD_TOKEN` exist, the script may use Kuboard's `/k8s-api` proxy as an automated fallback.
- If the project config has `namespace`, `workload_type`, and `workload_name`, the script can attempt deployment.
- If `container_name` is missing and the workload has exactly one container, infer it automatically.
- If there are multiple containers and no configured `container_name`, stop and ask for that one missing value.
- Use rollout status to verify the new image becomes ready.

### 6. Fall back cleanly when deployment is not yet automatable

- If Jenkins succeeds but neither `kubectl` nor Kuboard API access is available, output the image and the exact remaining blocker.
- If only Kuboard UI access exists, follow [references/manual-kuboard-checklist.md](references/manual-kuboard-checklist.md) for the manual update until `kubectl` access is provided.
- If Jenkins fails, use [references/jenkins-troubleshooting.md](references/jenkins-troubleshooting.md) to separate parameter failures, code compile failures, dependency corruption, image build failures, and rollout failures.

## Output Rules

- Always report: project, branch, Jenkins strategy, whether package auto-triggers image, image job, image build number, image build URL, image name, and deploy result.
- When the strategy is `package_then_image`, also report the package job, package build number, and package build URL.
- Keep confirmed values, inferred values, and missing prerequisites separate.
- Do not claim deployment success until rollout verification passes.
- Mark unverified assumptions as `待核实` or `需人工确认`.

## Example Triggers

- `使用 $test-env-release 发布 <project> 的 <branch> 到测试环境`
- `帮我把 <project> 的 <branch> 打成测试镜像并部署`
- `发布 <project> 的 <branch> 到测试环境`

## Shareable Layout

- Put credentials and real test-environment paths into `$HOME/.codex/memories/test-env-release.env`.
- Put real project mappings into the external JSON path referenced by `TEST_ENV_RELEASE_CONFIG`; the default is `$HOME/.codex/memories/test-env-project-map.json`.
- Run `bash scripts/run_release.sh --project <project> --branch <branch>`.
- If someone needs optional diagnostic tools such as a portable Java 17 runtime and `jenkins-cli.jar`, run `bash scripts/bootstrap_optional_tools.sh`.
- The optional bootstrap keeps downloaded artifacts under `.runtime/` inside the skill and does not touch the system JDK.

## References

- Read [references/project-map.json](references/project-map.json) only for the placeholder structure.
- Read [references/project-map.example.json](references/project-map.example.json) only as a template, then add the real project mapping to the external map file, not to this repository.
- Read [references/setup.md](references/setup.md) before the first execution on a new machine.
- Read [references/jenkins-troubleshooting.md](references/jenkins-troubleshooting.md) when a Jenkins job fails and you need a quick diagnosis path.
- Read [references/manual-kuboard-checklist.md](references/manual-kuboard-checklist.md) when Kubernetes automation is blocked and a manual Kuboard update is still required.
