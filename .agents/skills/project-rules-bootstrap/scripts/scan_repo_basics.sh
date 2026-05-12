#!/usr/bin/env bash
set -euo pipefail

repo_root="${1:-.}"
cd "$repo_root"

have_rg=0
if command -v rg >/dev/null 2>&1; then
  have_rg=1
fi

print_section() {
  printf '\n## %s\n' "$1"
}

limit_output() {
  sed -n '1,120p'
}

find_scoped() {
  find . \
    -type d \
    \( \
      -name '.git' -o \
      -name 'node_modules' -o \
      -name 'target' -o \
      -name 'dist' -o \
      -name 'build' -o \
      -name 'coverage' -o \
      -name 'out' -o \
      -name 'vendor' -o \
      -name '.next' -o \
      -name '.turbo' -o \
      -name '.gradle' -o \
      -name '.idea' -o \
      -name '.vscode' \
    \) -prune -o \
    "$@" | sort | limit_output
}

code_file_list() {
  find . \
    -type d \
    \( \
      -name '.git' -o \
      -name 'node_modules' -o \
      -name 'target' -o \
      -name 'dist' -o \
      -name 'build' -o \
      -name 'coverage' -o \
      -name 'out' -o \
      -name 'vendor' -o \
      -name '.next' -o \
      -name '.turbo' -o \
      -name '.gradle' -o \
      -name '.idea' -o \
      -name '.vscode' -o \
      -name 'docs' \
    \) -prune -o \
    -type f \
    \( \
      -name '*.java' -o \
      -name '*.kt' -o \
      -name '*.kts' -o \
      -name '*.groovy' -o \
      -name '*.scala' -o \
      -name '*.py' -o \
      -name '*.js' -o \
      -name '*.jsx' -o \
      -name '*.ts' -o \
      -name '*.tsx' -o \
      -name '*.go' -o \
      -name '*.rs' -o \
      -name '*.rb' -o \
      -name '*.php' -o \
      -name '*.cs' \
    \) \
    ! -path '*/src/test/*' \
    ! -path '*/tests/*' \
    ! -path '*/test/*' \
    ! -path '*/__tests__/*' \
    ! -path '*/spec/*' \
    -print0
}

search_scoped() {
  local pattern="$1"
  if [ "$have_rg" -eq 1 ]; then
    rg -l --hidden \
      -g '!**/.git/**' \
      -g '!**/node_modules/**' \
      -g '!**/target/**' \
      -g '!**/dist/**' \
      -g '!**/build/**' \
      -g '!**/coverage/**' \
      -g '!**/out/**' \
      -g '!**/vendor/**' \
      -g '!**/.next/**' \
      -g '!**/.turbo/**' \
      -g '!**/.gradle/**' \
      -g '!**/.idea/**' \
      -g '!**/.vscode/**' \
      "$pattern" . || true
  else
    grep -RIlE \
      --exclude-dir=.git \
      --exclude-dir=node_modules \
      --exclude-dir=target \
      --exclude-dir=dist \
      --exclude-dir=build \
      --exclude-dir=coverage \
      --exclude-dir=out \
      --exclude-dir=vendor \
      --exclude-dir=.next \
      --exclude-dir=.turbo \
      --exclude-dir=.gradle \
      --exclude-dir=.idea \
      --exclude-dir=.vscode \
      "$pattern" . || true
  fi | sort | limit_output
}

search_code_scoped() {
  local pattern="$1"
  if [ "$have_rg" -eq 1 ]; then
    rg -l --hidden \
      -g '*.java' \
      -g '*.kt' \
      -g '*.kts' \
      -g '*.groovy' \
      -g '*.scala' \
      -g '*.py' \
      -g '*.js' \
      -g '*.jsx' \
      -g '*.ts' \
      -g '*.tsx' \
      -g '*.go' \
      -g '*.rs' \
      -g '*.rb' \
      -g '*.php' \
      -g '*.cs' \
      -g '!**/.git/**' \
      -g '!**/node_modules/**' \
      -g '!**/target/**' \
      -g '!**/dist/**' \
      -g '!**/build/**' \
      -g '!**/coverage/**' \
      -g '!**/out/**' \
      -g '!**/vendor/**' \
      -g '!**/.next/**' \
      -g '!**/.turbo/**' \
      -g '!**/.gradle/**' \
      -g '!**/.idea/**' \
      -g '!**/.vscode/**' \
      -g '!docs/**' \
      -g '!**/src/test/**' \
      -g '!**/tests/**' \
      -g '!**/test/**' \
      -g '!**/__tests__/**' \
      -g '!**/spec/**' \
      "$pattern" . || true
  else
    while IFS= read -r -d '' file; do
      if grep -qE "$pattern" "$file"; then
        printf '%s\n' "$file"
      fi
    done < <(code_file_list)
  fi | sort | limit_output
}

