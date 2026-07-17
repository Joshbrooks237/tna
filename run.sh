#!/usr/bin/env bash
# Production run: build the frontend (if needed) and serve the whole app
# from the FastAPI backend on http://localhost:7077
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"

# ---- frontend build ----
cd "$ROOT/frontend"
if [ ! -d node_modules ]; then
  echo "Installing frontend dependencies..."
  npm install
fi
echo "Building frontend..."
npm run build

# ---- backend ----
cd "$ROOT/backend"
if [ ! -d .venv ]; then
  echo "Creating Python virtualenv..."
  python3 -m venv .venv
  ./.venv/bin/pip install --upgrade pip
  ./.venv/bin/pip install -r requirements.txt
fi

echo ""
echo "Starting on http://localhost:7077"
echo "(Set OPENAI_API_KEY or ANTHROPIC_API_KEY first to enable AI narrative analysis.)"
echo ""
exec ./.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 7077
