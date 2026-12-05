#!/usr/bin/env bash
# Reset và tạo lại nhanh dữ liệu mô phỏng StudyLens bằng một lệnh (dùng giữa các lượt usability test).
# Chạy từ thư mục gốc của repo:
#   ./scripts/reset-db.sh                 # Reset nhanh dữ liệu mô phỏng (giữ file SQLite)
#   ./scripts/reset-db.sh --fresh         # Xóa hẳn file SQLite, chạy lại migration từ đầu và seed mới
#   ./scripts/reset-db.sh --today 2026-11-12  # Chuyển tiếp tham số tùy chọn tới app.seed.seed_data

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
DATA_DIR="$BACKEND_DIR/data"
DB_FILE="$DATA_DIR/studylens.db"

FRESH=0
SEED_ARGS=()

for arg in "$@"; do
  if [ "$arg" = "--fresh" ]; then
    FRESH=1
  else
    SEED_ARGS+=("$arg")
  fi
done

if [ -f "$BACKEND_DIR/.venv/Scripts/python.exe" ]; then
  VENV_PYTHON="$BACKEND_DIR/.venv/Scripts/python.exe"
elif [ -f "$BACKEND_DIR/.venv/bin/python" ]; then
  VENV_PYTHON="$BACKEND_DIR/.venv/bin/python"
else
  echo "Lỗi: Chưa thấy backend/.venv. Hãy chạy ./scripts/setup.sh trước." >&2
  exit 1
fi

mkdir -p "$DATA_DIR"
cd "$BACKEND_DIR"

if [ "$FRESH" -eq 1 ]; then
  echo "==> [StudyLens] Xóa file CSDL cũ và chạy lại migration từ đầu..."
  if ! rm -f "$DB_FILE" "${DB_FILE}-wal" "${DB_FILE}-shm"; then
    echo "Lỗi: Không thể xóa '$DB_FILE' (có thể uvicorn đang mở file). Hãy dừng server trước khi dùng --fresh, hoặc chạy ./scripts/reset-db.sh (không có --fresh) để reset nhanh." >&2
    exit 1
  fi
  "$VENV_PYTHON" -m alembic upgrade head
  "$VENV_PYTHON" -m app.seed.seed_data "${SEED_ARGS[@]}"
else
  echo "==> [StudyLens] Reset nhanh dữ liệu mô phỏng cho phiên usability test..."
  "$VENV_PYTHON" -m alembic upgrade head
  "$VENV_PYTHON" -m app.seed.seed_data --reset "${SEED_ARGS[@]}"
fi

echo ""
echo "==> Sẵn sàng cho phiên usability test tiếp theo!"
echo "    Tài khoản khuyến nghị: sv02 | Mật khẩu: Demo@123"
