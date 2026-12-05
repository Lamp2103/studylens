# Báo cáo Kiểm thử Kỹ thuật – StudyLens

> Công việc W4-C1, W4-C3 & W5-C1 · **Phiên bản 2.0 (Bản đầy đủ tại mốc đóng băng tính năng M4 — ngày `2026-12-06`; chỉ còn mục 7.3 chờ số liệu Usability Test thực tế từ người tham gia ở W5-C3/Tuần 6 để đạt Mốc M5).**
> Đối chiếu yêu cầu phi chức năng: `NFR01`–`NFR11` · Nguồn công thức: [`metrics-definition.md`](../03-api/metrics-definition.md)

---

## 1. Thông tin chung & Môi trường kiểm thử

| Hạng mục | Chi tiết |
|---|---|
| Hệ điều hành | Windows 11 (AMD64, 12 luồng CPU) |
| Backend runtime | Python `3.12.10`, FastAPI `0.162.2`, SQLAlchemy `2.1.8`, SQLite `3.49.1` |
| Frontend runtime | Node.js `v24.14.1`, npm `11.11.0`, React `19`, TypeScript, Vite `6.4.6` |
| Trình duyệt máy tính (`NFR09`) | Microsoft Edge `158.0.4370.61` (Chromium engine); độ phân giải ≥ `1366×768` |
| Công cụ kiểm thử | Backend: `pytest 9.2.0`, `httpx 0.28.1` (`ASGITransport`), `jsonschema 4.26.0`, `openapi-spec-validator 0.9.0`, `ruff 0.17.4` · Frontend: `Vitest 3.2.7`, Testing Library, `ESLint`, `Prettier` |
| Quy mô dữ liệu mô phỏng | 1 môn học (`DEMO101`), 6 chủ đề, 18 bài đánh giá, 5 tài khoản sinh viên mô phỏng (`sv01`–`sv05`, `is_synthetic = 1`) |
| Kết quả chạy tự động (M4) | Backend: **244 passed, 0 failed** (gồm **15/15** test hợp đồng OpenAPI 3.1), `ruff check` & `ruff format --check`: **0 lỗi** (77 file), đủ **11/11 endpoint** · Frontend: **56 passed, 0 failed** (`vitest`), `typecheck` / `lint` / `format:check` / `build`: **0 lỗi** |

> **Lưu ý phạm vi dữ liệu**: Toàn bộ kết quả kiểm thử kỹ thuật dưới đây được đo trên **dữ liệu mô phỏng (`is_synthetic = 1`)** của 5 hồ sơ sinh viên thử nghiệm, không phải dữ liệu học tập thật.

---

## 2. Bảng tổng hợp kiểm thử các yêu cầu phi chức năng (NFR)

