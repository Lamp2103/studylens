# Bản nháp Chương Kỹ thuật — Kiến trúc, Cơ sở dữ liệu, Hợp đồng API và Dữ liệu Mô phỏng

> Công việc **W5-B7** · Người phụ trách: Thành viên 2 (Backend + API) · Trạng thái: Bản nháp M4 (ngày `2026-12-06`)
> Nguồn đối chiếu: [`tech-stack-decision.md`](../01-requirements/tech-stack-decision.md) · [`mvp-scope.md`](../01-requirements/mvp-scope.md) · [`db-schema.md`](../03-api/db-schema.md) · [`openapi.yaml`](../03-api/openapi.yaml) · [`metrics-definition.md`](../03-api/metrics-definition.md) · [`seed-data-design.md`](../03-api/seed-data-design.md)

---

## 1. Kiến trúc hệ thống

### 1.1. Mô hình kiến trúc tổng thể

**StudyLens** được thiết kế theo mô hình kiến trúc ứng dụng web tách biệt **Frontend SPA (Single Page Application)** và **Backend RESTful API**, giao tiếp qua HTTP/JSON có xác thực bằng Bearer JWT:

```mermaid
flowchart LR
    UI["Trình duyệt (React 19 + TypeScript + Vite)<br/>5 màn hình · TanStack Query · Recharts"]
    API["FastAPI Routes (11 endpoint)<br/>Pydantic v2 · JWT HS256 · Global Error Handler"]
    SVC["Tầng Dịch vụ (app/services/)<br/>Giao dịch DB · Điều phối nghiệp vụ"]
    ANA["Bộ Phân tích & Gợi ý (app/analytics/)<br/>Python thuần · Decimal ROUND_HALF_UP<br/>(Độc lập khỏi FastAPI & SQLAlchemy)"]
    ORM["SQLAlchemy 2.1 ORM + Alembic<br/>PRAGMA foreign_keys=ON"]
    DB[("SQLite<br/>backend/data/studylens.db")]

    UI -- "HTTP/JSON + Authorization: Bearer JWT" --> API
    API --> SVC
    SVC --> ANA
    SVC --> ORM
    ORM --> DB
```

Kiến trúc phân tầng ở Backend gồm 5 lớp rõ trách nhiệm:

1. **Lớp định tuyến & hợp đồng (`app/api/routes/`, `app/schemas/`)**: Tiếp nhận yêu cầu HTTP, kiểm tra xác thực JWT qua dependency `get_current_user`, xác thực kiểu dữ liệu đầu vào/đầu ra bằng Pydantic v2 và ánh xạ trực tiếp tới hợp đồng `docs/03-api/openapi.yaml`.
2. **Lớp xử lý lỗi & bảo mật (`app/core/`)**: Quản lý cấu hình (`config.py`), phiên kết nối SQLite có bật khóa ngoại (`database.py`), băm mật khẩu `bcrypt` và ký/thu hồi JWT HS256 (`security.py`), chuẩn hóa mốc thời gian UTC (`time.py`), cùng bộ xử lý lỗi toàn cục (`errors.py`) bảo đảm mọi lỗi `401`/`404`/`409`/`422`/`500` trả về đúng khuôn JSON tiếng Việt và không rò rỉ stack trace hay chi tiết SQL (`NFR06`, `NFR08`).
3. **Lớp dịch vụ (`app/services/`)**: Đọc dữ liệu theo lô (tránh lỗi N+1 query), kiểm tra các ràng buộc liên bảng, điều phối tính toán và bảo đảm tính nguyên tử giao dịch (ví dụ `POST /results` vừa lưu lần làm bài mới vừa tính lại danh sách gợi ý trong cùng một transaction).
4. **Lớp phân tích & gợi ý độc lập (`app/analytics/`)**: Chứa toàn bộ công thức tính điểm trung bình, tỷ lệ sai, xu hướng tuần/chủ đề, phân nhóm mạnh/trung bình/yếu và thuật toán gợi ý có giải thích (`constants.py`, `types.py`, `metrics.py`, `recommender.py`). Lớp này **không nhập `fastapi` hay `sqlalchemy`**, chỉ sử dụng kiểu chuẩn Python và `decimal.Decimal` (`ROUND_HALF_UP`), cho phép kiểm thử đơn vị độc lập và đối chiếu chính xác tuyệt đối với bản cài đặt tham chiếu `tests/reference_metrics.py` (`NFR03`, `NFR05`, `NFR10`).
5. **Lớp dữ liệu (`app/models/`, `alembic/`)**: Ánh xạ 7 bảng quan hệ bằng SQLAlchemy 2.1 và quản lý tiến hóa lược đồ qua Alembic migration.

