#!/usr/bin/env bash
# Khởi chạy đồng thời Backend (FastAPI :8000) và Frontend (Vite :5173) cho StudyLens.
# Chạy từ thư mục gốc của repo:
#   ./scripts/run-dev.sh

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"

if [ -f "$BACKEND_DIR/.venv/Scripts/python.exe" ]; then
  VENV_PYTHON="$BACKEND_DIR/.venv/Scripts/python.exe"
elif [ -f "$BACKEND_DIR/.venv/bin/python" ]; then
  VENV_PYTHON="$BACKEND_DIR/.venv/bin/python"
else
  echo "Lỗi: Chưa thấy backend/.venv. Hãy chạy ./scripts/setup.sh trước." >&2
  exit 1
fi

if [ ! -d "$FRONTEND_DIR/node_modules" ]; then
  echo "Lỗi: Chưa thấy frontend/node_modules. Hãy chạy ./scripts/setup.sh trước." >&2
  exit 1
fi

BACKEND_PID=""
FRONTEND_PID=""

cleanup() {
  echo ""
  echo "==> Đang dừng StudyLens..."
  if [ -n "$BACKEND_PID" ] && kill -0 "$BACKEND_PID" 2>/dev/null; then
    kill "$BACKEND_PID" 2>/dev/null || true
  fi
  if [ -n "$FRONTEND_PID" ] && kill -0 "$FRONTEND_PID" 2>/dev/null; then
    kill "$FRONTEND_PID" 2>/dev/null || true
  fi
}

trap cleanup INT TERM EXIT

echo "==> Khởi động StudyLens..."
echo "    Backend API : http://127.0.0.1:8000 (Swagger: http://127.0.0.1:8000/docs)"
echo "    Frontend UI : http://127.0.0.1:5173"
echo "    Tài khoản   : sv01 .. sv05 | Mật khẩu: Demo@123"
echo "    Nhấn Ctrl+C để dừng cả hai máy chủ."
echo ""

(
  cd "$BACKEND_DIR"
  exec "$VENV_PYTHON" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
) &
BACKEND_PID=$!

(
  cd "$FRONTEND_DIR"
  exec npm run dev -- --host 127.0.0.1 --port 5173
) &
FRONTEND_PID=$!

wait "$BACKEND_PID" "$FRONTEND_PID"
