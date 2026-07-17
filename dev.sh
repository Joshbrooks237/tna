#!/usr/bin/env bash
# Development run: backend on 7077 (API) + Vite dev server on 5173 with
# hot reload. Open http://localhost:5173 (it proxies /api to 7077).
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"

cd "$ROOT/backend"
if [ ! -d .venv ]; then
  python3 -m venv .venv
  ./.venv/bin/pip install --upgrade pip
  ./.venv/bin/pip install -r requirements.txt
fi
./.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 7077 --reload &
BACKEND_PID=$!
trap "kill $BACKEND_PID 2>/dev/null" EXIT

cd "$ROOT/frontend"
if [ ! -d node_modules ]; then npm install; fi
echo ""
echo "Backend API: http://localhost:7077   Frontend (dev): http://localhost:5173"
echo ""
npm run dev