### 1.2. Lựa chọn công nghệ chính thức

| Thành phần | Công nghệ đã chốt | Vai trò & lý do lựa chọn |
|---|---|---|
| **Frontend** | React 19, TypeScript, Vite 6, React Router 7 | SPA sau đăng nhập, kiểm soát chặt kiểu dữ liệu khớp hợp đồng API. |
| **Quản lý dữ liệu & Biểu đồ UI** | TanStack Query 5, Recharts 2, CSS Modules + Design Tokens | Quản lý cache/loading/retry tự động (`NFR08`), tùy biến nhãn biểu đồ và tương phản màu đạt `NFR11`. |
| **Backend** | Python 3.12, FastAPI, Pydantic v2 | Tự sinh OpenAPI 3.1, kiểm tra dữ liệu đầu vào chặt chẽ, tốc độ phản hồi cao (`NFR02`). |
| **CSDL & ORM** | SQLite, SQLAlchemy 2.1, Alembic | CSDL một file không cần cài máy chủ cho prototype; ORM cho phép chuyển sang PostgreSQL sau MVP. |
| **Xác thực & Bảo mật** | `bcrypt` trực tiếp + JWT HS256 (chuẩn RFC 7519) | Không lưu mật khẩu dạng rõ, từ chối token hết hạn/giả mạo/đã đăng xuất (`FR01`, `FR12`, `NFR06`). |
| **Kiểm thử & Chất lượng mã** | `pytest`, `httpx`, `jsonschema`, `openapi-spec-validator`, `Ruff`, `Vitest`, `ESLint`, `Prettier` | Tự động hóa kiểm thử hợp đồng, công thức, bảo mật, độ tin cậy và định dạng mã (`NFR03`, `NFR10`). |

---

## 2. Thiết kế cơ sở dữ liệu (Schema dữ liệu)

### 2.1. Cấu trúc 7 bảng quan hệ

Hệ thống sử dụng 7 bảng chuẩn hóa (xem sơ đồ ERD tại [`docs/03-api/er-diagram.png`](../03-api/er-diagram.png) và DDL đầy đủ tại [`docs/03-api/schema.sql`](../03-api/schema.sql)):

| Bảng | Vai trò chính | Khóa & Ràng buộc nổi bật |
|---|---|---|
| `users` | Tài khoản sinh viên (và cờ `is_synthetic` đánh dấu dữ liệu thử nghiệm) | `username` duy nhất (`COLLATE NOCASE`), `password_hash` (bcrypt), `role` (`student`/`admin`), `is_active`. |
| `courses` | Thông tin môn học (MVP: 1 môn `DEMO101`) | `code` duy nhất, `start_date` (`YYYY-MM-DD`), `total_weeks >= 1`. |
| `topics` | Các chủ đề thuộc một môn học | Khóa ngoại `course_id -> courses.id` (`ON DELETE CASCADE`), `UNIQUE (course_id, order_no)`. |
| `assessments` | Bài đánh giá (`exercise`, `quiz`, `exam`) gắn với chủ đề và tuần giao `week_no` | Khóa ngoại `topic_id -> topics.id` (`ON DELETE CASCADE`), `total_questions >= 1`, `max_score > 0`, chỉ mục `idx_assessments_topic_week`. |
| `results` | Lịch sử các lần làm bài của sinh viên (không ghi đè lần cũ) | Khóa ngoại `user_id`, `assessment_id`, `UNIQUE (user_id, assessment_id, attempt_no)`, `score >= 0`, `wrong_count >= 0`. Chỉ lần có `attempt_no` lớn nhất được dùng để tính điểm hiện hành. |
| `study_sessions` | Phiên học ghi nhận thời gian học theo tuần/chủ đề | Khóa ngoại `user_id`, `course_id`, `topic_id` (`ON DELETE SET NULL`), `duration_seconds >= 0`, `source` (`seed`/`manual`). |
| `recommendations` | Danh sách gợi ý ôn tập kèm lý do và ảnh chụp số liệu (`evidence_json`) | Khóa ngoại `user_id`, `topic_id`, `assessment_id` (`SET NULL`), `priority_score` (`0..100`), `status` (`pending`/`accepted`/`dismissed`/`completed`), cờ `is_current` và chỉ mục biểu thức duy nhất `uq_recs_current` trên `(user_id, topic_id, COALESCE(assessment_id, 0)) WHERE is_current = 1`. |

