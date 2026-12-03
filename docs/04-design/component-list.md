# Danh sách Thành phần Giao diện (UI Component List) – StudyLens

> **Công việc:** `W1-A4` (Thành viên 1 – UI/UX + Frontend)
> **Tài liệu đối chiếu:** [`figma-link.md`](./figma-link.md), [`personas.md`](../02-research/personas.md), [`tech-stack-decision.md`](../01-requirements/tech-stack-decision.md), [`openapi.yaml`](../03-api/openapi.yaml), [`metrics-definition.md`](../03-api/metrics-definition.md)

---

## 1. Nguyên tắc tổ chức & Quy ước kỹ thuật

- **Công nghệ giao diện:** React + TypeScript + CSS Modules (`*.module.css`) kết hợp biến CSS trong `frontend/src/styles/tokens.css`. Không sử dụng framework CSS ngoài (Tailwind, MUI, Ant Design).
- **Biểu đồ:** Toàn bộ biểu đồ dùng **Recharts**, có đầy đủ nhãn trục, đơn vị `%`, chú giải (legend) và tooltip tiếng Việt.
- **Khả năng tiếp cận (`NFR11`):** Mọi trạng thái phân loại (`Mạnh`, `Trung bình`, `Yếu`, `Chưa đủ dữ liệu`, `Chưa có dữ liệu`) và xu hướng (`Tăng`, `Giảm`, `Ổn định`) **bắt buộc có chữ và/hoặc ký hiệu đi kèm**, không bao giờ chỉ phân biệt bằng màu sắc.
- **Nhất quán dữ liệu (`NFR04`, `NFR07`):**
  - Giá trị `null` hiển thị `—` hoặc `"Chưa có dữ liệu"`, tuyệt đối không hiển thị `0%`.
  - Số phần trăm định dạng theo chuẩn tiếng Việt (dấu phẩy thập phân, ví dụ `78,3%`).
  - Mọi dữ liệu mô phỏng (như thẻ Thời gian học `FR09` hoặc tài khoản `is_synthetic = true`) phải gắn nhãn `"Dữ liệu thử nghiệm"`.

---

## 2. Danh mục chi tiết Thành phần Giao diện

### 2.1. Nhóm Bố cục & Điều hướng (`frontend/src/components/layout/`)

| Thành phần | Vai trò | Props / Dữ liệu chính | Yêu cầu liên quan |
|---|---|---|---|
| `AppLayout` | Khung ứng dụng 2 cột (`SidebarNav` cố định 240px + vùng nội dung chính `<Outlet />`) | `children` / `<Outlet />` | Toàn bộ 4 trang sau đăng nhập *(đã dựng khung ở W1-A3)* |
| `SidebarNav` | Thanh điều hướng trái gồm tên môn học (`DEMO101`), 4 mục menu, thông tin sinh viên và nút **Đăng xuất** | `user`, `course`, `onLogout` | `FR01`, `FR12`, `NFR01` |
| `PageHeader` | Phần đầu mỗi trang gồm tiêu đề `<h1>`, phụ đề ngữ cảnh, nhãn dữ liệu thử nghiệm và nút hành động chính | `title`, `subtitle`, `showSyntheticTag`, `actions` | `NFR01`, `NFR04`, `NFR07` |

---

### 2.2. Nhóm Thành phần Dùng chung (`frontend/src/components/common/`)

| Thành phần | Vai trò | Props / Dữ liệu chính | Yêu cầu & Quy tắc hiển thị |
|---|---|---|---|
| `StatusBadge` | Hiển thị nhãn phân loại chủ đề nhất quán trên toàn ứng dụng | `label: 'strong' \| 'medium' \| 'weak' \| 'insufficient' \| 'no_data'` | `FR04`, `NFR11` — Ánh xạ: `✓ Mạnh`, `~ Trung bình`, `! Yếu`, `Chưa đủ dữ liệu`, `Chưa có dữ liệu` |
| `TrendBadge` | Hiển thị trạng thái xu hướng kèm độ lệch `delta_pct` | `status: 'up' \| 'down' \| 'stable' \| 'insufficient'`, `deltaPct: number \| null` | `FR02`, `FR07`, `NFR11` — Ánh xạ: `↑ Tăng`, `↓ Giảm`, `→ Ổn định`, `Chưa đủ dữ liệu` |
| `AlertBanner` | Hộp thông báo lỗi / thành công chuẩn hóa từ payload `Error` của Backend | `variant: 'error' \| 'success' \| 'info'`, `message`, `fieldErrors?` | `FR01`, `FR08`, `NFR06`, `NFR08` — Hiển thị trực tiếp `error.message` tiếng Việt |
| `EmptyState` | Hiển thị trạng thái trống rõ ràng khi không có dữ liệu hoặc không có gợi ý | `title`, `description`, `emptyReason?`, `action?` | `FR05`, `NFR04` — Hỗ trợ riêng `insufficient_data` và `no_topic_needs_review` |
| `LoadingSkeleton` | Khung chờ tải dữ liệu đồng bộ với trạng thái `isLoading` của TanStack Query | `variant: 'card' \| 'chart' \| 'table' \| 'list'`, `count?` | `NFR02`, `NFR08` |
| `DataSourceTag` | Nhãn nhỏ ghi chú nguồn dữ liệu mô phỏng | `label = "Dữ liệu thử nghiệm"` | `FR09`, `NFR07` |