printf '## root markdown\n'
find_scoped -maxdepth 1 -type f \( -name '*.md' -o -name '*.MD' \) -print

print_section 'ai-facing docs and agent assets'
find_scoped -maxdepth 4 -type f \( \
  -name 'AGENTS.md' -o \
  -name 'CLAUDE.md' -o \
  -name 'GEMINI.md' -o \
  -name 'CODEX.md' -o \
  -name '.cursorrules' -o \
  -name 'copilot-instructions.md' \
\) -print
find_scoped -maxdepth 4 -type d \( \
  -path './docs/agent' -o \
  -path './.agents' -o \
  -path './.cursor' \
\) -print

print_section 'top-level directories'
find_scoped -maxdepth 1 -mindepth 1 -type d -print

print_section 'build and workspace files'
find_scoped -maxdepth 4 -type f \( \
  -name 'pom.xml' -o \
  -name 'build.gradle' -o \
  -name 'build.gradle.kts' -o \
  -name 'settings.gradle' -o \
  -name 'settings.gradle.kts' -o \
  -name 'pyproject.toml' -o \
  -name 'requirements.txt' -o \
  -name 'setup.py' -o \
  -name 'Pipfile' -o \
  -name 'go.mod' -o \
  -name 'Cargo.toml' -o \
  -name 'composer.json' -o \
  -name 'Gemfile' -o \
  -name 'package.json' -o \
  -name 'pnpm-workspace.yaml' -o \
  -name 'turbo.json' -o \
  -name 'nx.json' -o \
  -name 'lerna.json' -o \
  -name 'Makefile' \
\) -print

print_section 'lockfiles and package manager files'
find_scoped -maxdepth 4 -type f \( \
  -name 'package-lock.json' -o \
  -name 'yarn.lock' -o \
  -name 'pnpm-lock.yaml' -o \
  -name 'poetry.lock' -o \
  -name 'Pipfile.lock' -o \
  -name 'Cargo.lock' -o \
  -name 'composer.lock' -o \
  -name 'Gemfile.lock' -o \
  -name 'go.sum' \
\) -print

print_section 'source root candidates'
find_scoped -maxdepth 4 -type d \( \
  -name 'src' -o \
  -name 'app' -o \
  -name 'apps' -o \
  -name 'cmd' -o \
  -name 'internal' -o \
  -name 'pkg' -o \
  -name 'services' -o \
  -name 'packages' -o \
  -name 'libs' -o \
  -name 'modules' \
\) -print

print_section 'startup framework entrypoint candidates'
search_code_scoped "@SpringBootApplication|FastAPI\\s*\\(|Flask\\s*\\(|uvicorn\\.run\\s*\\(|NestFactory\\.create\\s*\\(|express\\s*\\(|fastify\\s*\\(|gin\\.Default\\s*\\(|fiber\\.New\\s*\\(|echo\\.New\\s*\\(|typer\\.Typer\\s*\\(|click\\.(group|command)\\s*\\(|cobra\\.Command"

print_section 'fallback main function candidates'
search_code_scoped "public\\s+static\\s+void\\s+main\\s*\\(|if __name__ == ['\\\"]__main__['\\\"]|func\\s+main\\s*\\("

