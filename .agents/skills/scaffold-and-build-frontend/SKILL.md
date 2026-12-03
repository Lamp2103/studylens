---
name: scaffold-and-build-frontend
description: >-
  Use this skill when initializing the frontend toolchain (package.json, Vite, TypeScript) or
  building React pages, components, API hooks, and charts in frontend/. Ensures alignment with
  docs/01-requirements/tech-stack-decision.md, docs/03-api/openapi.yaml, and NFR11 accessibility rules.
---

# Quy trình Khởi tạo & Phát triển Giao diện Frontend (`frontend/`)

Khi khởi tạo hoặc phát triển các tính năng trong thư mục `frontend/`, hãy thực hiện theo quy trình chuẩn dưới đây:

## Bước 1: Kiểm tra và Khởi tạo Cấu hình Dự án (`frontend/`)
1. Kiểm tra `frontend/package.json`, `frontend/tsconfig.json`, `frontend/vite.config.ts`, `frontend/.env.example`.
2. Nếu các file này đang rỗng (`0 byte`), khởi tạo cấu hình chuẩn theo `docs/01-requirements/tech-stack-decision.md`:
   - **Dependencies chính**: `react`, `react-dom`, `react-router-dom`, `@tanstack/react-query`, `recharts`.
   - **DevDependencies**: `typescript`, `vite`, `@vitejs/plugin-react`, `@types/react`, `@types/react-dom`, `vitest`, `@testing-library/react`, `@testing-library/jest-dom`, `jsdom`, `eslint`, `prettier`.
   - **`frontend/.env.example`**: Khai báo `VITE_API_BASE_URL=http://127.0.0.1:8000` (và `VITE_USE_MOCKS=false` nếu hỗ trợ chế độ chạy mock độc lập).
   - **`frontend/vite.config.ts`**: Cấu hình cổng mặc định `5173` (khớp với `cors_origins` trong `backend/app/core/config.py`) và cấu hình `test` cho Vitest.

## Bước 2: Đồng bộ Types và Mock Data từ Hợp đồng OpenAPI
1. Đọc `docs/03-api/openapi.yaml` (phần `components.schemas`) để khai báo đầy đủ TypeScript interfaces trong `frontend/src/types/`:
   - Giữ nguyên tên trường `snake_case` như trong payload JSON (`average_pct`, `label_counts`, `wrong_rate_pct`, `reason_text`, `empty_reason`, ...).
2. Sao chép hoặc import các file JSON chuẩn từ `docs/03-api/examples/*.json` vào `frontend/src/mocks/` để dùng cho việc phát triển UI song song và chạy unit tests với Vitest.

## Bước 3: Xây dựng Tầng Gọi API (`frontend/src/api/`)
1. **`src/api/client.ts`**:
   - Thiết lập hàm gọi HTTP tới `VITE_API_BASE_URL` (không có tiền tố `/api`).
   - Tự động đính kèm header `Authorization: Bearer <token>` nếu đã đăng nhập.
   - Bóc tách lỗi chuẩn từ cấu trúc `{"error": {"code", "message", "fields"}}` của Backend để hiển thị trực tiếp `error.message` tiếng Việt cho người dùng (`NFR08`).
   - Nếu nhận HTTP `401` trên các trang bảo vệ, xóa token và chuyển hướng về `/login`.
2. **Các module API theo miền**:
   - `src/api/auth.ts`: `POST /auth/login`, `GET /auth/me` (`FR01`, `FR12`).
   - `src/api/dashboard.ts`: `GET /dashboard/summary` (`FR02`).
   - `src/api/topics.ts`: `GET /topics`, `GET /topics/{topic_id}/results`, `POST /results` (`FR03`, `FR08`).
   - `src/api/recommendations.ts`: `GET /recommendations`, `GET /analysis/strengths-weaknesses` (`FR04`, `FR05`, `FR06`).
   - `src/api/progress.ts`: `GET /progress/weekly` (`FR07`).
   - Khi `POST /results` thành công (`201`), gọi `queryClient.invalidateQueries()` của TanStack Query để tự động làm mới dữ liệu Dashboard, Chủ đề, Tiến bộ tuần và Gợi ý ôn tập (`FR08`).

## Bước 4: Thiết lập Design Tokens & Các Thành phần Giao diện
1. **Design Tokens (`src/styles/`)**:
   - Sử dụng CSS Variables cho bảng màu, độ tương phản văn bản tối thiểu `4.5:1` (`NFR11`), khoảng cách và kiểu chữ hỗ trợ tốt tiếng Việt.
2. **Ánh xạ Nhãn & Quy tắc Khả năng Tiếp cận (`NFR11`)**:
   - Tạo hàm tiện ích trong `src/utils/` để định dạng số phần trăm tiếng Việt (dấu phẩy thập phân, phân biệt rõ `null` -> `"Chưa có dữ liệu"` với `0` -> `"0%"`) và ánh xạ `Label` / `TrendStatus` sang tiếng Việt theo Mục 8 của `docs/03-api/metrics-definition.md`.
   - Mọi badge nhãn (`Mạnh`, `Trung bình`, `Yếu`, `Chưa đủ dữ liệu`, `Chưa có dữ liệu`) và xu hướng (`↑ Tăng`, `↓ Giảm`, `→ Ổn định`) phải có chữ và ký hiệu đi kèm, không chỉ dựa vào màu sắc.
3. **5 Trang Chính (`src/pages/`)**:
   - `LoginPage.tsx`: Form đăng nhập, hiển thị lỗi rõ ràng khi sai thông tin (`FR01`).
   - `DashboardPage.tsx`: Tổng quan điểm TB, tiến độ hoàn thành, xu hướng, thống kê số chủ đề theo nhãn, chủ đề cao nhất/thấp nhất, thời gian học (kèm nhãn `"Dữ liệu thử nghiệm"`), và lối tắt cập nhật kết quả mới (`FR02`, `FR04`, `FR08`).
   - `TopicDetailPage.tsx`: Danh sách chủ đề, chi tiết từng bài đánh giá (`done` / `not_done` / `not_assigned`), lịch sử các lần làm bài (`attempts`) và form nhập kết quả bài làm mới (`FR03`, `FR08`).
   - `RecommendationPage.tsx`: Danh sách gợi ý xếp theo `rank`, hiển thị nổi bật `reason_text`, chi tiết từng lý do (`reasons`) và số liệu làm căn cứ (`metrics`) (`FR05`, `FR06`, `NFR05`).
   - `WeeklyProgressPage.tsx`: Biểu đồ Recharts so sánh điểm trung bình và số bài hoàn thành qua các tuần (`FR07`).

## Bước 5: Kiểm thử và Xác minh
1. Viết kiểm thử trong `frontend/src/tests/` bằng Vitest + React Testing Library (kiểm tra hiển thị nhãn `NFR11`, hiển thị giải thích gợi ý `FR06`, xử lý `null` vs `0`, và luồng đăng nhập/bảo vệ route).
2. Chạy kiểm tra kiểu TypeScript (`tsc --noEmit`), lint và test trước khi hoàn tất.
