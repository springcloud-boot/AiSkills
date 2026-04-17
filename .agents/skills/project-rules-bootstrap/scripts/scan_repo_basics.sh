#!/usr/bin/env bash
set -euo pipefail

repo_root="${1:-.}"
cd "$repo_root"

have_rg=0
if command -v rg >/dev/null 2>&1; then
  have_rg=1
fi

printf '## root markdown\n'
find . -maxdepth 1 -type f \( -name '*.md' -o -name '*.MD' \) | sort

printf '\n## build files\n'
find . -maxdepth 2 -type f \( \
  -name 'pom.xml' -o \
  -name 'build.gradle' -o \
  -name 'build.gradle.kts' -o \
  -name 'settings.gradle' -o \
  -name 'settings.gradle.kts' -o \
  -name 'package.json' -o \
  -name 'Makefile' \
\) | sort

printf '\n## startup candidates\n'
if [ "$have_rg" -eq 1 ]; then
  rg -l 'SpringBootApplication|public static void main\\s*\\(' . || true
else
  grep -RIl 'SpringBootApplication\|public static void main[[:space:]]*(' . || true
fi

printf '\n## config files\n'
find . -type f \( \
  -name 'application*.properties' -o \
  -name 'application*.yml' -o \
  -name 'application*.yaml' -o \
  -name 'bootstrap*.properties' -o \
  -name 'bootstrap*.yml' -o \
  -name 'bootstrap*.yaml' \
\) | sort

printf '\n## controller and router candidates\n'
if [ "$have_rg" -eq 1 ]; then
  rg -l '@Controller|@RestController|@RequestMapping|RouterFunction|Route' . || true
else
  grep -RIl '@Controller\|@RestController\|@RequestMapping\|RouterFunction\|Route' . || true
fi

printf '\n## scheduler and listener candidates\n'
if [ "$have_rg" -eq 1 ]; then
  rg -l '@Scheduled|@XxlJob|@KafkaListener|@RabbitListener|@RocketMQMessageListener|implements MessageListener' . || true
else
  grep -RIl '@Scheduled\|@XxlJob\|@KafkaListener\|@RabbitListener\|@RocketMQMessageListener\|implements MessageListener' . || true
fi

printf '\n## test directories and files\n'
find . -type d \( -path '*/src/test' -o -path '*/src/test/java' -o -path '*/tests' \) | sort
find . -type f \( -path '*/src/test/*' -o -path '*/tests/*' \) | sort | sed -n '1,120p'
