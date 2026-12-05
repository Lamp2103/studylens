#!/usr/bin/env bash
# Cài đặt môi trường phát triển StudyLens từ máy sạch (Backend + Frontend).
# Chạy từ thư mục gốc của repo:
#   ./scripts/setup.sh

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"

echo "==> [StudyLens] Bắt đầu cài đặt môi trường từ máy sạch..."

# 1. Kiểm tra Python
if command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON_BIN="python"
else
  echo "Lỗi: Không tìm thấy Python 3.12 (hoặc 3.11). Vui lòng cài Python trước." >&2
  exit 1
fi

# 2. Kiểm tra Node.js & npm
if ! command -v node >/dev/null 2>&1 || ! command -v npm >/dev/null 2>&1; then
  echo "Lỗi: Không tìm thấy Node.js / npm. Vui lòng cài Node.js LTS (xem frontend/.nvmrc)." >&2
  exit 1
fi

echo "    Python : $($PYTHON_BIN --version)"
echo "    Node.js: $(node --version) | npm: $(npm --version)"

# 3. Cài đặt Backend
echo ""
echo "==> [1/2] Thiết lập Backend ($BACKEND_DIR)..."
cd "$BACKEND_DIR"

if [ ! -d ".venv" ]; then
  echo "    Tạo môi trường ảo .venv..."
  "$PYTHON_BIN" -m venv .venv
fi

if [ -f ".venv/Scripts/python.exe" ]; then
  VENV_PYTHON="$BACKEND_DIR/.venv/Scripts/python.exe"
else
  VENV_PYTHON="$BACKEND_DIR/.venv/bin/python"
fi

echo "    Cài đặt thư viện Python (requirements-dev.txt)..."
"$VENV_PYTHON" -m pip install --upgrade pip >/dev/null
"$VENV_PYTHON" -m pip install -r requirements-dev.txt

if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "    Đã tạo backend/.env từ .env.example"
fi

echo "    Chạy Alembic migration và khởi tạo dữ liệu mô phỏng..."
"$VENV_PYTHON" -m alembic upgrade head
"$VENV_PYTHON" -m app.seed.seed_data --reset

# 4. Cài đặt Frontend
echo ""
echo "==> [2/2] Thiết lập Frontend ($FRONTEND_DIR)..."
cd "$FRONTEND_DIR"

if [ -f "package-lock.json" ]; then
  npm ci
else
  npm install
fi

if [ ! -f ".env" ] && [ -f ".env.example" ]; then
  cp .env.example .env
  echo "    Đã tạo frontend/.env từ .env.example"
fi

echo "    Kiểm tra build production Frontend..."
npm run build

echo ""
echo "==> Hoàn tất cài đặt StudyLens!"
echo "    Chạy dự án    : ./scripts/run-dev.sh"
echo "    Reset dữ liệu : ./scripts/reset-db.sh"
echo "    Tài khoản demo: sv01 .. sv05 | Mật khẩu: Demo@123"
echo "    Lưu ý bảo mật : Khi đặt ENVIRONMENT=production trong backend/.env, BẮT BUỘC đặt SECRET_KEY riêng!"
