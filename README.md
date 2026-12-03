# StudyLens

Hệ thống web phân tích kết quả học tập và gợi ý ôn tập cá nhân hóa **kèm lý do giải thích có thể kiểm chứng** dành cho sinh viên.

## 1. Tổng quan Kiến trúc & Công nghệ

- **Frontend (`frontend/`)**: React, TypeScript, Vite, React Router, TanStack Query, Recharts, CSS Modules + Design Tokens, Vitest.
- **Backend (`backend/`)**: Python 3.12, FastAPI, SQLAlchemy 2.1, Alembic, Pydantic, bcrypt + JWT HS256, Pytest, Ruff.
- **Cơ sở dữ liệu**: SQLite (`backend/data/studylens.db` — tạo tự động qua Alembic migration và script seed dữ liệu mô phỏng).

Chi tiết quyết định công nghệ và lý do lựa chọn: [`docs/01-requirements/tech-stack-decision.md`](./docs/01-requirements/tech-stack-decision.md).

## 2. Hướng dẫn Chạy Nhanh (Backend)

Xem hướng dẫn chi tiết tại [`backend/README.md`](./backend/README.md).

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1 | Linux/macOS: source .venv/bin/activate
pip install -r requirements-dev.txt
copy .env.example .env                      # Linux/macOS: cp .env.example .env

# Khởi tạo cơ sở dữ liệu và dữ liệu mô phỏng (5 sinh viên sv01..sv05, mật khẩu chung: Demo@123)
alembic upgrade head
python -m app.seed.seed_data

# Chạy máy chủ phát triển (http://127.0.0.1:8000 | Swagger: http://127.0.0.1:8000/docs)
uvicorn app.main:app --reload

# Chạy kiểm thử và kiểm tra chất lượng mã
pytest
ruff check .
```

## 3. Cấu trúc Tài liệu Dự án (`docs/`)

| Tài liệu | Nội dung chính |
|---|---|
| [`docs/01-requirements/mvp-scope.md`](./docs/01-requirements/mvp-scope.md) | Phạm vi MVP, tiêu chí hoàn thành (DoD) và các mốc kiểm soát M1–M6 |
| [`docs/01-requirements/requirements.md`](./docs/01-requirements/requirements.md) | Bảng tra cứu tập trung yêu cầu chức năng (`FR01`–`FR12`) và phi chức năng (`NFR01`–`NFR11`) |
| [`docs/01-requirements/tech-stack-decision.md`](./docs/01-requirements/tech-stack-decision.md) | Quyết định công nghệ chính thức và kiến trúc tổng quát |
| [`docs/03-api/openapi.yaml`](./docs/03-api/openapi.yaml) | Hợp đồng API OpenAPI 3.1 giữa Frontend và Backend |
| [`docs/03-api/metrics-definition.md`](./docs/03-api/metrics-definition.md) | Định nghĩa công thức tính chỉ số, ngưỡng phân loại, xu hướng và điểm ưu tiên gợi ý |
| [`docs/03-api/db-schema.md`](./docs/03-api/db-schema.md) | Thiết kế 7 bảng CSDL, sơ đồ ERD và từ điển dữ liệu |
| [`docs/03-api/seed-data-design.md`](./docs/03-api/seed-data-design.md) | Thiết kế 5 hồ sơ sinh viên mô phỏng (`sv01`..`sv05`) và kết quả kỳ vọng |

## 4. Dành cho AI Agents
- Đọc [`AGENTS.md`](./AGENTS.md) để nắm ngữ cảnh toàn cục và nguyên tắc làm việc.
- Các quy tắc miền nằm tại `.agents/rules/` và quy trình thực hiện tác vụ nằm tại `.agents/skills/`.