---

### 2.3. Nhóm Dashboard & Chi tiết Chủ đề (`frontend/src/components/dashboard/`)

| Thành phần | Vai trò | Nguồn API / Props chính | Yêu cầu liên quan |
|---|---|---|---|
| `KpiCard` | Thẻ hiển thị 1 chỉ số tổng quan (Điểm TB, Tiến độ, Xu hướng tuần, Thời gian học) | `GET /dashboard/summary` (`title`, `value`, `subtext`, `badge?`, `isNull?`) | `FR02`, `FR09`, `NFR04`, `NFR07` |
| `StrengthsWeaknessesPanel` | Khối liệt kê nhanh nhóm chủ đề **Điểm mạnh** (`≥ 75%`) và **Cần cải thiện** (`< 50%`) kèm liên kết mở chi tiết | `GET /analysis/strengths-weaknesses` (`strong_topics`, `weak_topics`) | `FR04`, `NFR11` |
| `TopicSelectorTabs` | Thanh tab/pill chọn nhanh 6 chủ đề kèm điểm TB hiện tại; hỗ trợ điều hướng bằng bàn phím | `GET /topics` (`topics[]`, `activeTopicId`, `onSelect`) | `FR03`, `NFR01`, `NFR11` |
| `TopicSummaryCard` | Thẻ tóm tắt chỉ số của chủ đề đang chọn (nhãn, điểm TB, tỷ lệ câu sai, số bài đã làm, xu hướng chủ đề) | `GET /topics/{topic_id}/results` (`topic`) | `FR03`, `FR04`, `NFR04` |
| `AssessmentHistoryTable` | Bảng danh sách bài đánh giá và lịch sử các lần làm bài (`attempts`); đánh dấu rõ `● Lần gần nhất` được dùng tính điểm | `GET /topics/{topic_id}/results` (`assessments[]`) | `FR03`, `NFR03`, `NFR04` |
| `ResultEntryForm` | Biểu mẫu nhập kết quả bài làm mới (chọn bài, điểm, số câu sai, thời gian làm); báo lỗi từng trường khi nhập sai | `POST /results` (`assessments[]`, `onSuccess`, `fieldErrors`) | `FR08`, `NFR08` — Khi lưu thành công (`201`) tự động `invalidateQueries` toàn bộ cache liên quan |

---

### 2.4. Nhóm Biểu đồ Trực quan hóa (`frontend/src/components/charts/`)

| Thành phần | Loại biểu đồ (Recharts) | Nguồn API & Chi tiết hiển thị | Yêu cầu liên quan |
|---|---|---|---|
| `TopicScoreBarChart` | `ResponsiveContainer` + `BarChart` | `GET /topics` — Cột điểm TB % cho 6 chủ đề; có 2 đường `ReferenceLine` tại `75%` (*Mạnh*) và `50%` (*Trung bình*); nhãn số trên cột; tooltip hiện điểm %, nhãn chữ và số bài; nhấp vào cột mở `/topics/:topicId` | `FR02`, `FR03`, `FR04`, `NFR11` |
| `WeeklyProgressLineChart` | `ResponsiveContainer` + `LineChart` | `GET /progress/weekly` — Đường điểm TB % theo `week_no` (`Tuần 1 → Tuần 6`); đặt `connectNulls={false}` để không vẽ nối giả qua tuần chưa có dữ liệu; nhãn trục Y (`0%–100%`) và bảng đối chiếu chi tiết đi kèm bên dưới | `FR07`, `NFR04`, `NFR11` |

---

### 2.5. Nhóm Gợi ý Ôn tập có Giải thích (`frontend/src/components/recommendation/`)