| Mã NFR | Yêu cầu | Cách kiểm thử | Trạng thái | Bằng chứng |
|---|---|---|---|---|
| **NFR01** | Tính đúng đắn chức năng (Frontend + Backend) | Test tích hợp đầu-cuối API trên 5 sinh viên (`sv01`–`sv05`), kiểm thử hợp đồng OpenAPI 3.1 (`15/15`) + Vitest cho 5 trang và luồng xác thực/nhập kết quả | **ĐẠT** (Backend `244 passed` · Frontend `56 passed`) | `backend/tests/test_api.py`, `test_openapi_contract.py`, `frontend/src/tests/*.test.tsx` |
| **NFR02** | Hiệu năng: mọi `GET` phản hồi `< 2 giây` | Chạy lại script benchmark W5-B4 (20 lượt/endpoint) trên SQLite đã seed `sv02` | **ĐẠT** (max `44,34 ms` cold; `3,33–9,13 ms` avg / `10,95 ms` max warm) | [`performance-benchmark.md`](./performance-benchmark.md), `backend/scripts/benchmark_get_endpoints.py` |
| **NFR03** | Độ chính xác chỉ số: khớp tuyệt đối bản tham chiếu | Unit test đối chiếu `compute_student_metrics()` & `generate_recommendations()` với `reference_metrics.py` trên cả 5 sinh viên (`sv01`–`sv05`) ở tuần 5 & tuần 6, cùng 16 file JSON mẫu | **ĐẠT** (0 sai lệch) | `backend/tests/test_metrics.py`, `backend/tests/test_recommender.py`, `backend/tests/test_learning_routes.py` |
| **NFR04** | Khả năng sử dụng (SUS ≥ 68, tỷ lệ hoàn thành ≥ 85%) | Kiểm thử khả năng sử dụng với 5–8 sinh viên tự nguyện theo kịch bản đã tập luyện (`W5-C2`) và bảng hỏi SUS | *Chờ số liệu phiên thực tế (W5-C3 / Tuần 6)* | [`usability-test-plan.md`](./usability-test-plan.md), [`sus-questionnaire.md`](./sus-questionnaire.md) |
| **NFR05** | Tính giải thích được của gợi ý ôn tập | Kiểm thử tự động 4 bất biến: `≥ 1` lý do, `reason_text == " ".join(reasons)`, mọi con số trong lời giải thích khớp `metrics`, `evidence_json` đúng schema | **ĐẠT** (100% trên `sv01`–`sv05` và ca biên) | `backend/tests/test_recommender.py::test_nfr05_explainability_invariants_across_all_demo_students` |
| **NFR06** | Bảo mật & không rò rỉ thông tin nội bộ | Kiểm thử bcrypt, lỗi đăng nhập thống nhất (`invalid_credentials`), chặn 401 đủ 9/9 endpoint bảo vệ (gồm `alg=none`), thu hồi `jti` khi `POST /auth/logout`, cấm `SECRET_KEY` mặc định ở `production`, cô lập dữ liệu kể cả `POST /results`, lỗi `500` không lộ stack trace | **ĐẠT** | `backend/tests/test_auth.py`, `backend/tests/test_security.py`, `backend/tests/test_error_handling.py`, `backend/tests/test_api.py` |
| **NFR07** | Minh bạch dữ liệu thử nghiệm & thông báo thu thập dữ liệu | Kiểm tra cờ `is_synthetic = true` trả qua API, nhãn "Dữ liệu thử nghiệm" trên UI và mẫu thông báo đồng ý tham gia | **ĐẠT** (API, UI & Tài liệu) | `backend/tests/test_auth.py`, `frontend/src/tests/dashboardPage.test.tsx`, [`usability-test-plan.md`](./usability-test-plan.md) mục 7 |
| **NFR08** | Độ tin cậy & xử lý ca biên an toàn | Kiểm thử sinh viên chưa làm bài (`null` ≠ `0`), tuần 0 (`assigned = 0`), sau tuần 6, DB lỗi `503`/`500`, từ chối mọi payload sai biên/ngày lịch sai (`2026-02-31`)/JSON hỏng (`404`/`409`/`422`) mà không làm hỏng DB | **ĐẠT** | `backend/tests/test_reliability.py`, `backend/tests/test_results.py`, `backend/tests/test_error_handling.py` |
| **NFR09** | Tương thích trình duyệt máy tính (Chrome, Edge) | Kiểm tra chuẩn CSS/SVG, build production Vite, tương thích Edge `158.0.4370.61` (Chromium) ở ≥ `1366×768` | **ĐẠT (kỹ thuật & Edge)** *(xác nhận thêm 1 lượt mở trực tiếp trên Google Chrome khi chạy Usability Test)* | [`nfr04-nfr11-audit.md`](./nfr04-nfr11-audit.md), mục 7.2 bên dưới |
| **NFR10** | Khả năng bảo trì & tách lớp kiến trúc | Xác minh `app/analytics/` độc lập hoàn toàn khỏi `fastapi`/`sqlalchemy`, migration chạy sạch từ đầu (`upgrade`/`downgrade`/`seed`), `ruff`/`eslint`/`prettier` sạch, script `setup.sh`/`run-dev.sh`/`reset-db.sh`/`reset-db.ps1` | **ĐẠT** | `backend/tests/test_analytics_contract.py`, `backend/tests/test_migrations.py`, `scripts/` |
| **NFR11** | Khả năng tiếp cận (không chỉ dùng màu, tương phản, bàn phím) | Rà soát tương phản WCAG AA (≥ 4.5:1), nhãn có cả chữ + biểu tượng, bảng số liệu kèm biểu đồ, điều hướng bàn phím & `:focus-visible` | **ĐẠT** (Frontend `56 passed` + biên bản audit) | [`nfr04-nfr11-audit.md`](./nfr04-nfr11-audit.md), `frontend/src/tests/nfrUiStates.test.tsx` |

