# StudyLens — AI Agent Architecture & Context Guide

## 1. Tổng quan Dự án
**StudyLens** là hệ thống web phân tích kết quả học tập và gợi ý ôn tập cá nhân hóa **kèm lý do giải thích có thể kiểm chứng** (Explainable Rule-Based Learning Analytics).
- **Trọng tâm cốt lõi cần bảo vệ**: Gợi ý ôn tập cá nhân hóa (`FR05`) kèm lý do giải thích và số liệu bằng chứng (`FR06`, `NFR05`), cập nhật dữ liệu học tập (`FR08`), và xác thực an toàn (`FR01`, `FR12`, `NFR06`).
- **Quy mô dữ liệu MVP**: 1 môn học duy nhất (`DEMO101` — Cấu trúc dữ liệu và giải thuật, 6 tuần, 6 chủ đề, 18 bài đánh giá) và 5 tài khoản sinh viên mô phỏng (`sv01`..`sv05`, mật khẩu chung `Demo@123`, đánh dấu `is_synthetic = 1`).

---

## 2. Nguồn Sự Thật Duy Nhất (Single Sources of Truth)
Không suy đoán yêu cầu hoặc tự đặt công thức. Luôn tra cứu các tài liệu gốc đã được kiểm thử tự động dưới đây trước khi viết code:

- **Phạm vi & Yêu cầu**:
  - `docs/01-requirements/mvp-scope.md`: Danh sách chức năng bắt buộc (`FR01`–`FR08`, `FR12`), chức năng hoãn (`FR09`–`FR11`) và tiêu chí hoàn thành (DoD).
  - `docs/01-requirements/requirements.md`: Bảng tra cứu tập trung các yêu cầu chức năng (`FR01`–`FR12`) và phi chức năng (`NFR01`–`NFR11`).
  - `docs/01-requirements/tech-stack-decision.md`: Quyết định công nghệ chính thức và kiến trúc phân tầng.
- **Hợp đồng API & Dữ liệu mẫu**:
  - `docs/03-api/openapi.yaml`: Hợp đồng OpenAPI 3.1 chính thức giữa Frontend và Backend.
  - `docs/03-api/examples/*.json`: 16 file JSON mẫu cho mọi endpoint và mã lỗi (được kiểm tra tự động bởi `backend/tests/test_openapi_contract.py`).
- **Toán học Chỉ số & Gợi ý**:
  - `docs/03-api/metrics-definition.md`: Định nghĩa toàn bộ tham số, quy tắc làm tròn `Decimal` (`ROUND_HALF_UP`), gán nhãn chủ đề, xu hướng tuần/chủ đề và công thức tính điểm ưu tiên gợi ý.
  - `backend/tests/reference_metrics.py`: Bản cài đặt tham chiếu chuẩn bằng Python thuần để đối chiếu độ chính xác (`NFR03`).
- **Cơ sở dữ liệu & Dữ liệu mô phỏng**:
  - `docs/03-api/db-schema.md` & `docs/03-api/schema.sql`: Thiết kế 7 bảng SQLite, từ điển dữ liệu và DDL tham chiếu.
  - `docs/03-api/seed-data-design.md`: Thiết kế kịch bản 5 sinh viên `sv01`..`sv05` và bảng kết quả kỳ vọng.

---

## 3. Hiện trạng Triển khai Thực tế (Implementation Status)

### Backend (`backend/` — Python 3.12, FastAPI, SQLAlchemy 2.1, Alembic, SQLite)
- **Đã hoàn thành & có đầy đủ Unit/Contract Tests**:
  - `app/core/`: `config.py` (Pydantic Settings), `database.py` (SQLAlchemy 2.x sync, tự động bật `PRAGMA foreign_keys=ON`), `security.py` (`bcrypt` trực tiếp + JWT HS256 chuẩn RFC 7519), `time.py` (`to_iso`, `utc_now_iso`).
  - `app/models/`: Đầy đủ 7 bảng (`User`, `Course`, `Topic`, `Assessment`, `Result`, `StudySession`, `Recommendation`) + `enums.py` + `_common.py` (`JSONText`, `NOW_UTC`).
  - `app/schemas/`: Đầy đủ Pydantic v2 schemas cho toàn bộ `openapi.yaml`.
  - `app/api/deps.py`: `DbSession` và `CurrentUser` (xác thực Bearer JWT).
  - `app/api/routes/health.py`: Endpoint `GET /health`.
  - `app/seed/seed_data.py`: Script sinh dữ liệu mô phỏng xác định (deterministic).
  - `alembic/`: Cấu hình batch migration cho SQLite và bản migration khởi tạo 7 bảng.
  - `tests/`: 10 bộ test bảo vệ config, time, security, models, migrations, seed data, reference metrics và OpenAPI contract.
