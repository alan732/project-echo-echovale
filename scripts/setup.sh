#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "Setting up PROJECT ECHO backend..."
cd "$ROOT/backend"
if command -v uv >/dev/null 2>&1; then
  [ -d .venv ] || uv venv .venv
  uv pip install -r requirements.txt
else
  [ -d .venv ] || python3 -m venv .venv
  ./.venv/bin/pip install -r requirements.txt
fi
[ -f .env ] || cp .env.example .env

echo "Setting up PROJECT ECHO frontend..."
cd "$ROOT/frontend"
npm install

echo "Setup complete!"
