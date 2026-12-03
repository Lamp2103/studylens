---
trigger: always_on
description: Quy tắc hợp đồng OpenAPI 3.1, cấu trúc dữ liệu mẫu và công thức tính toán chỉ số/gợi ý ôn tập của StudyLens.
---

# Domain Rule: Hợp đồng API (OpenAPI 3.1) & Toán học Chỉ số (Analytics Contract)

## 1. Quy ước Hợp đồng API (`docs/03-api/openapi.yaml`)
- **Không dùng tiền tố `/api`**: Các đường dẫn gọi trực tiếp từ gốc (`/health`, `/auth/login`, `/auth/me`, `/dashboard/summary`, `/topics`, `/topics/{topic_id}/results`, `/analysis/strengths-weaknesses`, `/recommendations`, `/progress/weekly`, `/results`).
- **Định dạng JSON**: Toàn bộ khóa JSON dùng `snake_case`.
- **Xác thực**: Ngoại trừ `GET /health` và `POST /auth/login` (`security: []`), mọi endpoint khác đều yêu cầu Bearer JWT (`Authorization: Bearer <token>`) và phải khai báo mã trả về `401`.
- **Truy vết yêu cầu**: Mọi endpoint nghiệp vụ (ngoài `/health` và `/auth/*`) phải có trường `x-requirements` trong `openapi.yaml` ánh xạ tới mã `FR01`..`FR12`.
- **Khuôn mẫu lỗi thống nhất (`Error`)**:
  - Cấu trúc JSON trả về khi lỗi luôn là:
    ```json
    {
      "error": {
        "code": "<error_code>",
        "message": "<Thông báo tiếng Việt rõ ràng>",
        "fields": [{"field": "<tên_trường>", "message": "<lý do>"}]
      }
    }
    ```
    (`fields` chỉ bắt buộc khi `code == "validation_error"` với HTTP `422`).
  - Các mã `ErrorCode` hợp lệ (khai báo tại `backend/app/models/enums.py`): `invalid_credentials`, `unauthorized`, `not_found`, `validation_error`, `assessment_not_assigned`, `internal_error`.

## 2. Quy tắc Toán học & Làm tròn (`docs/03-api/metrics-definition.md`)
Mọi logic tính toán trong `backend/app/analytics/` phải cho kết quả khớp tuyệt đối với `backend/tests/reference_metrics.py`:

1. **Lần làm bài được tính**:
   - Với mỗi cặp `(user_id, assessment_id)`, chỉ **lần làm gần nhất** (`attempt_no` lớn nhất) được đưa vào tính điểm trung bình, tỷ lệ sai, tiến độ và xu hướng. Các lần làm trước chỉ hiển thị trong lịch sử.
2. **Quy đổi phần trăm & Làm tròn (`ROUND_HALF_UP`)**:
   - Điểm phần trăm của một bài: `pct = score / max_score * 100`.
   - Làm tròn **1 chữ số thập phân theo quy tắc `ROUND_HALF_UP`** bằng `decimal.Decimal`:
     `Decimal(str(round(float(x), 9))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)`.
   - **So sánh ngưỡng & tính độ lệch (`delta_pct`)**: Bắt buộc thực hiện trên các số `Decimal` **đã làm tròn** (ví dụ: `delta = r1(latest) - r1(previous)`), tuyệt đối không trừ hai số `float` chưa làm tròn để tránh lệch giữa số hiển thị và nhãn (`NFR03`, `NFR05`).
3. **Phân biệt `null` và `0`**:
   - Khi chưa có bài làm nào (`assessments_done == 0`), các trường phần trăm (`avg_pct`, `wrong_rate_pct`, `delta_pct`) phải là `null` (`None`), **không được trả `0`**. Điểm `0.0` là điểm thực tế của sinh viên làm bài được 0 điểm.
4. **Thứ tự gán nhãn chủ đề (`Label`)**:
   - `done == 0` -> `no_data`
   - `done < 2` (`MIN_ASSESSMENTS_FOR_LABEL = 2`) -> `insufficient`
   - `avg_pct >= 75.0` (`STRONG_MIN = 75`) -> `strong`
   - `avg_pct >= 50.0` (`MEDIUM_MIN = 50`) -> `medium`
   - Còn lại (`avg_pct < 50.0`) -> `weak`
5. **Xu hướng (`TrendStatus`)**:
   - Xu hướng tuần (toàn môn): So sánh điểm TB của **2 tuần gần nhất có dữ liệu** với ngưỡng `WEEK_TREND_THRESHOLD = 5.0` (`delta >= 5.0` -> `up`, `delta <= -5.0` -> `down`, còn lại -> `stable`, dưới 2 tuần có dữ liệu -> `insufficient`).
   - Xu hướng chủ đề: So sánh bài gần nhất với bài liền trước trong cùng chủ đề (sắp theo `(week_no, assessment.id)`) với ngưỡng `TOPIC_TREND_THRESHOLD = 10.0`.
6. **Gợi ý ôn tập có giải thích (`FR05`, `FR06`, `NFR05`)**:
   - Bỏ qua các chủ đề có nhãn `no_data` hoặc `insufficient`.
   - Ba điều kiện kích hoạt lý do (`ReasonCode`):
     - `low_average`: khi `label == "weak"`.
     - `many_wrong_answers`: khi `wrong_rate_pct >= 40.0` (`WRONG_RATE_TRIGGER = 40`).
     - `declining_trend`: khi `topic.trend == "down"` **và** `label != "strong"`.
   - Công thức điểm ưu tiên:
     `priority_score = r1(0.5 * (100 - avg_pct) + 0.3 * wrong_rate_pct + 0.2 * decline)`
     trong đó `decline = min(-delta_pct, 30) / 30 * 100` nếu có `declining_trend`, ngược lại `0`.
   - Sắp xếp theo `(-priority_score, avg_pct, topic.order_no)`, lấy tối đa `5` gợi ý (`MAX_RECOMMENDATIONS = 5`), đánh `rank` từ `1..N`.
   - Khi danh sách gợi ý rỗng (`items: []`), bắt buộc trả `empty_reason` là `"insufficient_data"` (nếu mọi chủ đề đều `no_data`/`insufficient`) hoặc `"no_topic_needs_review"` (nếu đã có chủ đề đủ dữ liệu nhưng không chủ đề nào cần ôn).