- **Đang chờ triển khai**:
  - `app/analytics/`: Bộ tính toán chỉ số và sinh gợi ý ôn tập (độc lập khỏi FastAPI, phải khớp 100% kết quả với `tests/reference_metrics.py`).
  - `app/services/`: Tầng xử lý nghiệp vụ kết nối DB, models và analytics.
  - `app/api/routes/`: Các nhóm endpoint `auth`, `dashboard`, `topics`, `analysis`, `recommendations`, `progress`, `results`.

### Frontend (`frontend/` — React, TypeScript, Vite)
- Cây thư mục (`src/api/`, `src/components/`, `src/pages/`, `src/mocks/`, `src/types/`, ...) đã được tạo khung nhưng các file hiện đang rỗng (`0 byte`), chờ khởi tạo dependencies và triển khai giao diện dựa trên `openapi.yaml` và `docs/03-api/examples/*.json`.

---

## 4. Nguyên tắc Bất khả xâm phạm (Global Guardrails)

1. **Contract-First API**: Mọi thay đổi về đường dẫn, tham số hoặc cấu trúc JSON của API phải cập nhật `docs/03-api/openapi.yaml` và `docs/03-api/examples/*.json` **TRƯỚC**, sau đó mới sửa code Backend/Frontend.
2. **Triple-Sync Database**: Khi thay đổi cấu trúc bảng, phải đồng bộ cả 3 nơi: `backend/app/models/`, migration trong `backend/alembic/versions/`, và `docs/03-api/schema.sql`.
3. **ASCII-Only cho File Cấu hình Backend**: Các file `alembic.ini`, `requirements.txt`, `requirements-dev.txt`, `pyproject.toml`, `.env.example`, `.python-version` trong `backend/` **chỉ được chứa ký tự ASCII (tiếng Anh)** (được kiểm tra bởi `test_config_files.py` để tránh lỗi mã hóa `cp1252` trên Windows).
4. **Không Tự Ý Thêm Thư Viện Ngoài**: Chỉ sử dụng các thư viện đã được xác nhận trong `backend/requirements.txt`, `backend/requirements-dev.txt` và `docs/01-requirements/tech-stack-decision.md`. Không cài thêm `PyJWT`, `python-jose`, `passlib`, hoặc các CSS framework như Tailwind khi chưa có yêu cầu rõ ràng.
5. **Ngôn ngữ**:
   - Định danh trong code (biến, hàm, class, file, JSON keys, enum values): **Tiếng Anh** (`snake_case` cho Python/JSON, `PascalCase` cho Class/Component, `camelCase` cho biến/hàm TS/JS).
   - Docstrings, chú thích nghiệp vụ trong file `.py`/`.ts`/`.tsx`, thông báo lỗi trả về cho người dùng (`error.message`) và tài liệu: **Tiếng Việt có dấu**.

---

## 5. Lệnh Làm Việc Thường Dùng

### Backend (chạy từ thư mục `backend/`)
```bash
# Kích hoạt môi trường ảo (Windows PowerShell: .venv\Scripts\Activate.ps1)
alembic upgrade head                        # Tạo / cập nhật DB SQLite lên bản mới nhất
python -m app.seed.seed_data                # Sinh dữ liệu mô phỏng (thêm --reset để tạo lại)
uvicorn app.main:app --reload               # Chạy dev server tại http://127.0.0.1:8000
pytest                                      # Chạy toàn bộ bộ kiểm thử tự động
ruff check .                                # Kiểm tra lỗi lint
ruff format --check .                       # Kiểm tra định dạng code
```

### Hệ thống Rules & Skills chuyên biệt
- Xem `.agents/rules/` để nắm các quy tắc chi tiết theo từng miền (API/Analytics, Backend, Frontend).
- Kích hoạt các skills trong `.agents/skills/` khi thực hiện quy trình thêm API endpoint, xây dựng analytics engine, tạo migration CSDL hoặc phát triển giao diện Frontend.
