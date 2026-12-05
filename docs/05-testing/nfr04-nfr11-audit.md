# Biên bản Rà soát NFR04, NFR11 & NFR09 (Frontend) – StudyLens

> **Công việc:** `W4-A4` (Thành viên 1 – UI/UX + Frontend)
> **Phạm vi rà soát:** Toàn bộ 5 màn hình (`LoginPage`, `DashboardPage`, `TopicDetailPage`, `WeeklyProgressPage`, `RecommendationPage`), bộ thành phần dùng chung (`src/components/common/`), biểu đồ Recharts (`src/components/charts/`) và hệ thống biến CSS (`src/styles/`).

---

## 1. Bảng kiểm tra độ tương phản màu (NFR11 — WCAG AA ≥ 4.5:1)

| Cặp màu trong `tokens.css` | Màu chữ | Màu nền | Tỷ lệ tương phản xấp xỉ | Đánh giá |
|---|---|---|---|---|
| Văn bản chính | `#101828` | `#ffffff` / `#f6f7f9` | `17.7 : 1` / `16.4 : 1` | Đạt (AAA) |
| Văn bản phụ | `#475467` | `#ffffff` / `#f6f7f9` | `7.5 : 1` / `6.9 : 1` | Đạt (AAA) |
| Nút chính (`primary`) | `#ffffff` | `#1d4ed8` | `6.7 : 1` | Đạt (AA+) |
| Nhãn `Mạnh` (`strong`) | `#166534` | `#dcfce7` | `6.9 : 1` | Đạt (AA+) |
| Nhãn `Trung bình` (`medium`) | `#92400e` | `#fef3c7` | `6.4 : 1` | Đạt (AA+) |
| Nhãn `Yếu` (`weak`) | `#991b1b` | `#fee2e2` | `6.7 : 1` | Đạt (AA+) |
| Nhãn `Chưa đủ / Chưa có` (`neutral`) | `#344054` | `#f2f4f7` | `9.5 : 1` | Đạt (AAA) |
| Nhãn `Dữ liệu thử nghiệm` (`info`) | `#1e40af` | `#dbeafe` | `7.6 : 1` | Đạt (AAA) |

---

## 2. Danh sách lỗi phát hiện & Bản sửa đã áp dụng

| Mã lỗi | Hạng mục (`NFR`) | Mô tả vấn đề phát hiện | File đã sửa | Trạng thái |
|---|---|---|---|---|
| **A4-01** | Thao tác bàn phím (`NFR11`) | Thiếu quy tắc `:focus-visible` toàn cục cho link điều hướng, nút `Đăng xuất`, tab chủ đề và nút hành động; thiếu hỗ trợ `prefers-reduced-motion`. | `frontend/src/styles/global.css` | Đã sửa |
| **A4-02** | Thao tác bàn phím (`NFR11`) | Chưa có liên kết bỏ qua thanh điều hướng (*"Chuyển tới nội dung chính"*) khiến người dùng bàn phím phải nhấn `Tab` nhiều lần qua sidebar. | `frontend/src/components/layout/AppLayout.tsx`, `AppLayout.module.css` | Đã sửa |
| **A4-03** | Nhãn biểu đồ (`NFR11`) | Hai biểu đồ Recharts (`TopicScoreBarChart`, `WeeklyProgressLineChart`) chưa có `role="img"` + `aria-label` mô tả và `WeeklyProgressLineChart` thiếu `<Legend />`. | `frontend/src/components/charts/TopicScoreBarChart.tsx`, `WeeklyProgressLineChart.tsx` | Đã sửa |
| **A4-04** | Bảng dữ liệu (`NFR11`) | Các thẻ tiêu đề cột `<th>` trong bảng lịch sử làm bài và bảng tiến độ theo tuần chưa có `scope="col"` và `<table>` chưa liên kết `aria-labelledby`. | `frontend/src/components/dashboard/AssessmentHistoryTable.tsx`, `frontend/src/pages/WeeklyProgressPage.tsx` | Đã sửa |
| **A4-05** | Nhất quán nhãn & màu (`NFR04`, `NFR11`) | Badge trạng thái tuần (`Đã qua` / `Tuần này` / `Sắp tới`) ở `WeeklyProgressPage` chưa có ký hiệu đi kèm như `StatusBadge`/`TrendBadge`, và chữ trạng thái `Sắp tới` dùng màu phụ nhạt hơn `neutral-text`. | `frontend/src/pages/WeeklyProgressPage.tsx`, `WeeklyProgressPage.module.css` | Đã sửa |

---

## 3. Kiểm tra nhất quán giữa các trang (`NFR04`) & Tương thích trình duyệt (`NFR09`)

