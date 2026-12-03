---
trigger: glob
globs: **/frontend/**
description: Quy tắc kỹ thuật cho Frontend StudyLens (React, TypeScript, Vite, Recharts, TanStack Query, CSS Modules & Accessibility NFR11).
---

# Domain Rule: Frontend Engineering (React + TypeScript + Vite)

## 1. Công nghệ & Kiến trúc Frontend (`docs/01-requirements/tech-stack-decision.md`)
- **Stack chính thức**: React + TypeScript + Vite, React Router (5 trang chính), TanStack Query (quản lý trạng thái gọi API: loading, error, retry, invalidation), Recharts (biểu đồ), CSS Modules + biến CSS (Design Tokens), Vitest + React Testing Library.
- **Không tự ý thêm thư viện ngoài**: Không cài Tailwind CSS, Material UI, Ant Design, Chart.js hay D3. Sử dụng CSS Modules (`.module.css`) kết hợp biến CSS trong `src/styles/`.

## 2. Đồng bộ Hợp đồng API & Mock Data
- **Kiểu dữ liệu (`src/types/`)**: Mọi interface/type TypeScript phải phản ánh chính xác các schema trong `docs/03-api/openapi.yaml` (giữ đúng tên trường `snake_case` của payload JSON trả về từ API).
- **Dữ liệu giả lập (`src/mocks/`)**: Sử dụng trực tiếp nội dung từ `docs/03-api/examples/*.json` khi phát triển giao diện hoặc viết unit test trước khi nối với Backend thật.
- **API Client (`src/api/client.ts`)**:
  - Đọc địa chỉ API từ biến môi trường Vite (`VITE_API_BASE_URL`, mặc định `http://127.0.0.1:8000`).
  - Tự động gắn header `Authorization: Bearer <token>` cho các request yêu cầu đăng nhập.
  - Chuẩn hóa xử lý lỗi từ khuôn mẫu `{"error": {"code", "message", "fields"}}` của Backend; khi nhận HTTP `401`, xóa phiên đăng nhập và điều hướng về `/login` (`FR01`, `FR12`).

## 3. Quy tắc Hiển thị Số liệu, Nhãn & Khả năng Tiếp cận (`NFR04`, `NFR05`, `NFR11`)
1. **Phân biệt rõ `null` và `0`**:
   - Khi `avg_pct`, `wrong_rate_pct` hoặc `delta_pct` là `null`, giao diện phải hiển thị trạng thái **"Chưa có dữ liệu"** (ví dụ: `—` hoặc nhãn `"Chưa có dữ liệu"`), **tuyệt đối không hiển thị thành `0%`**.
2. **Định dạng số tiếng Việt**:
   - Hiển thị phần trăm với dấu phẩy thập phân theo chuẩn tiếng Việt (ví dụ: `78,3%`, hoặc bỏ `,0` thừa như `75%` khớp với hàm `fmt()` trong `metrics-definition.md`).
3. **Ánh xạ mã sang chữ tiếng Việt (`docs/03-api/metrics-definition.md` Mục 8)**:
   - Nhãn chủ đề (`Label`):
     - `strong` -> `"Mạnh"`
     - `medium` -> `"Trung bình"`
     - `weak` -> `"Yếu"`
     - `insufficient` -> `"Chưa đủ dữ liệu"`
     - `no_data` -> `"Chưa có dữ liệu"`
   - Xu hướng (`TrendStatus`):
     - `up` -> `"Tăng"`
     - `down` -> `"Giảm"`
     - `stable` -> `"Ổn định"`
     - `insufficient` -> `"Chưa đủ dữ liệu"`
4. **Không chỉ dựa vào màu sắc (`NFR11`)**:
   - Mọi nhãn mức độ (`Mạnh` / `Trung bình` / `Yếu` / `Chưa đủ dữ liệu` / `Chưa có dữ liệu`) và chỉ báo xu hướng (`Tăng` / `Giảm` / `Ổn định`) **bắt buộc phải hiển thị kèm chữ tiếng Việt hoặc biểu tượng trực quan (như mũi tên `↑`, `↓`, `→`)**, không bao giờ chỉ phân biệt bằng màu xanh/vàng/đỏ.
   - Các biểu đồ Recharts phải có đầy đủ nhãn trục, đơn vị (`%`), chú giải (legend) và tooltip rõ ràng.
5. **Hiển thị Gợi ý có Giải thích (`FR05`, `FR06`)**:
   - Mỗi thẻ gợi ý ôn tập phải hiển thị rõ thứ tự ưu tiên (`rank`), tên chủ đề, câu giải thích (`reason_text` / danh sách `reasons[].detail`) và số liệu bằng chứng (`metrics`: điểm TB, số câu sai/tổng số câu, xu hướng) để sinh viên kiểm chứng được lý do hệ thống đưa ra gợi ý.
   - Khi danh sách gợi ý rỗng (`items.length === 0`), hiển thị thông báo thân thiện dựa theo `empty_reason` (`no_topic_needs_review` hoặc `insufficient_data`).
   - Khi hiển thị thẻ thời gian học (`FR09` hoãn trong MVP) hoặc tài khoản `is_synthetic === true`, hiển thị rõ nhãn ghi chú **"Dữ liệu thử nghiệm"** (`NFR07`).