---

## 3. Chi tiết kiểm thử `NFR03` – Độ chính xác chỉ số & đối chiếu bản tham chiếu

### 3.1 Kết quả đối chiếu 5 sinh viên mô phỏng (`sv01`–`sv05`)
Toàn bộ các hàm trong `app/analytics/metrics.py` và `app/analytics/recommender.py` được đối chiếu trực tiếp với bản cài đặt độc lập `backend/tests/reference_metrics.py` trên dữ liệu mô phỏng (`NOW = 2026-11-12T18:00+07:00`, tuần 5) và mốc kết thúc môn (tuần 6):

| Sinh viên | Đặc điểm hồ sơ | Khớp `compute()` (tổng, 6 chủ đề, 6 tuần) | Khớp `recommend()` (hạng, điểm ưu tiên, lý do, chuỗi giải thích) | Khớp `docs/03-api/examples/*.json` |
|---|---|---|---|---|
| `sv01` | Tiến bộ dần, có lần làm lại bài | **100% khớp** (0 sai lệch) | **100% khớp** | — |
| `sv02` | Giảm sút rõ, đủ 3 nhóm Mạnh/TB/Yếu, 3 gợi ý | **100% khớp** (0 sai lệch) | **100% khớp** | **Khớp 100%** 7/7 file mẫu (`dashboard`, `topics`, `topic-results`, `analysis`, `progress`, `recommendations`, `results-create`) |
| `sv03` | Học tốt đồng đều (mọi chủ đề `strong`) | **100% khớp** (0 sai lệch) | **100% khớp** (`items = []`, `no_topic_needs_review`) | **Khớp 100%** `recommendations-empty.json` |
| `sv04` | Ít dữ liệu / nhiều chủ đề `insufficient`/`no_data` | **100% khớp** (0 sai lệch) | **100% khớp** | — |
| `sv05` | Nhiều chủ đề chạm đúng ngưỡng (`75%`, `50%`, `40%` sai) | **100% khớp** (0 sai lệch) | **100% khớp** | — |

### 3.2 Danh mục các ca biên toán học đã kiểm chứng
- **Làm tròn `ROUND_HALF_UP` và loại nhiễu số thực**: `74,99999999999999 → 75,0` (`strong`), `74,95 → 75,0` (`strong`), `74,94 → 74,9` (`medium`), `49,95 → 50,0` (`medium`), `49,94 → 49,9` (`weak`).
- **Phân biệt `null` và điểm `0`**: `0,0` (2 bài) → `weak`; chưa làm bài nào → `avg_pct = null`, `label = no_data`.
- **Nhiều lần làm lại**: thử 3 lần (`9 → 6 → 4`), chỉ lần 3 (`attempt_no = 3`) được tính vào chỉ số; lịch sử vẫn giữ đủ `[1, 2, 3]`.
- **Bỏ trống tuần giữa chừng**: bỏ trống tuần 2 và 3 → xu hướng tuần so tuần 4 với tuần 1; tuần trống có `avg_pct = null`.
- **Hai bài cùng chủ đề trong cùng tuần**: sắp xếp theo `(week_no, assessment.id)` để xác định bài gần nhất.
- **Ranh giới múi giờ Việt Nam (`UTC+7`)**: phiên học lúc `23:30` Chủ Nhật giờ VN không tính vào tuần mới; phiên `00:15` thứ Hai giờ VN được tính vào tuần hiện tại.
- **Chuyển ngưỡng sau `POST /results`**: nộp bài mới nâng chủ đề từ `45,0%` (`weak`) lên đúng `50,0%` (`medium`) làm cập nhật nhãn và tái tính gợi ý trong cùng một giao dịch.

---

## 4. Chi tiết kiểm thử `NFR05` – Tính giải thích được của gợi ý

Mọi gợi ý do `generate_recommendations()` sinh ra và `GET /recommendations` trả về đều đã được kiểm chứng tự động qua `test_nfr05_explainability_invariants_across_all_demo_students` với 4 bất biến:

