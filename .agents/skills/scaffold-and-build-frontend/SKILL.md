---
name: scaffold-and-build-frontend
description: >-
  Use this skill when building or updating React pages, forms, authentication flows, components,
  API hooks, and charts in frontend/. Ensures alignment with docs/01-requirements/tech-stack-decision.md,
  docs/03-api/openapi.yaml, existing shared components, and NFR11 accessibility rules.
---

# Quy trình Phát triển & Mở rộng Giao diện Frontend (`frontend/`)

Khung dự án Frontend (Vite 6, React 19, TypeScript, ESLint, Prettier, Vitest, `src/types/api.ts`, `src/mocks/`, `src/api/client.ts`, và bộ component dùng chung `src/components/`) đã được thiết lập sẵn. Khi xây dựng hoặc chỉnh sửa tính năng trong `frontend/`, hãy thực hiện theo quy trình dưới đây:

## Bước 1: Kiểm tra Hợp đồng API & Types Sẵn Có
1. Đọc định nghĩa endpoint và schema tương ứng trong `docs/03-api/openapi.yaml` và file mẫu trong `docs/03-api/examples/*.json`.
2. Tái sử dụng các kiểu TypeScript đã có trong `frontend/src/types/api.ts` (giữ nguyên tên trường `snake_case`). Nếu có thay đổi từ `openapi.yaml`, cập nhật `src/types/api.ts` và đồng bộ `src/mocks/examples/*.json` trước.

## Bước 2: Tái sử dụng Tầng API (`frontend/src/api/`) và TanStack Query
1. Sử dụng `apiRequest` trong `src/api/client.ts` và các hàm API sẵn có (`auth.ts`, `dashboard.ts`, `topics.ts`, `progress.ts`, `recommendations.ts`) cùng bộ khóa `queryKeys` trong `src/api/queryKeys.ts`.
2. **Xác thực (`FR01`, `FR12`)**:
   - `POST /auth/login` (với `auth: false`): lưu `access_token` qua `setAccessToken()`, hiển thị `error.message` qua `AlertBanner` nếu nhận `401 invalid_credentials`.
   - `GET /auth/me`: khôi phục phiên người dùng khi tải lại trang.
   - Đăng xuất (`FR12`): Gọi `logout()` (xóa token cục bộ ngay lập tức và gửi `POST /auth/logout` để Backend thu hồi `jti`), gọi `queryClient.clear()` và chuyển hướng về `/login` (`replace: true`).
3. **Cập nhật kết quả (`FR08`)**:
   - Dùng `useMutation` gọi `createResult()` (`POST /results`).
   - Khi trả `422 validation_error`, hiển thị lỗi chi tiết từng trường từ `error.fields` ngay tại ô nhập tương ứng; khi trả `409 assessment_not_assigned`, hiển thị `error.message`.
   - Khi thành công (`201`), gọi `queryClient.invalidateQueries()` để tự động làm mới toàn bộ truy vấn liên quan (`dashboardSummary`, `topics`, `topicResults`, `weeklyProgress`, `recommendations`).

## Bước 3: Tái sử dụng Design Tokens, Utils & Shared Components (`NFR04`, `NFR11`)
1. Dùng biến CSS trong `src/styles/tokens.css` và CSS Modules (`*.module.css`). Không thêm framework CSS ngoài.
2. Tái sử dụng hàm định dạng và bảng ánh xạ trong `src/utils/format.ts` (`formatPercent`, `formatStudyMinutes`, `LABEL_TEXT`, `TREND_TEXT`, `WEEK_STATE_TEXT`, `ASSESSMENT_STATUS_TEXT`, `EMPTY_REASON_TEXT`) để đảm bảo `null` luôn hiển thị *"Chưa có dữ liệu"* (khác với `0%`).
3. Tái sử dụng các component trong `src/components/common/` (`QueryStateBoundary`, `StatusBadge`, `TrendBadge`, `AlertBanner`, `EmptyState`, `LoadingSkeleton`, `DataSourceTag`) để mọi trang đều đồng nhất và đạt `NFR11` (không chỉ dựa vào màu sắc).

## Bước 4: Kiểm tra Đầy đủ các Trạng thái Giao diện
Đảm bảo mỗi trang/component mới xử lý trọn vẹn 4 trạng thái:
- **Loading**: `LoadingSkeleton` (qua `QueryStateBoundary`).
- **Error**: `AlertBanner` hiển thị `error.message` tiếng Việt + nút thử lại nếu phù hợp.
- **Empty / Null**: `EmptyState` (hỗ trợ `empty_reason` cho Gợi ý) hoặc dấu `—` / *"Chưa có dữ liệu"* cho số liệu `null`.
- **Synthetic Data (`NFR07`)**: Gắn `DataSourceTag` (*"Dữ liệu thử nghiệm"*) khi `is_synthetic === true`.

## Bước 5: Viết Test Vitest & Xác minh Toàn bộ Pipeline
1. Viết test trong `frontend/src/tests/` bằng Vitest + React Testing Library cho luồng thành công, luồng lỗi (`401`/`409`/`422`), trạng thái `null` vs `0%`, và tiêu chí `NFR11`.
2. Chạy đủ 5 lệnh sau tại `frontend/` và chỉ hoàn tất khi tất cả đều pass:
```bash
npm run typecheck
npm run lint
npm run format:check
npm run test
npm run build
```
