#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/root/autodl-tmp/Teacher_Assistant_AI"
BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"
RUNTIME_DIR="$PROJECT_DIR/.runtime"
LOG_DIR="$PROJECT_DIR/logs"
CONDA_BASE="/root/miniconda3"

mkdir -p "$RUNTIME_DIR" "$LOG_DIR"

source "$CONDA_BASE/etc/profile.d/conda.sh"
conda activate teacher_ai

export PYTHONUNBUFFERED=1
export PYTHONPATH="$BACKEND_DIR:${PYTHONPATH:-}"

if [ -f "$PROJECT_DIR/.env" ]; then
  set -a
  source "$PROJECT_DIR/.env"
  set +a
fi

if [ -f "$BACKEND_DIR/.env" ]; then
  set -a
  source "$BACKEND_DIR/.env"
  set +a
fi

cleanup_old() {
  pkill -f "$PROJECT_DIR/backend/main.py" || true
  pkill -f "$PROJECT_DIR/frontend.*vite" || true
  pkill -f "$PROJECT_DIR/backend/Login/login.py" || true
  pkill -f "$PROJECT_DIR/backend/Paper_marking/marking.py" || true
  pkill -f "$PROJECT_DIR/backend/Paper_composition/main.py" || true
  pkill -f "$PROJECT_DIR/backend/achievement_analysis/data_analyzer.py" || true
  pkill -f "$PROJECT_DIR/backend/Code_correction/Code_correction.py" || true
  pkill -f "$PROJECT_DIR/backend/Prompt_arena/main.py" || true
  pkill -f "$PROJECT_DIR/backend/study_assistant.py" || true
  pkill -f "$PROJECT_DIR/backend/OpenMAIC" || true
}

wait_for_port() {
  local port="$1"
  local retries="${2:-60}"
  local delay="${3:-2}"
  python - "$port" "$retries" "$delay" <<'PY'
import socket
import sys
import time
port = int(sys.argv[1])
retries = int(sys.argv[2])
delay = float(sys.argv[3])
for _ in range(retries):
    s = socket.socket()
    s.settimeout(0.5)
    try:
        s.connect(("127.0.0.1", port))
        s.close()
        sys.exit(0)
    except OSError:
        time.sleep(delay)
    finally:
        s.close()
sys.exit(1)
PY
}

cleanup_old
sleep 2

nohup python "$BACKEND_DIR/main.py" -l INFO > "$LOG_DIR/backend-manager.log" 2>&1 &
echo $! > "$RUNTIME_DIR/backend-manager.pid"

nohup pnpm --dir "$FRONTEND_DIR" run dev --host 0.0.0.0 > "$LOG_DIR/frontend.log" 2>&1 &
echo $! > "$RUNTIME_DIR/frontend.pid"

wait_for_port 5000 90 2
wait_for_port 6006 90 2

echo "Teacher Assistant AI started successfully"
echo "Frontend: http://127.0.0.1:6006"
