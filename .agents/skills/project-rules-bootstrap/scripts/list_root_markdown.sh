#!/usr/bin/env bash
set -euo pipefail

repo_root="${1:-.}"

find "$repo_root" -maxdepth 1 -type f \( -name '*.md' -o -name '*.MD' \) | sort