### 2.2. Các quy ước bảo vệ toàn vẹn dữ liệu

- **Cơ chế đồng bộ 3 chiều (Triple-Sync)**: Ba nguồn định nghĩa lược đồ — SQLAlchemy Models (`backend/app/models/`), Alembic Migrations (`backend/alembic/versions/`) và DDL tham chiếu (`docs/03-api/schema.sql`) — được kiểm tra khớp 100% tự động qua `backend/tests/test_migrations.py`.
- **Bật khóa ngoại trên SQLite**: Mặc định SQLite tắt khóa ngoại; `app/core/database.py` đăng ký sự kiện kết nối chạy `PRAGMA foreign_keys=ON` cho mọi session.
- **Chuẩn thời gian & phân biệt `null`/`0`**: Mọi mốc thời gian lưu dạng chuỗi ISO 8601 UTC kết thúc bằng `Z` (đúng 3 chữ số mili giây, sinh qua `app.core.time.to_iso()`). Khi sinh viên chưa làm bài nào, các trường điểm phần trăm (`avg_pct`, `wrong_rate_pct`, `delta_pct`) trả về `null` thay vì `0`, tránh nhầm lẫn với điểm `0.0` thật.
- **Ràng buộc liên bảng ở tầng API**: Ba ràng buộc mà SQLite không thể biểu diễn bằng `CHECK` trên một bảng (`score <= assessments.max_score`, `wrong_count <= assessments.total_questions`, và `assessments.week_no <= current_week`) được kiểm tra chặt tại `app/services/results.py` và trả về mã `422 validation_error` hoặc `409 assessment_not_assigned`.

---

## 3. Hợp đồng API (`docs/03-api/openapi.yaml`)

### 3.1. Nguyên tắc Contract-First và quy ước chung

Frontend và Backend phối hợp theo quy trình **Contract-First**: mọi đường dẫn, kiểu dữ liệu và mã lỗi được chốt trong [`docs/03-api/openapi.yaml`](../03-api/openapi.yaml) (phiên bản chính thức **`0.1.0`**, OpenAPI 3.1) cùng **16 file JSON mẫu** tại `docs/03-api/examples/` trước khi lập trình.

- **Không dùng tiền tố `/api`**, khóa JSON dùng `snake_case`, không phân trang (phù hợp quy mô dữ liệu 1 môn học).
- **Xác thực**: Ngoại trừ `GET /health` và `POST /auth/login`, toàn bộ 9 endpoint còn lại yêu cầu header `Authorization: Bearer <token>` và khai báo mã `401`.
- **Mã hóa nhãn & tính giải thích được (`NFR05`)**: Máy chủ trả mã chuẩn (`strong`, `medium`, `weak`, `insufficient`, `no_data`, `up`, `down`, `stable`) để Frontend ánh xạ nhãn tiếng Việt nhất quán; riêng `reason_text` và `reasons[].detail` trong gợi ý do máy chủ sinh kèm số liệu bằng chứng (`metrics`) để người dùng kiểm chứng trực tiếp.
- **Khuôn mẫu lỗi thống nhất (`Error`)**: Mọi phản hồi lỗi đều tuân theo dạng `{"error": {"code", "message", "fields?"}}` với 6 mã chuẩn: `invalid_credentials`, `unauthorized`, `not_found`, `validation_error`, `assessment_not_assigned`, `internal_error`.

### 3.2. Danh sách 11 endpoint MVP

