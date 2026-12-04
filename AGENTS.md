# StudyLens — AI Agent Architecture & Context Guide

## 1. Tổng quan Dự án
**StudyLens** là hệ thống web phân tích kết quả học tập và gợi ý ôn tập cá nhân hóa **kèm lý do giải thích có thể kiểm chứng** (Explainable Rule-Based Learning Analytics).
- **Trọng tâm cốt lõi cần bảo vệ**: Gợi ý ôn tập cá nhân hóa (`FR05`) kèm lý do giải thích và số liệu bằng chứng (`FR06`, `NFR05`), cập nhật dữ liệu học tập (`FR08`), và xác thực an toàn (`FR01`, `FR12`, `NFR06`).
- **Quy mô dữ liệu MVP**: 1 môn học duy nhất (`DEMO101` — Cấu trúc dữ liệu và giải thuật, 6 tuần, 6 chủ đề, 18 bài đánh giá) và 5 tài khoản sinh viên mô phỏng (`sv01`..`sv05`, mật khẩu chung `Demo@123`, đánh dấu `is_synthetic = 1`).

---

## 2. Nguồn Sự Thật Duy Nhất (Single Sources of Truth)
Không suy đoán yêu cầu hoặc tự đặt công thức. Luôn tra cứu các tài liệu gốc dưới đây trước khi viết code:

- **Phạm vi & Yêu cầu**:
  - `docs/01-requirements/mvp-scope.md`: Danh sách chức năng bắt buộc (`FR01`–`FR08`, `FR12`), chức năng hoãn (`FR09`–`FR11`) và tiêu chí hoàn thành (DoD).
  - `docs/01-requirements/tech-stack-decision.md`: Quyết định công nghệ chính thức và kiến trúc phân tầng.
- **Hợp đồng API & Dữ liệu mẫu**:
  - `docs/03-api/openapi.yaml`: Hợp đồng OpenAPI 3.1 chính thức giữa Frontend và Backend.
  - `docs/03-api/examples/*.json`: 16 file JSON mẫu cho mọi endpoint và mã lỗi (được kiểm tra tự động bởi `backend/tests/test_openapi_contract.py`).
- **Toán học Chỉ số & Gợi ý**:
  - `docs/03-api/metrics-definition.md`: Định nghĩa toàn bộ tham số, quy tắc làm tròn `Decimal` (`ROUND_HALF_UP`), gán nhãn chủ đề, xu hướng tuần/chủ đề, công thức tính điểm ưu tiên gợi ý và bảng ánh xạ nhãn tiếng Việt cho Frontend (Mục 8).
  - `backend/tests/reference_metrics.py`: Bản cài đặt tham chiếu chuẩn bằng Python thuần để đối chiếu độ chính xác (`NFR03`).
- **Cơ sở dữ liệu & Dữ liệu mô phỏng**:
  - `docs/03-api/db-schema.md` & `docs/03-api/schema.sql`: Thiết kế 7 bảng SQLite, từ điển dữ liệu và DDL tham chiếu.
  - `docs/03-api/seed-data-design.md`: Thiết kế kịch bản 5 sinh viên `sv01`..`sv05` và bảng kết quả kỳ vọng.
- **Nghiên cứu, Thiết kế UI & Kiểm thử Khả dụng**:
  - `docs/02-research/personas.md`: Bảng nhu cầu `N1`–`N6`, 2 persona và 3 kịch bản sử dụng.
  - `docs/04-design/figma-link.md` & `docs/04-design/component-list.md`: Link Figma 5 màn hình Wireframe và danh mục chi tiết các thành phần UI.
  - `docs/05-testing/usability-test-plan.md` & `docs/05-testing/sus-questionnaire.md`: Kế hoạch kiểm thử khả dụng và bảng hỏi SUS tiếng Việt.

---

## 3. Hiện trạng Triển khai Thực tế (Sau Tuần 3)

### Backend (`backend/` — Python 3.12, FastAPI, SQLAlchemy 2.1, Alembic, SQLite)
- **Đã hoàn thành & kiểm thử xanh (`216 passed`, `ruff check` & `ruff format` sạch)**:
  - `app/core/`: `config.py`, `database.py` (SQLAlchemy 2.x sync, tự động bật `PRAGMA foreign_keys=ON`), `security.py` (`bcrypt` trực tiếp + JWT HS256 chuẩn RFC 7519), `time.py` (`to_iso`, `utc_now_iso`).
  - `app/models/`: Đủ 7 bảng (`User`, `Course`, `Topic`, `Assessment`, `Result`, `StudySession`, `Recommendation`) + `enums.py` + `_common.py`.
  - `app/schemas/`: Đủ toàn bộ Pydantic v2 schemas cho `openapi.yaml`.
  - `app/analytics/`: Hoàn thiện bộ tính toán độc lập khỏi FastAPI (`constants.py`, `types.py`, `metrics.py`, `recommender.py`), khớp tuyệt đối với `tests/reference_metrics.py` trên cả 5 sinh viên `sv01`..`sv05`.
  - `app/services/`: Hoàn thiện tầng dịch vụ cho `dashboard`, `topics`, `analysis`, `progress`, `recommendations` (tạo lười + làm mới), và `results` (ghi kết quả + tính lại gợi ý trong cùng 1 giao dịch DB).
  - `app/api/deps.py`: `DbSession` và `CurrentUser` (xác thực Bearer JWT).
  - `app/api/routes/`: Đã triển khai **8/10** endpoint (`GET /health`, `GET /dashboard/summary`, `GET /topics`, `GET /topics/{topic_id}/results`, `GET /analysis/strengths-weaknesses`, `GET /progress/weekly`, `GET /recommendations`, `POST /results`).
  - `app/seed/seed_data.py` & `alembic/`: Migration khởi tạo 7 bảng và script seed dữ liệu xác định.
