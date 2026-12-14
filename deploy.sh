#!/usr/bin/env bash
set -euo pipefail

REMOTE="${REMOTE:-mydevil:domains/przybyl.it/public_html/}"
cd "$(dirname "$0")"

rsync -rltvz --chmod=D755,F644 \
  --exclude='.git/' --exclude='.venv/' --exclude='.gitignore' --exclude='.DS_Store' \
  --exclude='.ga-*.json' --exclude='AGENTS.md' --exclude='README.md' --exclude='deploy.sh' \
  --exclude='preview/' --exclude='explorations/' \
  "$@" ./ "$REMOTE"