| Nhóm | Phương thức & Đường dẫn | Yêu cầu | Chức năng chính |
|---|---|---|---|
| System | `GET /health` | — | Kiểm tra tình trạng API và kết nối SQLite (`200 ok` / `503 degraded`). |
| Auth | `POST /auth/login` | `FR01` | Đăng nhập, cấp JWT HS256 (`expires_in = 3600s`); sai tài khoản/mật khẩu trả cùng lỗi `401 invalid_credentials` (`NFR06`). |
| Auth | `POST /auth/logout` | `FR12` | Kết thúc phiên (`204 No Content`), thu hồi tức thời token theo `jti` trong bộ nhớ máy chủ. |
| Auth | `GET /auth/me` | `FR01` | Trả thông tin người dùng hiện tại khi tải lại trang. |
| Dashboard | `GET /dashboard/summary` | `FR02` | Điểm TB toàn môn, tiến độ, xu hướng tuần, thời gian học, phân bố nhãn và chủ đề cao/thấp nhất. |
| Topics | `GET /topics` | `FR03`, `FR04` | Danh sách toàn bộ 6 chủ đề kèm điểm TB, tỷ lệ sai, nhãn và xu hướng chủ đề. |
| Topics | `GET /topics/{topic_id}/results` | `FR03` | Chi tiết một chủ đề kèm danh sách bài đánh giá (`done`/`not_done`/`not_assigned`) và lịch sử mọi lần làm. |
| Analysis | `GET /analysis/strengths-weaknesses` | `FR04` | Phân nhóm chủ đề vào 5 nhóm kèm ngưỡng (`75%`, `50%`, tối thiểu `2` bài) để giải thích nhãn. |
| Recommendations | `GET /recommendations` | `FR05`, `FR06` | Danh sách tối đa 5 gợi ý xếp hạng ưu tiên kèm lý do, bằng chứng số liệu hoặc `empty_reason`. |
| Progress | `GET /progress/weekly` | `FR07` | Tiến độ đủ mọi tuần `1..total_weeks` (phân biệt rõ `past`/`current`/`future` và `avg_pct = null`). |
| Results | `POST /results` | `FR08` | Ghi nhận lần làm bài mới (`attempt_no` tự tăng) và tính lại gợi ý trong cùng một giao dịch (`201 Created`). |

Toàn bộ hợp đồng được kiểm chứng tự động bởi `backend/tests/test_openapi_contract.py` (**15/15 test đạt**): xác nhận đặc tả hợp lệ OpenAPI 3.1, 16/16 file JSON mẫu khớp schema và khớp `frontend/src/mocks/`, đồng thời 11/11 route FastAPI đã cài đặt khớp tuyệt đối với `openapi.yaml`.

---

## 4. Nguồn dữ liệu mô phỏng (Synthetic Data)

Do hệ thống không tích hợp dữ liệu học tập thật từ LMS của nhà trường, toàn bộ dữ liệu phục vụ phát triển, kiểm thử kỹ thuật và kiểm thử khả năng sử dụng đều là **dữ liệu mô phỏng có kiểm soát** do script [`backend/app/seed/seed_data.py`](../../backend/app/seed/seed_data.py) sinh ra. Để tuân thủ yêu cầu minh bạch dữ liệu (`NFR07`), mọi tài khoản mô phỏng được gắn cờ `users.is_synthetic = 1` và giao diện luôn hiển thị nhãn **"Dữ liệu thử nghiệm"**.

### 4.1. Quy mô và tính xác định (Deterministic)

- **Môn học**: 1 môn duy nhất — `DEMO101` (*Cấu trúc dữ liệu và giải thuật*), thời lượng **6 tuần**, **6 chủ đề** (Mảng và chuỗi, Danh sách liên kết, Ngăn xếp và hàng đợi, Cây nhị phân, Đồ thị, Sắp xếp và tìm kiếm), tổng cộng **18 bài đánh giá** (mỗi chủ đề gồm 2 bài tập thang 10 điểm / 10 câu và 1 bài quiz thang 20 điểm / 20 câu để kiểm chứng quy đổi phần trăm).
- **Cố định tuần hiện tại**: `courses.start_date` được tính lùi tương đối từ ngày chạy script sao cho **tuần hiện tại luôn là tuần 5/6**. Nhờ đó luôn có đúng 17 bài đã giao và 1 bài tuần 6 chưa giao (`not_assigned`) để kiểm chứng tiến độ và lỗi `409`.
- **Tính tái lập**: Sử dụng hạt giống ngẫu nhiên cố định (`DEFAULT_RNG_SEED = 7`). Cùng hạt giống luôn sinh ra cùng điểm số, số câu sai và kết quả phân tích bất kể ngày chạy.

### 4.2. Năm hồ sơ sinh viên mô phỏng (`sv01`–`sv05`, mật khẩu chung `Demo@123`)

