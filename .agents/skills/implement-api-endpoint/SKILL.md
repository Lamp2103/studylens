---
name: implement-api-endpoint
description: >-
  Use this skill when implementing a new FastAPI route or modifying an existing API endpoint
  in backend/app/api/routes/. Ensures strict compliance with docs/03-api/openapi.yaml,
  example JSON payloads, Pydantic schemas, and contract validation tests.
---

# Quy trình Triển khai API Endpoint theo Chuẩn Contract-First

Khi được yêu cầu xây dựng hoặc chỉnh sửa một API endpoint trong `backend/`, hãy thực hiện tuần tự 6 bước dưới đây:

## Bước 1: Kiểm tra Hợp đồng OpenAPI và Dữ liệu Mẫu
1. Đọc định nghĩa của endpoint trong `docs/03-api/openapi.yaml`:
   - Xác định rõ đường dẫn (`path`), phương thức HTTP (`GET`, `POST`, ...), `operationId`, `tags`, `summary`, `x-requirements`, và danh sách mã trạng thái `responses` (`200`, `201`, `401`, `404`, `409`, `422`).
2. Đọc file JSON mẫu tương ứng trong `docs/03-api/examples/*.json` để nắm chính xác cấu trúc payload trả về và giá trị kỳ vọng trên dữ liệu mô phỏng.
3. Nếu người dùng yêu cầu thêm một endpoint chưa có trong `openapi.yaml`:
   - Cập nhật `docs/03-api/openapi.yaml` trước.
   - Tạo file JSON mẫu trong `docs/03-api/examples/`.
   - Chạy `pytest tests/test_openapi_contract.py` để đảm bảo spec và file mẫu hợp lệ trước khi viết route.

## Bước 2: Đối chiếu Pydantic Schemas (`backend/app/schemas/`)
1. Kiểm tra các schema đã có sẵn trong `backend/app/schemas/` (được export tập trung tại `backend/app/schemas/__init__.py`):
   - `auth.py`: `LoginRequest`, `LoginResponse`, `User`
   - `dashboard.py`: `DashboardSummary`, `LabelCounts`, `StudyTime`, `TopicHighlight`
   - `topic.py`: `TopicList`, `TopicResults`, `AssessmentProgress`, `AttemptItem`
   - `analysis.py`: `StrengthsWeaknesses`, `TopicGroups`, `Thresholds`
   - `recommendation.py`: `RecommendationList`, `Recommendation`, `Reason`, `RecommendationMetrics`, `AssessmentRef`
   - `progress.py`: `WeeklyProgress`, `WeekProgress`, `WeekTopic`
   - `result.py`: `ResultCreate`, `ResultCreated`, `CreatedResult`
2. Tên các trường và ràng buộc (`Field(ge=..., le=..., pattern=...)`) trong Pydantic schema phải khớp 100% với `components.schemas` trong `openapi.yaml` vì test `test_implemented_routes_match_the_contract` sẽ đối chiếu `app.openapi()` với `openapi.yaml`.

## Bước 3: Triển khai Nghiệp vụ trong `app/services/` và `app/analytics/`
1. Không viết logic truy vấn phức tạp hay công thức tính toán trực tiếp trong file route.
2. Đặt logic tính toán chỉ số/gợi ý trong `app/analytics/` và logic truy vấn/ghi dữ liệu trong `app/services/`.
3. Đảm bảo kiểm tra các lỗi nghiệp vụ và ném `HTTPException` với đúng `ErrorCode` (`app/models/enums.py`):
   - `401` (`ErrorCode.INVALID_CREDENTIALS` khi sai username/password tại `/auth/login`; `ErrorCode.UNAUTHORIZED` thông qua dependency `CurrentUser`).
   - `404` (`ErrorCode.NOT_FOUND` khi `topic_id` hoặc `assessment_id` không tồn tại).
   - `409` (`ErrorCode.ASSESSMENT_NOT_ASSIGNED` khi nộp kết quả `POST /results` cho bài thuộc tuần tương lai `assessment.week_no > current_week`).
   - `422` (`ErrorCode.VALIDATION_ERROR` khi `score > assessment.max_score`, `wrong_count > assessment.total_questions`, hoặc `started_at > completed_at`).
   - Khi ném `HTTPException`, truyền `detail={"code": ErrorCode.<NAME>.value, "message": "<Thông báo tiếng Việt>"}` để exception handler trong `app/main.py` tự động đóng gói thành `{"error": {"code": ..., "message": ...}}`.

## Bước 4: Viết Route và Đăng ký vào `api_router`
1. Tạo hoặc cập nhật file route trong `backend/app/api/routes/<module>.py`.
2. Sử dụng `DbSession` và `CurrentUser` từ `app.api.deps` (trừ `/health` và `/auth/login` không dùng `CurrentUser`).
3. Khai báo đầy đủ `response_model`, `status_code`, `tags`, `summary`, và `responses` trong decorator `@router.get(...)` / `@router.post(...)` để khớp với `openapi.yaml`.
4. Đăng ký router vào `backend/app/api/routes/__init__.py` (`api_router.include_router(<module>.router)`).

## Bước 5: Viết Kiểm thử Tự động (`backend/tests/`)
1. Tạo file test `backend/tests/test_<module>.py`.
2. Sử dụng fixture `client`, `session`, và dữ liệu mô phỏng từ `seed_demo_data` (xem mẫu trong `tests/test_seed.py` và `tests/test_health.py`).
3. Kiểm tra đầy đủ:
   - Trường hợp thành công (`200` / `201`) với dữ liệu của các sinh viên mẫu (`sv01`..`sv05`).
   - Trường hợp thiếu hoặc sai JWT token (`401`).
   - Các trường hợp dữ liệu không hợp lệ hoặc không tìm thấy (`404`, `409`, `422`).

## Bước 6: Xác minh Hợp đồng và Chất lượng Mã
Chạy các lệnh sau tại thư mục `backend/` và chỉ hoàn tất khi tất cả đều pass:
```bash
pytest tests/test_openapi_contract.py
pytest
ruff check .
ruff format --check .
```
