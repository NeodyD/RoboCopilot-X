#!/usr/bin/env bash
# Local dev environment bootstrap.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "==> Creating Python virtual environment"
python3 -m venv backend/.venv
# shellcheck source=/dev/null
source backend/.venv/bin/activate
pip install --upgrade pip
pip install -e "backend[dev]"

echo "==> Installing frontend deps"
( cd frontend && (pnpm install --frozen-lockfile || pnpm install || npm install) )

echo "==> Copying .env.example → .env (if missing)"
[ -f .env ] || cp .env.example .env

echo "==> Done. Run 'make dev' to start backend + frontend."