| Tài khoản | Kịch bản học tập | Tình huống kiểm thử bao phủ |
|---|---|---|
| `sv01` | Tiến bộ rõ qua từng tuần (`17/17` bài), làm lại 1 bài từ `50%` lên `70%` | Xu hướng **tăng** (`+9.5`), quy tắc chỉ tính **lần làm gần nhất**. |
| `sv02` | Mạnh ở 2 chủ đề đầu, yếu ở Cây nhị phân (`45.0%`) và Đồ thị (`25.0%`), giảm mạnh (`-15.0`), bỏ lỡ 2 bài | **Tài khoản chính cho Usability Test**: đầy đủ cả 3 nhóm Mạnh/Trung bình/Yếu và 3 gợi ý ôn tập kèm đủ 3 loại lý do. |
| `sv03` | Điểm cao ổn định (`80%`–`91.7%`), mọi chủ đề đều **Mạnh** | Trạng thái danh sách gợi ý rỗng với `empty_reason = "no_topic_needs_review"`. |
| `sv04` | Bắt đầu học muộn từ tuần 3 (`9/17` bài), có chủ đề `0` bài và `1` bài | Nhãn `no_data` (`avg_pct = null` khác `0%`), `insufficient` (`< 2` bài) và tiến độ thấp. |
| `sv05` | Học lực trung bình ổn định (`+1.2`), có chủ đề đúng mốc biên `75.0%` và `50.0%` | Kiểm thử ngưỡng biên và quy tắc làm tròn `Decimal ROUND_HALF_UP`. |

Để bảo đảm mọi người tham gia kiểm thử khả năng sử dụng đều bắt đầu từ cùng một trạng thái dữ liệu sạch, nhóm đã đóng gói lệnh reset nhanh một bước (`./scripts/reset-db.sh` trên Linux/macOS/Git Bash và `.\scripts\reset-db.ps1` trên Windows PowerShell, có thêm tùy chọn `--fresh` / `-Fresh` để xóa file SQLite và chạy lại migration từ đầu).

---

## 5. Giới hạn kỹ thuật và hướng mở rộng sau MVP

1. **Dữ liệu mô phỏng, chưa tích hợp LMS thật**: Toàn bộ kết quả học tập và phiên học được sinh tự động (`is_synthetic = 1`), chưa đồng bộ với hệ thống quản lý học tập thật (Moodle/Canvas). Trong triển khai thực tế, cần bổ sung lớp đồng bộ hoặc webhook nhập điểm từ LMS.
2. **Lưu trữ SQLite phù hợp quy mô prototype**: SQLite đơn giản hóa cài đặt và cho phản hồi rất nhanh (`3.33–9.13 ms` trung bình, `< 45 ms` ở trạng thái cold, vượt xa ngưỡng `2000 ms` của `NFR02`), nhưng giới hạn ghi đồng thời. Nhờ sử dụng SQLAlchemy 2.1 và Alembic, hệ thống có thể chuyển sang PostgreSQL mà không thay đổi tầng dịch vụ hay phân tích.
3. **Thu hồi JWT lưu trong bộ nhớ tiến trình**: Danh sách mã `jti` của token đã đăng xuất nằm trong bộ nhớ RAM của tiến trình FastAPI, nên sẽ bị xóa nếu khởi động lại máy chủ và không chia sẻ giữa nhiều worker. Triển khai đa tiến trình cần chuyển danh sách thu hồi sang Redis hoặc bảng CSDL có TTL.
4. **Giới hạn phạm vi chức năng tại mốc đóng băng M4**:
   - Hệ thống phục vụ **1 môn học duy nhất** (`DEMO101`) và tài khoản tạo sẵn (không có luồng đăng ký, quên mật khẩu hay phân quyền giảng viên).
   - Các yêu cầu ưu tiên trung bình (`FR09` ghi nhận phiên học, `FR10` lọc dữ liệu, `FR11` đánh dấu trạng thái gợi ý `accepted`/`dismissed`/`completed`) và so sánh A/B đã chính thức chốt cắt khỏi MVP trước M4 (ghi nhận tại `docs/01-requirements/mvp-scope.md` mục 7); tuy nhiên bảng `study_sessions` và cột `recommendations.status` đã được giữ sẵn trong CSDL để mở rộng thuận tiện.
5. **Tối ưu cho trình duyệt máy tính (`NFR09`)**: Giao diện tập trung cho trình duyệt máy tính (Chrome, Edge, độ phân giải từ `1366×768`), chưa thiết kế ứng dụng di động hay responsive cho màn hình nhỏ.
6. **Gợi ý dựa trên quy tắc giải thích được thay vì học máy**: Bộ gợi ý sử dụng trọng số cố định (`0.5` điểm yếu, `0.3` tỷ lệ sai, `0.2` mức giảm) nhằm bảo đảm tính minh bạch và kiểm chứng được (`NFR05`). Cách tiếp cận này dễ giải thích với sinh viên nhưng chưa tự học trọng số cá nhân hóa theo hành vi dài hạn.
