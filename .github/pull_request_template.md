## Mô tả thay đổi
<!-- Tóm tắt ngắn gọn PR này làm gì và giải quyết yêu cầu nào -->

- **Mã công việc / Yêu cầu liên quan:** *(ví dụ: W2-A1, FR02, NFR11)*
- **Phạm vi ảnh hưởng:**
  - [ ] Backend (`backend/`)
  - [ ] Frontend (`frontend/`)
  - [ ] Hợp đồng API / CSDL (`docs/03-api/`)
  - [ ] Tài liệu / Thiết kế (`docs/`, `README.md`, ...)

## Chi tiết thay đổi chính
- 
- 

## Cách kiểm thử (How to Test)
<!-- Liệt kê các bước để người review tự chạy và xác minh trên máy của họ -->
1. 
2. 

## Checklist trước khi Review

### Chung
- [ ] Không commit file nhạy cảm hoặc sinh tự động (`.env`, `*.db`, `node_modules/`, `.venv/`).
- [ ] Nếu thay đổi API: đã cập nhật `docs/03-api/openapi.yaml` và `docs/03-api/examples/*.json` trước.
- [ ] Không thêm thư viện ngoài phạm vi `docs/01-requirements/tech-stack-decision.md` khi chưa thống nhất.

### Backend *(bỏ qua nếu PR không sửa Backend)*
- [ ] `pytest` pass toàn bộ (từ thư mục `backend/`).
- [ ] `ruff check .` và `ruff format --check .` không có lỗi.
- [ ] Nếu sửa model: đã tạo Alembic migration, cập nhật `docs/03-api/schema.sql` và pass `test_migrations.py`.

### Frontend *(bỏ qua nếu PR không sửa Frontend)*
- [ ] `npm run lint`, `npm run format:check`, `npm run typecheck` không có lỗi.
- [ ] `npm run test` và `npm run build` pass.
- [ ] Đảm bảo `NFR04` & `NFR11`: phân biệt `null` (*"Chưa có dữ liệu"*) với `0%`, nhãn/xu hướng có chữ hoặc ký hiệu đi kèm (không chỉ dựa vào màu sắc).