| Thành phần | Vai trò | Nguồn API / Props chính | Yêu cầu liên quan |
|---|---|---|---|
| `RecommendationRuleBanner` | Thanh giải thích công thức tính điểm ưu tiên và điều kiện tối thiểu `2` bài để người học hiểu cơ chế xếp hạng | Tĩnh (theo `metrics-definition.md` mục 5) | `FR06`, `NFR05` |
| `RecommendationCard` | Thẻ gợi ý đầy đủ theo thứ tự `rank` (`#1..#5`), hiển thị điểm ưu tiên, `StatusBadge`, danh sách `ReasonChip`, đoạn giải thích `reason_text`, số liệu bằng chứng `metrics` và nút xem chi tiết chủ đề | `GET /recommendations` (`item: RecommendationItem`) | `FR05`, `FR06`, `NFR05`, `NFR11` |
| `ReasonChip` | Thẻ ngắn hiển thị mã lý do đã ánh xạ sang tiếng Việt (`low_average`, `many_wrong_answers`, `declining_trend`) | `code: ReasonCode`, `detail: string` | `FR06`, `NFR05` |
| `TopRecommendationPreview` | Thẻ xem trước gọn cho gợi ý ưu tiên `#1` đặt ngay trên Dashboard kèm liên kết *"Xem tất cả gợi ý →"* | `GET /recommendations` (`items[0]`, `totalCount`) | `FR02`, `FR05`, `FR06` |

---

## 3. Ma trận sử dụng Component trên 5 màn hình

| Thành phần | 01. Đăng nhập | 02. Dashboard | 03. Chi tiết chủ đề | 04. Tiến bộ theo tuần | 05. Gợi ý ôn tập |
|---|:---:|:---:|:---:|:---:|:---:|
| `AppLayout` & `SidebarNav` | — | ✓ | ✓ | ✓ | ✓ |
| `PageHeader` | — | ✓ | ✓ | ✓ | ✓ |
| `StatusBadge` | — | ✓ | ✓ | — | ✓ |
| `TrendBadge` | — | ✓ | ✓ | ✓ | ✓ |
| `AlertBanner` | ✓ | ✓ | ✓ | ✓ | ✓ |
| `EmptyState` | — | ✓ | ✓ | ✓ | ✓ |
| `LoadingSkeleton` | — | ✓ | ✓ | ✓ | ✓ |
| `DataSourceTag` | ✓ | ✓ | — | — | — |
| `KpiCard` | — | ✓ | — | ✓ | — |
| `StrengthsWeaknessesPanel` | — | ✓ | — | — | — |
| `TopicSelectorTabs` | — | — | ✓ | — | — |
| `TopicSummaryCard` | — | — | ✓ | — | — |
| `AssessmentHistoryTable` | — | — | ✓ | — | — |
| `ResultEntryForm` | — | *(nút mở)* | ✓ | — | — |
| `TopicScoreBarChart` | — | ✓ | — | — | — |
| `WeeklyProgressLineChart` | — | — | — | ✓ | — |
| `RecommendationRuleBanner` | — | — | — | — | ✓ |
| `RecommendationCard` & `ReasonChip` | — | — | — | — | ✓ |
| `TopRecommendationPreview` | — | ✓ | — | — | — |

---

## 4. Checklist nghiệm thu Component khi triển khai Tuần 2

1. **Độ tương phản & Bàn phím (`NFR11`):** Tỷ lệ tương phản văn bản tối thiểu `4.5:1`; mọi nút, tab chủ đề, ô nhập liệu đều thao tác được bằng phím `Tab` / `Enter` và có trạng thái `:focus-visible` rõ ràng.
2. **Kiểm thử trạng thái biên (`NFR04`, `NFR08`):** Mọi component hiển thị số liệu đều phải có test Vitest cho 3 trường hợp: dữ liệu bình thường (`sv02`), giá trị `null` (*"Chưa có dữ liệu"* – `sv04`), và điểm `0.0` (*"0%"*).
3. **Tính giải thích (`NFR05`):** `RecommendationCard` không bao giờ chỉ hiện tên chủ đề mà phải luôn hiển thị ít nhất 1 `ReasonChip` cùng số liệu bằng chứng từ `metrics`.
4. **Không mở rộng ngoài MVP:** Không thêm nút chấp nhận/bỏ qua/hoàn thành gợi ý (`FR11`), bộ lọc môn học (`FR10`) hay form ghi phiên học (`FR09`) vào bộ component tuần 2.
