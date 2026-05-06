#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/root/autodl-tmp/Teacher_Assistant_AI"
RUNTIME_DIR="$PROJECT_DIR/.runtime"

kill_by_pidfile() {
  local pidfile="$1"
  if [ -f "$pidfile" ]; then
    local pid
    pid="$(cat "$pidfile" 2>/dev/null || true)"
    if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
      kill "$pid" || true
      sleep 2
      kill -9 "$pid" 2>/dev/null || true
    fi
    rm -f "$pidfile"
  fi
}

kill_by_pidfile "$RUNTIME_DIR/frontend.pid"
kill_by_pidfile "$RUNTIME_DIR/backend-manager.pid"

pkill -f "$PROJECT_DIR/frontend.*vite" || true
pkill -f "$PROJECT_DIR/backend/main.py" || true
pkill -f "$PROJECT_DIR/backend/Login/login.py" || true
pkill -f "$PROJECT_DIR/backend/Paper_marking/marking.py" || true
pkill -f "$PROJECT_DIR/backend/Paper_composition/main.py" || true
pkill -f "$PROJECT_DIR/backend/achievement_analysis/data_analyzer.py" || true
pkill -f "$PROJECT_DIR/backend/Code_correction/Code_correction.py" || true
pkill -f "$PROJECT_DIR/backend/Prompt_arena/main.py" || true
pkill -f "$PROJECT_DIR/backend/OpenMAIC" || true

echo "Teacher Assistant AI stopped"
