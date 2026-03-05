# # #!/bin/bash
# # # ./start_all.sh

# echo "Activating virtual environment..."
# source "$(dirname "$0")/venv/bin/activate"

# echo "Starting backend..."
# cd "$(dirname "$0")/backend" || exit
# uvicorn app.main:app --reload &

# sleep 3

# echo "Starting frontend..."
# cd ../frontend || exit
# npm start

#!/bin/bash

set -e

PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
BACKEND_PORT=8000
FRONTEND_PORT=3000

echo "Stopping old backend..."
fuser -k ${BACKEND_PORT}/tcp 2>/dev/null || true

echo "Stopping old frontend..."
fuser -k ${FRONTEND_PORT}/tcp 2>/dev/null || true

echo "Activating virtual environment..."
source "$PROJECT_ROOT/venv/bin/activate"

echo "Starting backend..."
cd "$PROJECT_ROOT/backend"
uvicorn app.main:app --reload --host 0.0.0.0 --port ${BACKEND_PORT} \
  2>&1 | sed 's/^/[BACKEND] /' &

sleep 3

echo "Starting frontend..."
cd "$PROJECT_ROOT/frontend"
npm start 2>&1 | sed 's/^/[FRONTEND] /' &

wait
