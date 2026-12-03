---
name: manage-db-migration-and-seed
description: >-
  Use this skill when modifying SQLAlchemy models in backend/app/models/, creating or reviewing
  Alembic migrations in backend/alembic/, updating docs/03-api/schema.sql, or updating synthetic
  seed data in backend/app/seed/seed_data.py.
---

# Quy trình Quản lý Schema CSDL, Alembic Migration & Dữ liệu Mô phỏng

Hệ thống CSDL SQLite của StudyLens được bảo vệ bởi cơ chế **Triple-Sync** trong `backend/tests/test_migrations.py`: cấu trúc và ràng buộc của **SQLAlchemy Models** (`app/models/`), **Alembic Migrations** (`alembic/versions/`), và **DDL Tham chiếu** (`docs/03-api/schema.sql`) phải khớp nhau 100%.

## Bước 1: Cập nhật SQLAlchemy Models (`backend/app/models/`)
1. Khi sửa hoặc thêm cột/ràng buộc trong `app/models/`:
   - Mọi `CheckConstraint`, `UniqueConstraint`, `Index` phải có tham số `name="..."` tường minh (bắt buộc cho SQLite batch mode).
   - Mọi cột thời gian lưu chuỗi ISO 8601 UTC (`Text`), sử dụng `NOW_UTC` từ `app/models/_common.py` cho `server_default` nếu cần.
   - Mọi cột JSON sử dụng kiểu `JSONText` từ `app/models/_common.py` để giữ kiểu `TEXT` trên SQLite.
   - Mọi giá trị enum phải định nghĩa trong `app/models/enums.py` và dùng `in_values("col_name", EnumCls)` cho `CheckConstraint`.
2. Nếu thêm model mới, bắt buộc import vào `backend/app/models/__init__.py` để `Base.metadata` nhận diện được bảng.

## Bước 2: Tạo và Rà soát Alembic Migration (`backend/alembic/versions/`)
1. Chạy lệnh tạo migration từ thư mục `backend/`:
   ```bash
   alembic revision --autogenerate -m "mo_ta_ngan_bang_ascii"
   ```
2. **Rà soát thủ công file migration vừa sinh ra** (bắt buộc):
   - Không được `import app...` bên trong file migration. Chỉ dùng kiểu chuẩn của SQLAlchemy (`sa.Text()`, `sa.Integer()`, `sa.REAL()`, `sa.Boolean(...)`).
   - Kiểm tra xem Alembic autogenerate có vô tình tạo lệnh `drop_index("uq_recs_current")` hay bỏ sót expression index `uq_recs_current` (`COALESCE(assessment_id, 0) WHERE is_current = 1`) không. Nếu autogenerate sinh lệnh xóa sai chỉ mục biểu thức này, hãy xóa dòng `drop_index` đó khỏi file migration.
   - Không sửa file migration đã được commit và chia sẻ trước đó; luôn tạo revision mới nếu cần thay đổi tiếp.

## Bước 3: Đồng bộ DDL Tham chiếu và Tài liệu (`docs/03-api/`)
1. Cập nhật `docs/03-api/schema.sql` để cấu trúc bảng, kiểu dữ liệu, giá trị mặc định, khóa ngoại (`ON DELETE CASCADE` / `SET NULL`), chỉ mục và `CHECK` constraint khớp hoàn toàn với migration mới.
2. Cập nhật từ điển dữ liệu trong `docs/03-api/db-schema.md`.

## Bước 4: Cập nhật hoặc Kiểm tra Dữ liệu Mô phỏng (`backend/app/seed/seed_data.py`)
1. Nếu thay đổi ảnh hưởng tới dữ liệu mẫu, cập nhật `backend/app/seed/seed_data.py` và tài liệu `docs/03-api/seed-data-design.md`.
2. Đảm bảo tính chất của seed data:
   - Mọi tài khoản mô phỏng phải có `is_synthetic = True`.
   - Tính xác định (deterministic): cùng `rng_seed` và `now` luôn tạo ra cùng kết quả; đổi ngày chạy chỉ đổi mốc thời gian chứ không đổi điểm số.
   - Mọi mốc thời gian sinh ra phải dùng `app.core.time.to_iso()` và không vượt quá thời điểm `now`.

## Bước 5: Chạy Kiểm thử Đồng bộ
Chạy các lệnh sau từ thư mục `backend/`:
```bash
alembic upgrade head
pytest tests/test_migrations.py tests/test_models.py tests/test_seed.py
pytest
ruff check .
```
Đảm bảo cả 3 bài test quan trọng trong `test_migrations.py` đều pass:
- `test_models_and_migration_are_in_sync`
- `test_migration_matches_reference_schema`
- `test_migration_and_reference_reject_the_same_bad_data`