print_section 'config and env files'
find_scoped -type f \( \
  -name 'application*.properties' -o \
  -name 'application*.yml' -o \
  -name 'application*.yaml' -o \
  -name 'bootstrap*.properties' -o \
  -name 'bootstrap*.yml' -o \
  -name 'bootstrap*.yaml' -o \
  -name '.env' -o \
  -name '.env.*' -o \
  -path '*/config/*.properties' -o \
  -path '*/config/*.yml' -o \
  -path '*/config/*.yaml' -o \
  -path '*/config/*.json' -o \
  -path '*/config/*.toml' -o \
  -path '*/configs/*.properties' -o \
  -path '*/configs/*.yml' -o \
  -path '*/configs/*.yaml' -o \
  -path '*/configs/*.json' -o \
  -path '*/configs/*.toml' \
\) -print

print_section 'config class candidates'
search_code_scoped "@Configuration|@ConfigurationProperties|@PropertySource|@EnableConfigurationProperties"

print_section 'controller router and webhook candidates'
search_code_scoped "@RestController([^A-Za-z]|$)|@Controller([^A-Za-z]|$)|@RequestMapping|@GetMapping|@PostMapping|RouterFunction|APIRouter|Blueprint\\s*\\(|express\\.Router\\s*\\(|koa-router|createRouter\\s*\\("

print_section 'rpc and service integration candidates'
search_code_scoped "@DubboService|@Reference|DubboReference|grpc\\.NewServer|grpc\\.Dial|FeignClient|RestTemplate|WebClient|thrift|HttpService"

print_section 'spring dependency injection candidates'
search_code_scoped '@(Autowired|Resource|Inject|Qualifier|Bean|Component|Service|Repository|Controller|RestController|Configuration)'

print_section 'rpc dependency injection candidates'
search_code_scoped '@(Reference|DubboReference|DubboService)|org\.apache\.dubbo|com\.alibaba\.dubbo'

print_section 'private dependency field candidates'
search_code_scoped 'private[[:space:]]+[^;]*(Service|Mapper|Repository|Client|Facade|Adapter|Template|Producer|Consumer)[[:space:]]+[A-Za-z_][A-Za-z0-9_]*[[:space:]]*;'

print_section 'post-change review cue'
search_scoped 'dependency injection|injection annotation|@Reference|@Autowired|@Resource|constructor injection|待核实|需人工确认'

print_section 'scheduler listener and worker candidates'
search_code_scoped "@Scheduled|@XxlJob|@KafkaListener|@RabbitListener|@RocketMQMessageListener|implements MessageListener|@EventListener|@SqsListener|@JmsListener|@RabbitHandler|@KafkaHandler|celery|@shared_task|Sidekiq|BullMQ|Agenda"

print_section 'persistence migration and schema candidates'
find_scoped -type f \( \
  -name '*Mapper.xml' -o \
  -name '*.sql' -o \
  -name 'schema.prisma' -o \
  -name 'alembic.ini' -o \
  -name 'liquibase*.xml' -o \
  -path '*/db/migration/*' -o \
  -path '*/migrations/*' -o \
  -path '*/flyway/*' \
\) -print
search_code_scoped "@Mapper|JpaRepository|CrudRepository|MongoRepository|Repository<|@Entity|@Table|TableName"

print_section 'external client and adapter candidates'
search_code_scoped "FeignClient|RestTemplate|WebClient|OkHttpClient|HttpClient|axios\\.create|fetch\\(|requests\\.|httpx\\.|grpc\\.Dial"

print_section 'container ci and deploy files'
find_scoped -maxdepth 5 -type f \( \
  -name 'Dockerfile' -o \
  -name 'Dockerfile.*' -o \
  -name 'docker-compose.yml' -o \
  -name 'docker-compose.yaml' -o \
  -name 'docker-compose.*.yml' -o \
  -name 'docker-compose.*.yaml' -o \
  -name 'Jenkinsfile' -o \
  -name '.gitlab-ci.yml' -o \
  -path './.github/workflows/*' -o \
  -path '*/helm/*' -o \
  -path '*/charts/*' -o \
  -path '*/k8s/*' -o \
  -path '*/deploy/*' \
\) -print

print_section 'test directories and files'
find_scoped -type d \( -path '*/src/test' -o -path '*/src/test/java' -o -path '*/tests' \) -print
find_scoped -type f \( -path '*/src/test/*' -o -path '*/tests/*' \) -print
