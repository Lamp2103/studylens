---
trigger: glob
globs: **/backend/**
description: Quy tắc kỹ thuật cho Backend StudyLens (Python 3.12, FastAPI, SQLAlchemy 2.1, Alembic, SQLite, Security & Pytest).
---

# Domain Rule: Backend Engineering (FastAPI + SQLAlchemy 2.1 + SQLite)

## 1. Phân tầng Kiến trúc & Dependencies
- **`app/analytics/`**: Chỉ chứa logic tính toán chỉ số và sinh gợi ý (`constants.py`, `types.py`, `metrics.py`, `recommender.py`). **Tuyệt đối không import `fastapi`** trong gói này để đảm bảo có thể kiểm thử độc lập (`NFR03`, `NFR10`).
- **`app/services/`**: Điều phối truy vấn DB, kiểm tra quy tắc nghiệp vụ và gọi `app/analytics/`.
- **`app/api/routes/`**: Mỗi nhóm endpoint đặt trong một file riêng và đăng ký vào `app/api/routes/__init__.py`. Luôn sử dụng dependency `DbSession` và `CurrentUser` từ `app/api/deps.py`.
- **`app/models/enums.py`**: Nguồn duy nhất cho mọi `StrEnum` dùng chung giữa SQLAlchemy `CheckConstraint` và Pydantic schemas (`app/schemas/`).

## 2. Định dạng Thời gian & Múi giờ (`app/core/time.py`)
- Mọi cột thời gian trong SQLite lưu dưới dạng chuỗi `TEXT` theo chuẩn ISO 8601 UTC có đúng 3 chữ số mili giây và kết thúc bằng `Z` (ví dụ: `2026-11-12T11:00:00.000Z`).
- **Bắt buộc sử dụng `app.core.time.to_iso()` hoặc `utc_now_iso()`** khi tạo hoặc chuẩn hóa thời gian trong Python. Không gọi `datetime.isoformat()` trực tiếp vì dễ sinh hậu tố `+00:00` làm sai kết quả so sánh chuỗi thời gian trong SQLite.
- Ngày (`Date`) lưu dạng `YYYY-MM-DD`. Khi tính `current_week` từ `courses.start_date`, tính theo ngày địa phương múi giờ Việt Nam (`UTC+7`, hằng số `VN_TZ` trong `app/analytics/constants.py`).

## 3. Ràng buộc Cơ sở dữ liệu SQLite, Giao dịch & Alembic Migration
- **Khóa ngoại (`PRAGMA foreign_keys=ON`)**: Đã được bật tự động trên mỗi kết nối trong `app/core/database.py`. Không xóa hoặc vô hiệu hóa cơ chế này trong ứng dụng.
- **Đặt tên Constraint**: Mọi `CheckConstraint`, `UniqueConstraint`, `Index` trong `app/models/` phải có `name="..."` tường minh để Alembic batch mode (`render_as_batch=True`) hoạt động được trên SQLite.
- **Partial & Expression Index**: Alembic autogenerate không nhận diện được chỉ mục biểu thức `uq_recs_current` trên bảng `recommendations` (`COALESCE(assessment_id, 0) WHERE is_current = 1`). Khi tạo hoặc chỉnh sửa migration, luôn giữ chỉ mục này và chạy `pytest tests/test_migrations.py`.
- **Cập nhật gợi ý (`Recommendation`) trong cùng giao dịch**:
  - Mỗi khi tính lại gợi ý cho sinh viên, phải đặt các bản ghi cũ về `is_current = False`, gọi `db.flush()`, rồi mới thêm bản ghi mới với `is_current = True`.
  - Khi ghi nhận kết quả mới (`POST /results` trong `app/services/results.py`), bắt buộc gọi `regenerate_recommendations(db, user.id, now=..., commit=False)` rồi `db.commit()` chung trong một giao dịch (rollback toàn bộ nếu có lỗi).
- **3 Ràng buộc liên bảng kiểm tra ở tầng API/Service**:
  1. `0 <= result.score <= assessment.max_score`
  2. `0 <= result.wrong_count <= assessment.total_questions`
  3. Bài đánh giá phải thuộc tuần đã giao (`assessment.week_no <= current_week` và `<= course.total_weeks`). Nếu sinh viên nộp kết quả cho bài thuộc tuần tương lai (`week_no > current_week`), trả lỗi HTTP `409` với mã `ErrorCode.ASSESSMENT_NOT_ASSIGNED`.

## 4. Bảo mật (`app/core/security.py`, `NFR06`)
- Dùng trực tiếp các hàm `hash_password`, `verify_password`, `create_access_token`, `decode_access_token` trong `app/core/security.py`. Không cài thêm `passlib`, `python-jose` hay `PyJWT`.
- Khi đăng nhập (`POST /auth/login`): Sai `username`, tài khoản không tồn tại/bị khóa (`is_active = False`), hoặc sai `password` đều phải trả về **cùng một lỗi HTTP `401`** với `code = "invalid_credentials"` để không lộ thông tin tài khoản.
- Xác thực gồm đủ 3 endpoint theo `openapi.yaml`: `POST /auth/login`, `POST /auth/logout` (`204 No Content`, thu hồi `jti` trong bộ nhớ qua `revoke_access_token`), và `GET /auth/me`.
- Không bao giờ ghi log mật khẩu thô hoặc trả đường dẫn file SQLite nội bộ ra response (`GET /health`).

## 5. Ràng buộc Cấu hình & Chất lượng Mã
- **Quy tắc ASCII-Only (`tests/test_config_files.py`)**: 6 file cấu hình trong `backend/` gồm `alembic.ini`, `requirements.txt`, `requirements-dev.txt`, `pyproject.toml`, `.env.example`, `.python-version` **chỉ được chứa ký tự ASCII (tiếng Anh)**. Mọi chú thích tiếng Việt chỉ viết trong file `.py` hoặc `.md`.
- **Ruff & Pytest**: Tuân thủ `line-length = 100`, target `py312`, lint rules `["E", "F", "I", "UP", "B"]`. Luôn chạy `pytest`, `ruff check .` và `ruff format --check .` tại thư mục `backend/` sau mỗi thay đổi.
