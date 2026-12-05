# Hệ thống Design Tokens – StudyLens

> **Công việc:** `W5-A1` (Thành viên 1 – UI/UX + Frontend)
> **File cài đặt thực tế:** [`frontend/src/styles/tokens.css`](../../frontend/src/styles/tokens.css), [`frontend/src/styles/global.css`](../../frontend/src/styles/global.css)
> **Yêu cầu đáp ứng:** `NFR04` (Tính nhất quán), `NFR09` (Tương thích màn hình máy tính Chrome/Edge), `NFR11` (Độ tương phản ≥ 4.5:1 và không chỉ phân biệt bằng màu sắc)

---

## 1. Bảng màu (Color Tokens)

### 1.1. Bề mặt, Văn bản & Thương hiệu

| Token | Giá trị | Công dụng | Độ tương phản trên nền trắng |
|---|---|---|---|
| `--color-bg` | `#f6f7f9` | Nền trang tổng thể | — |
| `--color-surface` | `#ffffff` | Nền thẻ, bảng, biểu mẫu, sidebar | — |
| `--color-surface-subtle` | `#eff1f5` | Tiêu đề bảng, thanh quy tắc, trạng thái hover | — |
| `--color-border` | `#d0d5dd` | Đường viền tiêu chuẩn giữa các khối | — |
| `--color-border-strong` | `#98a2b3` | Viền input, nút phụ, thẻ nhấn mạnh | — |
| `--color-text` | `#101828` | Văn bản chính, tiêu đề, giá trị KPI | `17.7 : 1` (AAA) |
| `--color-text-muted` | `#475467` | Phụ đề, nhãn mô tả, ghi chú | `7.5 : 1` (AAA) |
| `--color-primary` | `#1d4ed8` | Nút hành động chính, tab đang chọn, vòng focus | `6.7 : 1` (AA+) |
| `--color-primary-hover` | `#1e40af` | Trạng thái di chuột của nút chính | `8.6 : 1` (AAA) |
| `--color-primary-contrast` | `#ffffff` | Chữ trên nền `--color-primary` | `6.7 : 1` (AA+) |

### 1.2. Màu ngữ nghĩa (Semantic Tokens — luôn đi kèm chữ + ký hiệu theo `NFR11`)

| Nhóm trạng thái | Nền (`*-bg`) | Chữ (`*-text`) | Viền (`*-border`) | Tỷ lệ tương phản | Ký hiệu & Nhãn chuẩn |
|---|---|---|---|---|---|
| **Mạnh / Tăng / Thành công** | `#dcfce7` | `#166534` | `#86efac` | `6.9 : 1` | `✓ Mạnh`, `↑ Tăng` |
| **Trung bình / Cảnh báo** | `#fef3c7` | `#92400e` | `#fcd34d` | `6.4 : 1` | `~ Trung bình`, `× Tỷ lệ câu sai cao` |
| **Yếu / Giảm / Lỗi** | `#fee2e2` | `#991b1b` | `#fca5a5` | `6.7 : 1` | `! Yếu`, `↓ Giảm` |
| **Trung tính (`null` / Chưa đủ / Ổn định)** | `#f2f4f7` | `#344054` | `#d0d5dd` | `9.5 : 1` | `— Chưa có dữ liệu`, `◌ Chưa đủ dữ liệu`, `→ Ổn định` |
| **Thông tin / Dữ liệu thử nghiệm** | `#dbeafe` | `#1e40af` | `#93c5fd` | `7.6 : 1` | `ⓘ Dữ liệu thử nghiệm`, `● Tuần này` |

---

## 2. Kiểu chữ (Typography Tokens)

- **Font chính (`--font-sans`):** `'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif` (hỗ trợ đầy đủ dấu tiếng Việt trên Windows Chrome/Edge).
- **Chiều cao dòng cơ bản:** `1.5` giúp đọc bảng và đoạn giải thích gợi ý dễ dàng.

| Token | Kích thước | Ứng dụng |
|---|---|---|
| `--text-xs` | `0.75rem` (`12px`) | Ghi chú, nhãn trục biểu đồ, metadata bảng |
| `--text-sm` | `0.875rem` (`14px`) | Nội dung bảng, phụ đề trang, nút điều hướng |
| `--text-base` | `0.9375rem` (`15px`) | Văn bản thân, ô nhập liệu, câu giải thích gợi ý |
| `--text-lg` | `1.125rem` (`18px`) | Tiêu đề thẻ gợi ý, chỉ số thống kê phụ |
| `--text-xl` | `1.25rem` (`20px`) | Tiêu đề chủ đề (`<h2>`), tiêu đề form đăng nhập |
| `--text-2xl` | `1.5rem` (`24px`) | Tiêu đề trang (`<h1>`), giá trị KPI nổi bật |

---

## 3. Khoảng cách, Bo góc, Bóng đổ & Bố cục Desktop (`NFR09`)

- **Thang khoảng cách (bội số 4px):** `--space-1` (`4px`), `--space-2` (`8px`), `--space-3` (`12px`), `--space-4` (`16px`), `--space-6` (`24px`), `--space-8` (`32px`).
- **Bo góc:** `--radius-sm` (`4px` – chip nhỏ), `--radius-md` (`8px` – thẻ, nút, ô nhập), `--radius-pill` (`999px` – badge trạng thái).
- **Bóng đổ nhẹ:** `--shadow-sm` cho thẻ KPI, `--shadow-md` cho thẻ đăng nhập trung tâm.
- **Kích thước màn hình máy tính phổ biến (`1280×720`, `1366×768`, `1440×900`, `1920×1080`):**
  - Thanh điều hướng trái cố định `--sidebar-width: 240px`.
  - Vùng nội dung chính giới hạn `--content-max-width: 1200px` để tránh giãn quá rộng trên màn hình lớn `1920px`.
  - Tự động thu gọn padding ở `≤ 1280px` và chuyển lưới 2 cột sang 1 cột ở `≤ 1080px` / `≤ 1100px` để không bị tràn ngang.
