# Evidence Scan Checklist

Before generating repository coding constraints, inspect the current codebase and confirm as many of these items as possible from code or config:

## 1. Repository Basics

- root directory structure
- build files such as `pom.xml`, `build.gradle`, `package.json`, `Makefile`
- existing root `AGENTS.md`, `README.md`, `CLAUDE.md`, and AI-facing docs

## 2. Startup and Runtime

- application entrypoint or startup class
- main configuration files
- environment-specific config files if present
- test directories and obvious validation entrypoints

## 3. Major Execution Entry Types

- HTTP controllers or routers
- RPC providers or consumers
- MQ listeners
- schedulers or timed jobs
- CLI or worker entrypoints

## 4. Typical Code Organization

- orchestration layer
- DAO / repository layer
- mapper or SQL location
- domain or DTO package location

## 5. Constraint-Worthy Findings

Only elevate findings into repository-specific constraints when they are backed by current code. Examples:

- a repeated layering convention visible across modules
- evidence that certain entrypoints or config files should be read first
- a repeated pitfall such as parameter aliasing or cache refresh dependency

If a likely rule cannot be confirmed from code, keep it out of the generated docs or label it `待核实`.