- **Nhất quán nhãn chữ:** Toàn bộ 5 trang dùng chung bảng ánh xạ duy nhất tại `frontend/src/utils/format.ts` (khớp 100% `docs/03-api/metrics-definition.md` Mục 8).
- **Phân biệt `null` và `0%`:** Thống nhất qua `formatPercent()` trên cả Dashboard, Chi tiết chủ đề, Tiến bộ tuần và Gợi ý ôn tập (`null` → `"Chưa có dữ liệu"` / `—`, `0` → `"0%"`).
- **Tương thích trình duyệt máy tính (`NFR09`):** Sử dụng chuẩn CSS Grid/Flexbox, CSS Custom Properties, `:focus-visible` và SVG Recharts hỗ trợ đầy đủ trên các phiên bản hiện hành của **Google Chrome** và **Microsoft Edge**.
- **Kiểm chứng tự động:** `npm run typecheck`, `npm run lint` (`0` lỗi, `0` cảnh báo), `npm run format:check`, `npm run test` (`57/57` tests xanh) và `npm run build` đều đạt.

---

## 4. Kết quả rà soát khả năng tiếp cận lượt 2 (`W5-A4` — Chuẩn Lighthouse / axe)

| Mã lỗi | Hạng mục kiểm tra (`Lighthouse` / `axe`) | Mô tả vấn đề phát hiện ở lượt 2 | File đã sửa | Trạng thái |
|---|---|---|---|---|
| **A4-06** | Nhất quán `NFR07` & `NFR04` | Nhãn `"Dữ liệu thử nghiệm"` mới có ở header Dashboard và thẻ user sidebar, chưa xuất hiện đồng bộ tại phần đầu 3 trang *Chi tiết chủ đề*, *Tiến bộ theo tuần*, *Gợi ý ôn tập*. | `PageHeader.tsx`, `DashboardPage.tsx`, `TopicDetailPage.tsx`, `WeeklyProgressPage.tsx`, `RecommendationPage.tsx` | Đã sửa |
| **A4-07** | ARIA Landmark & Form (`NFR11`) | Thẻ `<nav>` trong `AppLayout` chưa có `aria-label` riêng; 2 ô nhập trên `LoginPage` chưa gắn `aria-required="true"` và `aria-invalid` khi lỗi rỗng. | `AppLayout.tsx`, `LoginPage.tsx` | Đã sửa |
| **A4-08** | Trạng thái thử lại lỗi mạng (`NFR08`) | Nút **Thử lại** trên `AlertBanner` chưa khóa trạng thái khi `QueryStateBoundary` đang `isRefetching`, có thể gây bấm lặp liên tiếp. | `AlertBanner.tsx`, `QueryStateBoundary.tsx` | Đã sửa |

### Tổng hợp tiêu chí Lighthouse / axe đạt chuẩn trên 5 màn hình
- **Document & Landmarks:** `<html lang="vi">`, tiêu đề `<title>` rõ ràng, mỗi trang có duy nhất 1 `<h1>`, đủ landmark `<aside>`, `<nav aria-label>`, `<main id="main-content">`, `<header>`.
- **Color Contrast (`NFR11`):** 100% cặp màu trong `tokens.css` đạt `≥ 6.4 : 1` (vượt ngưỡng WCAG AA `4.5 : 1`).
- **Keyboard & Motion:** Hỗ trợ skip link, `:focus-visible` toàn cục, `prefers-reduced-motion: reduce`, vùng bấm nút ≥ 36px, cỡ chữ thân ≥ 14px.
- **Charts & Tables:** Biểu đồ Recharts có `role="img"`, `aria-label`, `<Legend />`, đường tham chiếu và bảng/danh sách đối chiếu; bảng dùng `<th scope="col">` và `aria-labelledby`.

---

## 5. Tổng hợp các bản sửa lỗi giao diện trước đóng băng (`W5-A5`)

| Mã lỗi | Màn hình / Thành phần | Mô tả lỗi giao diện / trải nghiệm phát hiện | File đã sửa | Trạng thái |
|---|---|---|---|---|
| **A5-01** | Dashboard (`DashboardPage`) | Nhãn `"Dữ liệu thử nghiệm"` bị lặp 2 lần trên Dashboard (vừa ở `PageHeader` vừa ở thẻ KPI *Thời gian học*). | `frontend/src/pages/DashboardPage.tsx` | Đã sửa |
| **A5-02** | Chi tiết chủ đề (`TopicDetailPage`) | Tiêu đề `<h1>` hiển thị mã kỹ thuật thô `Chi tiết chủ đề #4` thay vì tên chủ đề thực tế (*Chi tiết chủ đề: Cây nhị phân*). | `frontend/src/pages/TopicDetailPage.tsx`, `routing.test.tsx`, `topicDetailPage.test.tsx` | Đã sửa |
| **A5-03** | Biểu mẫu nhập kết quả (`ResultEntryForm`) | Tiêu đề lộ mã yêu cầu kỹ thuật `(FR08)` và danh sách bài trong dropdown chưa đánh dấu rõ bài ở trạng thái `Chưa làm` (gây khó chọn ở nhiệm vụ T5). | `frontend/src/components/dashboard/ResultEntryForm.tsx` | Đã sửa |
| **A5-04** | Bảng lịch sử bài làm (`AssessmentHistoryTable`) | Câu giải thích quy tắc tính điểm lộ tên trường CSDL `attempt_no` thay vì ngôn ngữ tự nhiên cho sinh viên (*lần làm sau cùng*). | `frontend/src/components/dashboard/AssessmentHistoryTable.tsx` | Đã sửa |


