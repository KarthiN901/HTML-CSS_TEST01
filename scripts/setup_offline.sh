#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

python3 - <<'PY'
from server.app import init_db
init_db()
print('Database initialized.')
PY

echo "Offline setup complete."
echo "Run: ./scripts/run_server.sh"