- **Đang chờ hoàn thiện (Ưu tiên cao)**:
  - `app/api/routes/auth.py` (và `tests/test_auth.py`): Triển khai 2 endpoint còn thiếu trong `openapi.yaml` là **`POST /auth/login`** và **`GET /auth/me`** (`FR01`, `FR12`), đăng ký vào `app/api/routes/__init__.py`.

### Frontend (`frontend/` — React 19, TypeScript, Vite 6, React Router 7, TanStack Query 5, Recharts 2, Vitest 3)
- **Đã hoàn thành & kiểm thử xanh (`typecheck`, `lint`, `format:check`, `37 passed`, `build` sạch)**:
  - `src/types/api.ts`: Đủ toàn bộ TypeScript interfaces khớp 100% `snake_case` với `openapi.yaml`.
  - `src/mocks/`: Bản sao 16 file JSON mẫu và hàm helper mock (`src/mocks/index.ts`).
  - `src/api/`: `client.ts` (gắn Bearer JWT, chuẩn hóa lỗi `ErrorResponse`, xử lý `401`), `queryKeys.ts`, `auth.ts`, `dashboard.ts`, `topics.ts`, `progress.ts`, `recommendations.ts`.
  - `src/utils/format.ts`: Định dạng số tiếng Việt, phân biệt `null` vs `0%`, ánh xạ nhãn/xu hướng theo `metrics-definition.md` Mục 8.
  - `src/components/`: Đủ các thành phần dùng chung chuẩn `NFR11` (`StatusBadge`, `TrendBadge`, `AlertBanner`, `EmptyState`, `LoadingSkeleton`, `DataSourceTag`, `QueryStateBoundary`), biểu đồ (`TopicScoreBarChart`, `WeeklyProgressLineChart`), dashboard/topic (`KpiCard`, `StrengthsWeaknessesPanel`, `TopicSelectorTabs`, `TopicSummaryCard`, `AssessmentHistoryTable`) và gợi ý (`RecommendationCard`, `RecommendationRuleBanner`, `TopRecommendationPreview`).
  - `src/pages/`: Đã hoàn thiện 4 trang (`DashboardPage`, `TopicDetailPage`, `WeeklyProgressPage`, `RecommendationPage`).
- **Đang chờ hoàn thiện (Ưu tiên cao)**:
  - `src/pages/LoginPage.tsx`: Hiện vẫn là khung placeholder từ Tuần 1 — cần xây dựng biểu mẫu đăng nhập gọi `POST /auth/login`, hiển thị lỗi `401 invalid_credentials` rõ ràng.
  - Xác thực & bảo vệ route (`FR01`, `FR12`): Chặn truy cập các trang khi chưa đăng nhập, thêm nút **Đăng xuất** thật trên `AppLayout.tsx`, và sửa `logout()` trong `src/api/auth.ts` không gọi `POST /auth/logout` (vì Backend dùng JWT stateless, không có endpoint này).
  - `ResultEntryForm` (`FR08`): Thêm biểu mẫu nhập kết quả bài làm mới gọi `POST /results` trên `TopicDetailPage.tsx` kèm `invalidateQueries` của TanStack Query.

---

## 4. Nguyên tắc Bất khả xâm phạm (Global Guardrails)

1. **Contract-First API**: Mọi thay đổi về đường dẫn, tham số hoặc cấu trúc JSON của API phải cập nhật `docs/03-api/openapi.yaml` và `docs/03-api/examples/*.json` **TRƯỚC**, sau đó mới sửa code Backend/Frontend.
2. **Triple-Sync Database**: Khi thay đổi cấu trúc bảng, phải đồng bộ cả 3 nơi: `backend/app/models/`, migration trong `backend/alembic/versions/`, và `docs/03-api/schema.sql`.
3. **ASCII-Only cho File Cấu hình Backend**: Các file `alembic.ini`, `requirements.txt`, `requirements-dev.txt`, `pyproject.toml`, `.env.example`, `.python-version` trong `backend/` **chỉ được chứa ký tự ASCII (tiếng Anh)** (được kiểm tra bởi `test_config_files.py` để tránh lỗi mã hóa `cp1252` trên Windows).
4. **Không Tự Ý Thêm Thư Viện Ngoài**: Chỉ sử dụng các thư viện đã được xác nhận trong `backend/requirements.txt`, `backend/requirements-dev.txt`, `frontend/package.json` và `docs/01-requirements/tech-stack-decision.md`. Không cài thêm `PyJWT`, `python-jose`, `passlib`, hoặc Tailwind CSS khi chưa có yêu cầu rõ ràng.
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

### Frontend (chạy từ thư mục `frontend/`)
```bash
npm ci                                      # Cài đặt dependencies theo package-lock.json
npm run dev                                 # Chạy dev server tại http://127.0.0.1:5173
npm run typecheck                           # Kiểm tra kiểu TypeScript (tsc --noEmit)
npm run lint                                # Kiểm tra ESLint
npm run format:check                        # Kiểm tra định dạng Prettier
npm run test                                # Chạy bộ test Vitest
npm run build                               # Kiểm tra build production
```

### Hệ thống Rules & Skills chuyên biệt
- Xem `.agents/rules/` để nắm các quy tắc chi tiết theo từng miền (API/Analytics, Backend, Frontend).
- Kích hoạt các skills trong `.agents/skills/` khi thực hiện quy trình thêm API endpoint, chỉnh sửa analytics engine, tạo migration CSDL hoặc phát triển giao diện Frontend.
