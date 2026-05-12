# Evidence Scan Checklist

Before generating repository coding constraints, inspect the current codebase and confirm as many of these items as possible from code or config:

- Treat scan output as a candidate layer only.
- Do not turn scan hits into repository facts until the returned code or config files are opened and checked.
- Prefer production code and runtime config evidence; test files, docs, and generated artifacts are supporting context at most.

## 1. Repository Basics

- root directory structure
- top-level directories and source-root candidates
- build files such as `pom.xml`, `build.gradle`, `package.json`, `Makefile`
- workspace manifests such as `pnpm-workspace.yaml`, `turbo.json`, `nx.json`, `lerna.json`
- lockfiles and package-manager hints
- existing root `AGENTS.md`, `README.md`, `CLAUDE.md`, and AI-facing docs

## 2. Startup and Runtime

- application entrypoint or startup class
- main configuration files
- environment-specific config files if present
- runtime and process clues such as `.env`, `config/`, `configs/`
- CI, container, deploy, or workflow files that influence how the repo is built or run
- test directories and obvious validation entrypoints

## 3. Major Execution Entry Types

- HTTP controllers or routers
- RPC providers or consumers
- MQ listeners
- schedulers or timed jobs
- CLI or worker entrypoints
- callback or webhook handling entrypoints if present

## 4. Dependency Wiring and Framework Conventions

- Spring component stereotypes and injection style: `@Component`, `@Service`, `@Controller`, `@RestController`, `@Configuration`, `@Bean`, `@Autowired`, `@Resource`, constructor injection.
- RPC wiring conventions: Dubbo `@Reference`, `@DubboReference`, `@DubboService`, older `com.alibaba.dubbo` annotations, or other project-local RPC/client annotations.
- Mapper / repository wiring conventions: MyBatis mapper scanning, mapper interfaces, repository annotations, XML mapper registration.
- Repeated dependency-field patterns that are easy to break, especially `private XxxService`, `private XxxMapper`, `private XxxClient`, `private XxxFacade`, `private XxxTemplate`, `private XxxProducer`, or `private XxxConsumer`.
- If a repository-specific rule is generated from these clues, bind it to actual code examples where dependencies are correctly wired.

## 5. Typical Code Organization

- source roots or multi-package layout
- orchestration layer
- DAO / repository layer
- mapper or SQL location
- domain or DTO package location
- migrations, schema files, and repository storage conventions
- external client or adapter locations

## 6. Constraint-Worthy Findings

Only elevate findings into repository-specific constraints when they are backed by current code. Examples:

- a repeated layering convention visible across modules
- evidence that certain entrypoints or config files should be read first
- repeated runtime or deployment conventions visible in CI, Docker, or env files
- a repeated pitfall such as parameter aliasing or cache refresh dependency
- a repeated wiring pitfall such as adding a service/client/RPC field without the matching injection annotation or constructor binding
- a repeated review pitfall such as code changes being shipped without a final dependency-wiring self-review

If a likely rule cannot be confirmed from code, keep it out of the generated docs or label it `待核实`.
