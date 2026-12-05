---
trigger: glob
globs: **/frontend/**
description: Quy tắc kỹ thuật cho Frontend StudyLens (React 19, TypeScript, Vite 6, Recharts, TanStack Query, CSS Modules & Accessibility NFR11).
---

# Domain Rule: Frontend Engineering (React + TypeScript + Vite)

## 1. Công nghệ & Kiến trúc Frontend (`docs/01-requirements/tech-stack-decision.md`)
- **Stack đã cài đặt (`frontend/package.json`)**: React 19 + TypeScript + Vite 6, React Router 7 (5 trang chính), TanStack Query 5 (`src/api/queryKeys.ts`), Recharts 2, CSS Modules (`*.module.css`) + Design Tokens (`src/styles/tokens.css`), Vitest 3 + React Testing Library, ESLint + Prettier.
- **Không tự ý thêm thư viện ngoài**: Không cài Tailwind CSS, Material UI, Ant Design, Chart.js hay D3. Tái sử dụng tối đa các thành phần đã có trong `src/components/` (`StatusBadge`, `TrendBadge`, `AlertBanner`, `EmptyState`, `LoadingSkeleton`, `DataSourceTag`, `QueryStateBoundary`) và hàm định dạng trong `src/utils/format.ts`.

## 2. Đồng bộ Hợp đồng API, Xác thực & Mock Data
- **Kiểu dữ liệu (`src/types/api.ts`)**: Mọi interface/type TypeScript phải khớp 100% với `docs/03-api/openapi.yaml` (giữ nguyên tên trường `snake_case` của payload JSON trả về từ Backend).
- **Dữ liệu giả lập (`src/mocks/`)**: Sử dụng bản sao 16 file JSON mẫu từ `docs/03-api/examples/*.json` trong `src/mocks/examples/` cho chế độ mock (`VITE_USE_MOCKS=true`) và unit test Vitest.
- **API Client (`src/api/client.ts`)**:
  - Đọc địa chỉ API từ `VITE_API_BASE_URL` (mặc định `http://127.0.0.1:8000`, không có tiền tố `/api`).
  - Tự động gắn header `Authorization: Bearer <token>` từ `localStorage` (`studylens_access_token`).
  - Chuẩn hóa lỗi từ khuôn mẫu `{"error": {"code", "message", "fields"}}` thành `ApiError`; khi nhận HTTP `401`, xóa token và điều hướng về `/login` (`FR01`, `FR12`).
  - **Lưu ý tích hợp thật**: `fallbackToMockOnNetworkError` mặc định là `true` khi có hàm `mock`; cần cẩn trọng khi test tích hợp E2E để không nhầm dữ liệu mock với lỗi kết nối Backend.
- **Đăng xuất (`FR12`)**: Xóa token cục bộ ngay lập tức (`clearAccessToken()`), gửi `POST /auth/logout` kèm Bearer token để Backend thu hồi `jti` trong bộ nhớ (bỏ qua lỗi mạng nếu có), xóa cache TanStack Query (`queryClient.clear()`) và điều hướng về `/login` (`replace: true`).
- **Cập nhật kết quả (`FR08`)**: Sau khi `POST /results` thành công (`201`), gọi `queryClient.invalidateQueries()` để tự động làm mới Dashboard, Chủ đề, Tiến bộ tuần và Gợi ý ôn tập.

## 3. Quy tắc Hiển thị Số liệu, Nhãn & Khả năng Tiếp cận (`NFR04`, `NFR05`, `NFR11`)
1. **Phân biệt rõ `null` và `0`**:
   - Khi `avg_pct`, `wrong_rate_pct` hoặc `delta_pct` là `null`, hiển thị trạng thái **"Chưa có dữ liệu"** (dùng `formatPercent()` trong `src/utils/format.ts`), **tuyệt đối không hiển thị thành `0%`**. Trên biểu đồ đường Recharts, giữ `connectNulls={false}`.
2. **Định dạng số tiếng Việt**:
   - Hiển thị phần trăm với dấu phẩy thập phân theo chuẩn tiếng Việt (`78,3%`, bỏ `,0` thừa như `75%`).
3. **Ánh xạ mã sang chữ tiếng Việt (`docs/03-api/metrics-definition.md` Mục 8)**:
   - Dùng các hằng số ánh xạ chuẩn trong `src/utils/format.ts` (`LABEL_TEXT`, `TREND_TEXT`, `WEEK_STATE_TEXT`, `ASSESSMENT_STATUS_TEXT`, `EMPTY_REASON_TEXT`) thay vì viết lặp chuỗi cứng rải rác.
4. **Không chỉ dựa vào màu sắc (`NFR11`)**:
   - Mọi nhãn mức độ (`Mạnh`, `Trung bình`, `Yếu`, `Chưa đủ dữ liệu`, `Chưa có dữ liệu`) và xu hướng (`↑ Tăng`, `↓ Giảm`, `→ Ổn định`) **bắt buộc có chữ tiếng Việt và biểu tượng đi kèm**, không chỉ phân biệt bằng màu sắc.
   - Các biểu đồ Recharts phải có đầy đủ nhãn trục, đơn vị (`%`), chú giải và tooltip rõ ràng.
5. **Hiển thị Gợi ý có Giải thích (`FR05`, `FR06`) & Minh bạch dữ liệu thử nghiệm (`NFR07`)**:
   - Mỗi `RecommendationCard` phải hiển thị rõ `rank`, tên chủ đề, `reason_text`, danh sách `reasons` và số liệu bằng chứng `metrics`. Khi rỗng, hiển thị thông báo theo `empty_reason`.
   - Khi `is_synthetic === true` (hoặc thẻ Thời gian học `FR09`), luôn hiển thị `DataSourceTag` (*"Dữ liệu thử nghiệm"*).

## 4. Kiểm tra Chất lượng Mã
Luôn chạy đủ 5 lệnh tại `frontend/` trước khi hoàn tất thay đổi:
`npm run typecheck`, `npm run lint`, `npm run format:check`, `npm run test`, `npm run build`.
