# Biên bản Review Chéo PR & Đối chiếu Dữ liệu Tuần 4 (W4-C6)

> Công việc W4-C6 · Người thực hiện: Thành viên 3 (Analytics + Kiểm thử) · Ngày: `2026-12-05`
> Mục tiêu: Review chéo PR của Thành viên 1 (Frontend) và Thành viên 2 (Backend), đối chiếu dữ liệu hiển thị và payload API với `docs/03-api/examples/*.json` và `docs/03-api/openapi.yaml`.

---

## 1. Kết quả đối chiếu dữ liệu với `docs/03-api/examples/*.json`

| Phạm vi đối chiếu | Kết quả | Chi tiết kiểm chứng |
|---|---|---|
| `frontend/src/mocks/**/*.json` ↔ `docs/03-api/examples/*.json` | **ĐẠT (16/16 file khớp 100%)** | Không thiếu file, không có sai lệch nội dung JSON. |
| Backend API (`sv02`, `sv03`) ↔ `docs/03-api/examples/*.json` | **ĐẠT (100% khớp)** | Đã kiểm chứng tự động qua `test_learning_routes.py`, `test_recommendations.py`, `test_results.py`, `test_auth.py`, `test_security.py`. |
| Backend `app.openapi()` ↔ `docs/03-api/openapi.yaml` | **ĐẠT (11/11 endpoint)** | Khớp đường dẫn, phương thức HTTP, `operationId`, mã phản hồi và toàn bộ object schema. |

---

## 2. Nhận xét Review chéo – Phần Thành viên 1 (Frontend)

### Điểm đạt tốt
- `frontend/src/api/client.ts` chuẩn hóa lỗi theo đúng khuôn `{"error": {"code", "message", "fields"}}`, tự động đính kèm Bearer JWT và xử lý `401` (xóa token + chuyển về `/login`).
- `frontend/src/api/auth.ts` đã gọi đúng cả 3 endpoint `POST /auth/login`, `POST /auth/logout` (`204`) và `GET /auth/me` khớp hoàn toàn với Backend vừa hoàn thiện ở W4-B2.
- `frontend/src/pages/RecommendationPage.tsx` đã hiển thị thẻ gợi ý, danh sách `reasons`, số lượng `/ tối đa 5 gợi ý` và xử lý trạng thái `empty_reason` qua `QueryStateBoundary`.

### Các điểm cần hoàn thiện trước Mốc M3 (nhận xét đề nghị sửa trên PR)
1. **[Cần làm – `W4-A3` / `FR01`] `frontend/src/pages/LoginPage.tsx`**: Hiện vẫn là khung placeholder từ Tuần 1, chưa có biểu mẫu đăng nhập gọi `login()` và hiển thị thông báo lỗi `401 invalid_credentials`.
2. **[Cần làm – `W4-A3` / `FR01`, `FR12`] `frontend/src/routes.tsx` & `AppLayout`**: Chưa có route guard bảo vệ các route sau đăng nhập (`/`, `/topics`, `/progress/weekly`, `/recommendations`) và nút Đăng xuất xóa cache TanStack Query để nút Back không xem lại được dữ liệu cũ.
3. **[Cần làm – `W4-A2` / `FR08`] `frontend/src/pages/TopicDetailPage.tsx`**: Chưa gắn biểu mẫu nhập kết quả bài làm mới gọi `POST /results` kèm hiển thị lỗi theo trường (`422 error.fields`), lỗi `409 assessment_not_assigned` và `invalidateQueries` để làm mới Dashboard, Chi tiết chủ đề, Tiến bộ tuần và Gợi ý.

---

## 3. Nhận xét Review chéo – Phần Thành viên 2 (Backend)

### Điểm đạt tốt
- Hoàn thiện đủ **11/11 endpoint** theo hợp đồng `openapi.yaml` (`GET /health`, `POST /auth/login`, `POST /auth/logout`, `GET /auth/me`, `GET /dashboard/summary`, `GET /topics`, `GET /topics/{topic_id}/results`, `GET /analysis/strengths-weaknesses`, `GET /recommendations`, `GET /progress/weekly`, `POST /results`).
- Xử lý lỗi toàn cục tại `app/core/errors.py` dịch lỗi `422` Pydantic sang tiếng Việt theo từng trường `fields` và che toàn bộ chi tiết nội bộ ở lỗi `500 internal_error` (`NFR06`).
- Thu hồi `jti` trong bộ nhớ khi `POST /auth/logout` hoạt động ngay lập tức, có ghi rõ giới hạn MVP trong docstring.
- Toàn bộ **207 test Backend** đạt, `ruff check` & `ruff format --check` sạch, hiệu năng mọi `GET` dưới `35 ms` (`NFR02`).

### Lưu ý khi tích hợp & demo
- Nhắc cả nhóm dùng `./scripts/setup.sh` và `./scripts/run-dev.sh` khi kiểm thử tích hợp chéo `W4-G2`, và chạy `python -m app.seed.seed_data --reset` trước mỗi phiên Usability Test để trạng thái `sv02` luôn sạch.
