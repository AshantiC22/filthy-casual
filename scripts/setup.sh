#!/usr/bin/env bash
# First-time setup on macOS / Linux. Same steps as scripts/setup.ps1. Safe to run again.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"

command -v git >/dev/null || { echo "Git is missing."; exit 1; }
command -v node >/dev/null || { echo "Node.js 20.19+ is missing."; exit 1; }
command -v python3 >/dev/null || { echo "Python 3.10+ is missing."; exit 1; }
node -e 'const [a,b]=process.versions.node.split(".").map(Number); process.exit(a>20||(a===20&&b>=19)?0:1)' \
  || { echo "Node $(node -v) is too old (Vite needs 20.19+)."; exit 1; }
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' || { echo "Python 3.10+ is needed."; exit 1; }

cd "$root/api"
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check -q -r requirements.txt
[ -f .env ] || { cp .env.example .env; echo "Created api/.env from .env.example"; }
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_catalog

cd "$root/web"
npm ci --no-audit --no-fund

echo
echo "Done. Start the store with the 'Start store' task (Ctrl+Shift+B in VS Code)."
echo "Storefront: http://localhost:5173   API: http://127.0.0.1:8000/api/health"
