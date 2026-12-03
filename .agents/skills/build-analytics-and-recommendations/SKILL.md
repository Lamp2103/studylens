---
name: build-analytics-and-recommendations
description: >-
  Use this skill when building or modifying the learning analytics and explainable recommendation
  engine in backend/app/analytics/. Ensures mathematical parity with docs/03-api/metrics-definition.md
  and backend/tests/reference_metrics.py.
---

# Quy trình Xây dựng Bộ Phân tích Chỉ số & Gợi ý Ôn tập (`backend/app/analytics/`)

Bộ phân tích (`app/analytics/`) là trái tim của StudyLens, phục vụ trực tiếp các yêu cầu cốt lõi `FR02`, `FR03`, `FR04`, `FR05`, `FR06`, `FR07`, `FR08` và các yêu cầu phi chức năng `NFR03` (độ chính xác chỉ số), `NFR05` (tính giải thích được).

## Bước 1: Nghiên cứu Tài liệu Chuẩn và Bản Tham chiếu
Trước khi viết bất kỳ hàm tính toán nào, bắt buộc đọc:
1. `docs/03-api/metrics-definition.md`: Nguồn sự thật duy nhất định nghĩa tham số, quy tắc làm tròn, nhãn, xu hướng, điểm ưu tiên và mẫu câu tiếng Việt cho lý do gợi ý.
2. `backend/tests/reference_metrics.py` và `backend/tests/test_reference_metrics.py`: Bản cài đặt tham chiếu chuẩn và các ca kiểm thử biên (`sv01`..`sv05`).

## Bước 2: Thiết lập Hằng số Tập trung (`app/analytics/constants.py`)
Tạo `backend/app/analytics/constants.py` chứa toàn bộ các hằng số bằng `decimal.Decimal` / `int` theo đúng Mục 3 của `metrics-definition.md`:
- `STRONG_MIN_PCT = Decimal("75")`
- `MEDIUM_MIN_PCT = Decimal("50")`
- `MIN_ASSESSMENTS_FOR_LABEL = 2`
- `WEEK_TREND_THRESHOLD = Decimal("5")`
- `TOPIC_TREND_THRESHOLD = Decimal("10")`
- `WRONG_RATE_TRIGGER = Decimal("40")`
- `W_LOW_AVERAGE = Decimal("0.5")`
- `W_WRONG = Decimal("0.3")`
- `W_DECLINE = Decimal("0.2")`
- `DECLINE_CAP = Decimal("30")`
- `MAX_RECOMMENDATIONS = 5`

## Bước 3: Tuân thủ Các Quy tắc Toán học Bất biến
1. **Độc lập khỏi FastAPI**: Tuyệt đối không import `fastapi` trong `backend/app/analytics/`.
2. **Hàm làm tròn `r1(x)` và định dạng tiếng Việt `fmt(d)`**:
   - Dùng `Decimal(str(round(float(x), 9))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)`.
   - Định dạng số trong câu giải thích tiếng Việt: thay dấu chấm bằng dấu phẩy và bỏ `,0` thừa (`45,0` -> `"45"`, `78,3` -> `"78,3"`).
3. **Chỉ tính lần làm bài gần nhất (`latest_attempts`)**:
   - Với mỗi `(user_id, assessment_id)`, chỉ chọn bản ghi `Result` có `attempt_no` lớn nhất.
4. **Tính tuần hiện tại (`current_week`)**:
   - Dựa trên ngày hiện tại theo múi giờ Việt Nam (`UTC+7`) trừ đi `date.fromisoformat(course.start_date)`:
     `0` nếu `days < 0`, ngược lại `min(days // 7 + 1, course.total_weeks)`.
   - Một bài đánh giá được coi là **"đã giao"** (`assigned`) khi `assessment.week_no <= current_week`.
5. **So sánh ngưỡng trên giá trị đã làm tròn**:
   - Mọi phép gán nhãn (`label`), tính chênh lệch xu hướng (`delta_pct = r1(latest) - r1(previous)`), và kiểm tra `wrong_rate_pct >= WRONG_RATE_TRIGGER` đều thực hiện trên số `Decimal` đã qua `r1()`.

## Bước 4: Sinh Gợi ý Ôn tập & Lưu trữ vào Bảng `recommendations`
1. **Điều kiện lọc và tạo lý do (`ReasonCode`)**:
   - Bỏ qua các chủ đề có `label in ("no_data", "insufficient")`.
   - Kiểm tra tuần tự 3 lý do theo đúng thứ tự: `low_average`, `many_wrong_answers`, `declining_trend`.
   - Mẫu câu tiếng Việt (`detail`) phải khớp chính xác tới từng dấu câu với `metrics-definition.md` Mục 5.2 và `tests/reference_metrics.py` (`reason_text = " ".join(detail for _, detail in reasons)`).
2. **Xác định `empty_reason` khi không có gợi ý nào**:
   - Nếu tất cả chủ đề của môn đều thuộc `("no_data", "insufficient")` -> `EmptyReason.INSUFFICIENT_DATA` (`"insufficient_data"`).
   - Nếu có ít nhất 1 chủ đề đã có nhãn `strong`/`medium`/`weak` nhưng không chủ đề nào kích hoạt lý do -> `EmptyReason.NO_TOPIC_NEEDS_REVIEW` (`"no_topic_needs_review"`).
3. **Lưu/Làm mới gợi ý trong SQLite (`Recommendation` model)**:
   - Bảng `recommendations` có partial unique index `uq_recs_current` (`WHERE is_current = 1`) và ràng buộc `CHECK(json_array_length(evidence_json, '$.reasons') >= 1)`.
   - Khi cập nhật gợi ý cho một `user_id`:
     1. Đặt tất cả bản ghi `Recommendation` hiện tại của `user_id` đó (`is_current == True`) thành `is_current = False` và `session.flush()`.
     2. Tạo các bản ghi `Recommendation` mới với `is_current = True`, `type = RecommendationType.REVIEW_TOPIC.value`, `rank = 1..N`, `priority_score`, `reason_text`, và `evidence_json = {"reasons": [{"code": ..., "detail": ...}], "metrics": {...}}`.

## Bước 5: Kiểm thử Đối chiếu với Bản Tham chiếu (`NFR03`)
1. Viết unit test kiểm tra trực tiếp các hàm trong `app/analytics/` đối chiếu với `tests/reference_metrics.py` trên dữ liệu của cả 5 sinh viên `sv01`, `sv02`, `sv03`, `sv04`, `sv05`.
2. Đảm bảo kết quả trả về cho `sv02` khớp 100% với các file JSON mẫu trong `docs/03-api/examples/` (`dashboard-summary.json`, `topics.json`, `analysis-strengths-weaknesses.json`, `recommendations.json`, `progress-weekly.json`, `topic-results.json`).
3. Chạy `pytest` và `ruff check .` tại thư mục `backend/`.