1. **Mọi gợi ý đều có ít nhất 1 lý do**: `len(reasons) >= 1` (đồng thời được bảo vệ ở tầng SQLite bằng `CHECK(json_array_length(evidence_json, '$.reasons') >= 1)`).
2. **`reason_text` khớp tuyệt đối `reasons`**: `reason_text == " ".join(r.detail for r in reasons)`.
3. **Mọi con số trong câu giải thích đều đối chiếu được với `metrics`**:
   - `low_average`: chứa `{avg}%` khớp `metrics.avg_pct < 50`.
   - `many_wrong_answers`: chứa `{wrong_total}/{total_questions} câu ({wrong_rate}%)` khớp `metrics.wrong_rate_pct >= 40`.
   - `declining_trend`: chứa tên bài gần nhất, `{latest}%`, `giảm {abs(delta)} điểm %` và `({previous}%)` khớp `metrics.trend` (`status = down`, nhãn khác `strong`).
4. **`evidence_json` đúng chuẩn schema API**: toàn bộ `reasons` và `metrics` lưu trong DB pass `schemas.Reason` và `schemas.RecommendationMetrics`.

**Ví dụ bằng chứng kiểm chứng (`sv02` – chủ đề "Đồ thị", hạng 1, điểm ưu tiên `66,7`)**:
- `metrics`: `avg_pct = 25.0`, `wrong_total = 15`, `total_questions = 20`, `wrong_rate_pct = 75.0`, `trend = {status: "down", delta_pct: -10.0, latest_pct: 20.0, previous_pct: 30.0}`.
- `reason_text`: *"Điểm trung bình của chủ đề là 25%, thuộc mức yếu (dưới 50%). Bạn trả lời sai 15/20 câu (75%) ở các bài đã làm. Bài gần nhất (Đồ thị – Bài tập 2) đạt 20%, giảm 10 điểm % so với bài trước (30%)."*

---

## 5. Tóm tắt kiểm thử `NFR02`, `NFR06` và `NFR08`

- **Hiệu năng (`NFR02`)**: Xem chi tiết lượt đo mới nhất W5-B4 tại [`performance-benchmark.md`](./performance-benchmark.md). Toàn bộ 8 endpoint `GET` đạt `3,33–9,13 ms` trung bình (`10,95 ms` max warm; `44,34 ms` cho lần tạo lười `GET /recommendations`), nhanh hơn ngưỡng `2000 ms` trên **45 lần**.
- **Bảo mật (`NFR06`)**: Đã kiểm chứng `POST /auth/login` trả cùng một lỗi `401 invalid_credentials` cho sai username, sai mật khẩu và `is_active = 0`; đủ 9/9 endpoint bảo vệ từ chối `401` với thiếu token / header `Basic` / JWT `alg=none`; `POST /auth/logout` thu hồi ngay `jti` trong bộ nhớ; `ENVIRONMENT=production` cấm `SECRET_KEY` mặc định; cô lập dữ liệu hoàn toàn giữa các sinh viên kể cả khi `POST /results`; phản hồi xác thực không lộ `password`/`password_hash` và mọi lỗi `500` không lộ stack trace hay đường dẫn DB.
- **Độ tin cậy (`NFR08`)**: Đã kiểm chứng sinh viên chưa làm bài (`null` ≠ `0`), tuần 0 (`completion.pct = null`, từ chối `POST /results` bằng `409`), sau tuần 6 (`current_week` giới hạn ở `6`), rollback nguyên tử khi tính lại gợi ý gặp lỗi, DB lỗi trả `503` (`/health`) / `500` (các route nghiệp vụ), và từ chối sạch mọi dữ liệu sai biên, ngày lịch sai (`2026-02-31`, `2026-13-01`), JSON hỏng cú pháp, path param sai kiểu (`422`) hoặc ID không tồn tại (`404`) mà không làm thay đổi dữ liệu trong DB.

---

## 6. Danh mục bộ kiểm thử tự động & Lệnh tái lập

Chạy từ thư mục `backend/`:

```bash
pytest
ruff check .
ruff format --check .
python scripts/benchmark_get_endpoints.py
```

