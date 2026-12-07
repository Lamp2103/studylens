# StudyLens

Hệ thống web phân tích kết quả học tập và gợi ý ôn tập cá nhân hóa **kèm lý do giải thích có thể kiểm chứng** dành cho sinh viên.

## 1. Tổng quan Kiến trúc & Công nghệ

- **Frontend (`frontend/`)**: React 19, TypeScript, Vite, React Router, TanStack Query, Recharts, CSS Modules + Design Tokens, Vitest, ESLint, Prettier (Node.js `24.14.1` — xem `frontend/.nvmrc`).
- **Backend (`backend/`)**: Python 3.12, FastAPI, SQLAlchemy 2.1, Alembic, Pydantic, bcrypt + JWT HS256, Pytest, Ruff (xem `backend/.python-version`).
- **Cơ sở dữ liệu**: SQLite (`backend/data/studylens.db` — tạo tự động qua Alembic migration và script seed dữ liệu mô phỏng).

Chi tiết quyết định công nghệ và lý do lựa chọn: [`docs/01-requirements/tech-stack-decision.md`](./docs/01-requirements/tech-stack-decision.md).

---

## 2. Hướng dẫn Cài đặt & Chạy Nhanh

### 2.0. Cài đặt & Chạy tự động bằng Script (Khuyến nghị)

Trên Linux, macOS hoặc **Git Bash (Windows)**, chạy từ thư mục gốc của repo:

```bash
# Cài đặt môi trường từ máy sạch (tạo .venv, cài gói, migrate DB, seed dữ liệu, npm ci)
./scripts/setup.sh

# Khởi chạy đồng thời Backend (http://127.0.0.1:8000) và Frontend (http://127.0.0.1:5173)
./scripts/run-dev.sh

# Reset và seed lại nhanh dữ liệu mô phỏng bằng một lệnh (dùng giữa các phiên usability test)
./scripts/reset-db.sh          # Linux / macOS / Git Bash (thêm --fresh để xóa hẳn DB và migrate từ đầu)
.\scripts\reset-db.ps1         # Windows PowerShell (thêm -Fresh để xóa hẳn DB và migrate từ đầu)
```

> **Tài khoản mô phỏng (dữ liệu thử nghiệm, `is_synthetic = true`)**: `sv01`, `sv02`, `sv03`, `sv04`, `sv05` — mật khẩu chung: `Demo@123`. Khuyến nghị dùng **`sv02`** để trải nghiệm đầy đủ cả 3 nhóm Mạnh/Trung bình/Yếu và 3 gợi ý ôn tập có giải thích.
>
> **Lưu ý bảo mật khi chạy Production (`ENVIRONMENT=production`)**: Bắt buộc đặt biến `SECRET_KEY` riêng, đủ dài và ngẫu nhiên trong `backend/.env` (ví dụ sinh bằng `python -c "import secrets; print(secrets.token_urlsafe(32))"`). Ứng dụng sẽ tự động từ chối khởi động nếu giữ `SECRET_KEY` mặc định khi `ENVIRONMENT=production`.

### 2.1. Cài đặt thủ công – Backend (`backend/`)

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

### 2.2. Frontend (`frontend/`)

Yêu cầu Node.js bản LTS (khuyến nghị khớp `frontend/.nvmrc`: `24.14.1`).

```bash
cd frontend
npm ci                                      # cài đúng phiên bản khóa trong package-lock.json
copy .env.example .env                      # Linux/macOS: cp .env.example .env

# Chạy dev server (mặc định http://127.0.0.1:5173, gọi Backend tại http://127.0.0.1:8000)
npm run dev

# Kiểm tra chất lượng mã, kiểu dữ liệu, kiểm thử và build
npm run lint
npm run format:check
npm run typecheck
npm run test
npm run build
```

> Lưu ý: Đặt `VITE_USE_MOCKS=true` trong `frontend/.env` nếu muốn chạy giao diện với dữ liệu mẫu độc lập khỏi Backend.

---

## 3. Cấu trúc Tài liệu Dự án (`docs/`)

| Tài liệu | Nội dung chính |
|---|---|
| [`docs/01-requirements/mvp-scope.md`](./docs/01-requirements/mvp-scope.md) | Phạm vi MVP, tiêu chí hoàn thành (DoD) và các mốc kiểm soát M1–M6 |
| [`docs/01-requirements/tech-stack-decision.md`](./docs/01-requirements/tech-stack-decision.md) | Quyết định công nghệ chính thức và kiến trúc tổng quát |
| [`docs/02-research/personas.md`](./docs/02-research/personas.md) | Tổng hợp nhu cầu người dùng, 2 persona và 3 kịch bản sử dụng |
| [`docs/03-api/openapi.yaml`](./docs/03-api/openapi.yaml) | Hợp đồng API OpenAPI 3.1 giữa Frontend và Backend (kèm 16 file JSON mẫu tại `docs/03-api/examples/`) |
| [`docs/03-api/metrics-definition.md`](./docs/03-api/metrics-definition.md) | Định nghĩa công thức tính chỉ số, ngưỡng phân loại, xu hướng và điểm ưu tiên gợi ý |
| [`docs/03-api/db-schema.md`](./docs/03-api/db-schema.md) | Thiết kế 7 bảng CSDL, sơ đồ ERD và từ điển dữ liệu |
| [`docs/03-api/seed-data-design.md`](./docs/03-api/seed-data-design.md) | Thiết kế 5 hồ sơ sinh viên mô phỏng (`sv01`..`sv05`) và kết quả kỳ vọng |
| [`docs/04-design/figma-link.md`](./docs/04-design/figma-link.md) | Liên kết file Figma và 5 màn hình Wireframe low-fi (`W1-A2`) |
| [`docs/04-design/component-list.md`](./docs/04-design/component-list.md) | Danh sách thành phần giao diện UI và ma trận sử dụng trên 5 màn hình (`W1-A4`) |
| [`docs/05-testing/usability-test-plan.md`](./docs/05-testing/usability-test-plan.md) | Kế hoạch kiểm thử khả năng sử dụng, 5 nhiệm vụ mẫu, phiếu quan sát và mẫu thông báo `NFR07` |
| [`docs/05-testing/sus-questionnaire.md`](./docs/05-testing/sus-questionnaire.md) | Bảng câu hỏi SUS tiếng Việt, công thức tính điểm và bảng tổng hợp kết quả |
| [`docs/05-testing/performance-benchmark.md`](./docs/05-testing/performance-benchmark.md) | Kết quả đo hiệu năng mọi endpoint `GET` theo `NFR02` (< 2 giây) |
| [`docs/06-report/technical-architecture-chapter.md`](./docs/06-report/technical-architecture-chapter.md) | Bản nháp chương kỹ thuật: kiến trúc, schema 7 bảng, hợp đồng API, dữ liệu mô phỏng và giới hạn (`W5-B7`) |
| [`docs/06-report/evaluation-chapter.md`](./docs/06-report/evaluation-chapter.md) | Bản nháp chương đánh giá: phương pháp đánh giá, kết quả kiểm thử kỹ thuật `NFR01`–`NFR11` và giới hạn (`W5-C7`) |

## 4. Quy ước Đóng góp & AI Agents
- Quy ước nhánh Git, commit và tạo Pull Request: xem [`CONTRIBUTING.md`](./CONTRIBUTING.md).
- Dành cho AI Agents: đọc [`AGENTS.md`](./AGENTS.md), các quy tắc miền trong `.agents/rules/` và quy trình tác vụ trong `.agents/skills/`.