| File kiểm thử | Phạm vi kiểm tra |
|---|---|
| `tests/test_analytics_contract.py` | Hằng số khớp `reference_metrics`, kiểu dataclass thuần, không phụ thuộc FastAPI/SQLAlchemy |
| `tests/test_metrics.py` | Ca biên làm tròn, nhãn, xu hướng, tuần hiện tại, làm lại bài, tuần trống và đối chiếu `NFR03` |
| `tests/test_recommender.py` | 3 lý do, điểm ưu tiên, giới hạn 5, `empty_reason`, đối chiếu `NFR03` và bất biến `NFR05` |
| `tests/test_auth.py` | `POST /auth/login`, `POST /auth/logout` (thu hồi token), `GET /auth/me`, `NFR06`, đủ 11/11 route |
| `tests/test_security.py` | `bcrypt`, JWT HS256, `get_current_user`, đối chiếu 29 Pydantic schema & 16 file JSON mẫu |
| `tests/test_learning_routes.py` | `GET /dashboard/summary`, `/topics`, `/topics/{id}/results`, `/analysis/*`, `/progress/weekly` |
| `tests/test_recommendations.py` | `GET /recommendations` tạo lười, lưu `reason_text`/`evidence_json`, lịch sử `is_current` |
| `tests/test_results.py` | `POST /results` tự tăng `attempt_no`, giao dịch nguyên tử, rollback, lỗi `404`/`409`/`422` |
| `tests/test_api.py` | Bảo vệ `401`, cô lập dữ liệu, mã lỗi `POST /results`, luồng đầu-cuối 5 sinh viên (`W4-B4`) |
| `tests/test_error_handling.py` | Bộ xử lý lỗi toàn cục `401`/`404`/`409`/`422`/`500` không lộ chi tiết nội bộ (`W4-B1`) |
| `tests/test_reliability.py` | Ca biên `NFR08` (0 bài làm, tuần 0, sau tuần 6, DB lỗi `503`/`500`) (`W4-B5`) |
| `tests/test_openapi_contract.py` | Đặc tả hợp lệ OpenAPI 3.1, 16/16 file JSON mẫu khớp schema & nhất quán công thức, 11/11 route FastAPI khớp hợp đồng (`W5-B3`) |
| `tests/test_migrations.py`, `test_models.py`, `test_seed.py`, `test_reference_metrics.py`, `test_config_files.py`, `test_time.py` | Đồng bộ Alembic/SQLAlchemy/`schema.sql`, ràng buộc DB, tính xác định seed, chuẩn ASCII |

---

## 7. Kết quả kiểm thử Frontend, Trình duyệt & Usability Test (Tuần 5–6 – Mốc M5)

### 7.1 Kiểm thử Frontend (`NFR01`, `NFR11`) — Đã hoàn tất (W5-C1, `2026-12-06`)
- Lệnh đã chạy: `npm run typecheck`, `npm run lint`, `npm run format:check`, `npm run test`, `npm run build`
- `tsc --noEmit`: **0 lỗi**
- `eslint .`: **0 lỗi, 0 cảnh báo**
- `prettier --check .`: **100% file đạt chuẩn**
- `vitest run`: **`56 / 56` tests đạt (`10/10` test files)**
- `vite build`: **Thành công (`4,68s`)**, tạo gói production tại `frontend/dist/`.

### 7.2 Kiểm thử tương thích trình duyệt (`NFR09`)
| Trình duyệt & Phiên bản | Độ phân giải | 5 màn hình hiển thị đúng | Biểu đồ & nhãn rõ (`NFR11`) | Ghi chú |
|---|---|---|---|---|
| Microsoft Edge `158.0.4370.61` (Chromium) | ≥ 1366×768 | ☑ | ☑ | Đã kiểm chứng chuẩn CSS Grid/Flexbox, CSS tokens, `:focus-visible`, SVG Recharts và build Vite (`nfr04-nfr11-audit.md`) |
| Google Chrome (Chromium cùng nhân) | ≥ 1366×768 | ☐ *(xác nhận trực tiếp khi chạy phiên Usability Test)* | ☐ *(xác nhận trực tiếp khi chạy phiên Usability Test)* | Máy kiểm thử kỹ thuật dùng Edge Chromium; bổ sung số phiên bản Chrome ngay tại lượt test đầu trên máy có Chrome |

### 7.3 Kết quả Usability Test & SUS (`NFR04`, `NFR07`) — *Cập nhật sau W5-C3 / Tuần 6*
- Số người tham gia tự nguyện: `___` (mục tiêu 5–8)
- Tỷ lệ hoàn thành nhiệm vụ: `___%` (mục tiêu ≥ 85%)
- Điểm SUS trung bình: `___ / 100` (mục tiêu ≥ 68)
- Điểm trung bình 3 câu hỏi `NFR05` (E1–E3): `___ / 5`
