# Chương 3 (Bản nháp): Giải pháp Thiết kế & Giao diện Người dùng – StudyLens

> **Công việc:** `W5-A7` (Thành viên 1 – UI/UX + Frontend)
> **Trạng thái:** Bản nháp hoàn chỉnh trước mốc đóng băng `M4` (sẵn sàng ghép vào báo cáo cuối kỳ sau khi chốt dàn ý ở `W5-G3` và chèn bộ 5 ảnh chụp thực tế tại `docs/04-design/screenshots/`).
> **Tài liệu tham chiếu gốc:** [`personas.md`](../02-research/personas.md) · [`figma-link.md`](../04-design/figma-link.md) · [`component-list.md`](../04-design/component-list.md) · [`design-tokens.md`](../04-design/design-tokens.md) · [`nfr04-nfr11-audit.md`](../05-testing/nfr04-nfr11-audit.md) · [`mvp-scope.md`](../01-requirements/mvp-scope.md)

---

## 3.1. Giải pháp thiết kế tổng thể

### 3.1.1. Định hướng thiết kế lấy người dùng làm trung tâm
Từ kết quả nghiên cứu nhu cầu sinh viên trong giai đoạn khởi động ([`personas.md`](../02-research/personas.md)), StudyLens được thiết kế để giải quyết khoảng trống phổ biến của các hệ thống quản lý học tập hiện nay: **sinh viên thấy điểm số rời rạc nhưng không biết chủ đề nào cần ưu tiên ôn trước và vì sao**. Do đó, giải pháp thiết kế tập trung vào ba trụ cột trải nghiệm:

1. **Tổng hợp trực quan tại một nơi duy nhất (`N2`, `N3`):** Gom điểm số, tiến độ làm bài, xu hướng theo tuần và phân loại Mạnh/Trung bình/Yếu theo từng chủ đề vào một không gian làm việc thống nhất trên trình duyệt máy tính (`NFR09`).
2. **Gợi ý ôn tập có giải thích kiểm chứng được (`N4` – `FR05`, `FR06`, `NFR05`):** Không dừng ở việc xếp hạng chủ đề yếu, giao diện trình bày tường minh *quy tắc kích hoạt*, *nhóm lý do* và *số liệu bằng chứng thực tế* ngay trên từng thẻ gợi ý để sinh viên tự đối chiếu và tin tưởng làm theo.
3. **Vòng phản hồi khép kín và minh bạch (`N5`, `N6` – `FR08`, `NFR07`, `NFR08`):** Cho phép sinh viên nhập kết quả bài làm mới và quan sát toàn bộ Dashboard, biểu đồ, xu hướng và gợi ý ôn tập tự động cập nhật ngay lập tức; đồng thời luôn phân biệt rõ dữ liệu thiếu (`null`) với điểm `0%` và gắn nhãn `"Dữ liệu thử nghiệm"` nhất quán.

### 3.1.2. Ánh xạ từ Persona & Nhu cầu người dùng sang Thiết kế
Thiết kế giao diện phục vụ trực tiếp **2 hồ sơ người dùng đại diện (Personas)** và **6 nhu cầu cốt lõi (`N1`–`N6`)**:

| Persona | Đặc trưng & Mục tiêu chính | Nhu cầu (`N1`–`N6`) | Giải pháp giao diện tương ứng |
|---|---|---|---|
| **Nguyễn Minh Khang** *(Persona chính – ánh xạ `sv02`)* | Sinh viên năm 2 CNTT, học lệch chủ đề, kết quả tuần 4–5 giảm sút; cần trong `< 1 phút` biết chủ đề yếu nhất, lý do ưu tiên ôn tập và cập nhật kết quả sau khi làm thêm bài. | `N1`, `N2`, `N3`, `N4`, `N6` | 4 thẻ KPI + biểu đồ cột 6 chủ đề + khối Điểm mạnh/Điểm yếu + thẻ Gợi ý #1 ngay trên Dashboard; trang Gợi ý ôn tập hiển thị đủ 3 lý do kèm số liệu; biểu mẫu nhập kết quả tích hợp ngay trang Chi tiết chủ đề. |
| **Trần Thảo Vy** *(Persona phụ – ánh xạ `sv04` + `sv01`)* | Tham gia muộn từ tuần 3, có chủ đề chưa làm bài nào hoặc chưa đủ 2 bài; sợ bị chấm oan `0%` và cần theo dõi xu hướng tiến bộ sau khi làm lại bài. | `N1`, `N3`, `N5`, `N6` | Nhãn tách biệt *Chưa có dữ liệu* (`null`) / *Chưa đủ dữ liệu* (`< 2` bài) / *Chưa giao*; bảng lịch sử ghi rõ nhiều lần làm bài và đánh dấu `● Lần gần nhất`; biểu đồ đường ngắt quãng tại tuần `null`. |

### 3.1.3. Kiểm soát phạm vi MVP trong thiết kế
Để đảm bảo chất lượng cốt lõi và độ ổn định trước mốc đóng băng `M4`, thiết kế bám sát phạm vi MVP đã chốt tại [`mvp-scope.md`](../01-requirements/mvp-scope.md):
- **Giữ đầy đủ luồng bắt buộc:** `FR01`–`FR08` và `FR12` (Đăng nhập, Dashboard, Chi tiết chủ đề & lịch sử, Phân tích mạnh/yếu, Gợi ý ôn tập có giải thích, Tiến bộ theo tuần, Nhập kết quả mới, Đăng xuất an toàn).
- **Hoãn có chủ đích ngoài MVP:** Không đưa giao diện nhập thời gian học thủ công (`FR09` — chỉ hiển thị từ dữ liệu mô phỏng có nhãn *"Dữ liệu thử nghiệm"*), bộ lọc nhiều môn/nhiều học kỳ (`FR10` — cố định môn `DEMO101`) và nút chấp nhận/bỏ qua gợi ý (`FR11` — thay bằng phần giải thích quy tắc và ví dụ minh họa trực quan trên màn hình Gợi ý).

---

## 3.2. Kiến trúc thông tin & Luồng tương tác người dùng (User Flow)

### 3.2.1. Cấu trúc điều hướng (Information Architecture)
Ứng dụng được tổ chức theo mô hình **bố cục 2 cột cố định trên desktop**:
- **Thanh điều hướng trái (`240px`):** Luôn hiển thị tên ứng dụng, mã môn học (`DEMO101 – CTDL & Giải thuật`), 4 mục điều hướng phẳng (1 cấp, không menu lồng nhau) gồm **Dashboard tổng quan**, **Chi tiết chủ đề**, **Tiến bộ theo tuần**, **Gợi ý ôn tập**, cùng thẻ thông tin tài khoản và nút **Đăng xuất** ở đáy thanh bên.
- **Vùng nội dung chính (tối đa `1200px`):** Bắt đầu bằng `PageHeader` thống nhất (tiêu đề `<h1>`, phụ đề ngữ cảnh, nhãn *"Dữ liệu thử nghiệm"* và nút hành động chính), tiếp theo là nội dung nghiệp vụ của từng trang.

Thiết kế điều hướng phẳng 4 mục giúp giảm tải nhận thức, đảm bảo mọi chức năng cốt lõi chỉ cách nhau **tối đa 1 lần nhấp chuột** từ bất kỳ màn hình nào sau đăng nhập.

### 3.2.2. Sơ đồ luồng tương tác người dùng (User Flow)

```mermaid
flowchart LR
    A["/login<br/>Đăng nhập (FR01)"] -->|"Xác thực JWT thành công"| B["/<br/>Dashboard tổng quan (FR02, FR04)"]
    A -->|"Sai tài khoản/mật khẩu (401)"| A

    B -->|"Nhấp chủ đề / + Nhập kết quả mới"| C["/topics/:id<br/>Chi tiết chủ đề (FR03, FR08)"]
    B -->|"Menu Tiến bộ theo tuần"| D["/progress/weekly<br/>Tiến bộ theo tuần (FR07)"]
    B -->|"Xem tất cả gợi ý / Menu"| E["/recommendations<br/>Gợi ý ôn tập (FR05, FR06)"]

    E -->|"Nhấp mở chi tiết chủ đề cần ôn"| C
    C -->|"Nộp kết quả mới POST /results (201)"| F["Tự động làm mới cache<br/>Dashboard · Chủ đề · Tuần · Gợi ý"]
    F --> B
    F --> C
    F --> E

    B -->|"Đăng xuất (FR12)"| G["Thu hồi JWT + Xóa cache<br/>Quay về /login (chặn nút Back)"]
    C -->|"Đăng xuất"| G
    D -->|"Đăng xuất"| G
    E -->|"Đăng xuất"| G
```

### 3.2.3. Luồng bảo vệ phiên & cập nhật dữ liệu khép kín
- **Bảo vệ tuyến đường (`ProtectedRoute`):** Mọi truy cập trực tiếp vào `/`, `/topics`, `/progress/weekly`, `/recommendations` khi chưa có phiên JWT hợp lệ đều tự động chuyển về `/login`. Khi bấm **Đăng xuất**, hệ thống xóa token cục bộ, gọi `POST /auth/logout` thu hồi `jti` trên Backend và gọi `queryClient.clear()` để xóa toàn bộ dữ liệu đệm, đảm bảo bấm nút *Back* của trình duyệt không xem lại được kết quả cũ (`FR12`, `NFR06`).
- **Phản hồi tức thời sau nhập kết quả (`FR08`):** Khi sinh viên lưu kết quả bài làm mới thành công (`HTTP 201`) trên trang *Chi tiết chủ đề*, hook `useCreateResult` tự động vô hiệu hóa đồng bộ 6 nhóm truy vấn TanStack Query (`dashboardSummary`, `topics`, `topicResults`, `strengthsWeaknesses`, `weeklyProgress`, `recommendations`), giúp số liệu trên toàn ứng dụng luôn nhất quán tuyệt đối.

---

## 3.3. Thiết kế Wireframe & Hệ thống 5 màn hình

### 3.3.1. Bản vẽ Wireframe Low-Fi trên Figma
Trước khi lập trình Frontend, nhóm xây dựng đầy đủ 5 khung màn hình Low-Fi ở kích thước desktop chuẩn `1440 × 900` trên Figma ([`StudyLens – Wireframes (W1-A2)`](https://www.figma.com/design/IhxjfOpLpe6DxAidbEmyVb)) sử dụng dữ liệu minh họa nhất quán của tài khoản `sv02` (Tuần 5/6) để đánh giá bố cục, phân cấp thông tin và khả năng đọc không cần màu sắc ngay từ Tuần 1.

| STT | Màn hình (Frame Figma) | Đường dẫn | Yêu cầu đáp ứng | Mục tiêu thiết kế & Thành phần chính | Ảnh minh họa báo cáo |
|---|---|---|---|---|---|
| 1 | `01 - Dang nhap` | `/login` | `FR01`, `NFR06`, `NFR07` | Thẻ đăng nhập căn giữa, nhãn *Dữ liệu thử nghiệm*, 2 ô nhập có nhãn rõ ràng, báo lỗi `401` thống nhất không lộ nguyên nhân sai user hay sai mật khẩu. | `screenshots/01-login.png` |
| 2 | `02 - Dashboard` | `/` | `FR02`, `FR04`, `FR05`, `FR12` | Hàng 4 thẻ KPI (Điểm TB, Tiến độ, Xu hướng tuần, Thời gian học); phía dưới chia 2 cột: biểu đồ cột 6 chủ đề bên trái, khối *Điểm mạnh / Điểm yếu* và thẻ *Gợi ý ưu tiên #1* bên phải. | `screenshots/02-dashboard.png` |
| 3 | `03 - Chi tiet chu de` | `/topics/:id` | `FR03`, `FR04`, `FR08`, `NFR08` | Thanh tab chuyển nhanh 6 chủ đề; thẻ tóm tắt chỉ số chủ đề; lưới 2 cột gồm *Bảng danh sách bài & lịch sử các lần làm* (đánh dấu `● Lần gần nhất`) và *Biểu mẫu cập nhật kết quả bài làm mới*. | `screenshots/03-topic-detail.png` |
| 4 | `04 - Tien bo theo tuan` | `/progress/weekly` | `FR07`, `NFR04`, `NFR11` | Thẻ tóm tắt xu hướng giữa 2 tuần gần nhất có dữ liệu; biểu đồ đường 6 tuần kèm đường tham chiếu ngưỡng `75%`/`50%` (ngắt quãng ở tuần `null`); bảng số liệu 6 tuần đối chiếu kèm trạng thái `✓`/`●`/`◌`. | `screenshots/04-weekly-progress.png` |
| 5 | `05 - Goi y on tap` | `/recommendations` | `FR05`, `FR06`, `NFR05` | Banner tóm tắt quy tắc gợi ý (có hộp mở rộng ví dụ minh họa); danh sách tối đa 5 thẻ gợi ý xếp theo hạng `#1..#N`, hiển thị điểm ưu tiên, chip lý do kích hoạt, câu giải thích trích dẫn và 3 chỉ số bằng chứng đối chiếu. | `screenshots/05-recommendations.png` |

*(Ghi chú biên tập báo cáo: Chèn trực tiếp 5 ảnh chụp màn hình thực tế từ thư mục [`docs/04-design/screenshots/`](../04-design/screenshots/README.md) tương ứng với từng mục con khi xuất bản PDF/Word.)*

---

## 3.4. Hệ thống Design Tokens & Các quyết định thiết kế giao diện

Toàn bộ giao diện được chuẩn hóa bằng **CSS Custom Properties** ([`design-tokens.md`](../04-design/design-tokens.md), `frontend/src/styles/tokens.css`) và **CSS Modules**, không phụ thuộc framework UI bên ngoài. Dưới đây là **6 quyết định thiết kế trọng tâm** cùng căn cứ HCI:

### Quyết định 1: Trình bày Gợi ý có giải thích theo cấu trúc 3 tầng bằng chứng (`FR05`, `FR06`, `NFR05`)
- **Vấn đề:** Nếu chỉ hiển thị "Nên ôn Đồ thị", sinh viên không hiểu vì sao *Đồ thị* đứng trên *Cây nhị phân* hoặc *Ngăn xếp và hàng đợi*, dẫn đến thiếu tin tưởng vào hệ thống.
- **Giải pháp:** Mỗi `RecommendationCard` được cấu trúc theo 3 tầng từ khái quát đến chi tiết:
  1. **Tầng ưu tiên:** Thứ hạng (`#1`), tên chủ đề, điểm ưu tiên (`66,7 điểm`) và nhãn phân loại (`! Yếu`).
  2. **Tầng lý do:** Các `ReasonChip` ngắn gọn gắn mã ký hiệu (`! Điểm trung bình thấp`, `× Tỷ lệ câu sai cao`, `↓ Xu hướng giảm`) kèm đoạn trích dẫn `reason_text` đầy đủ bằng tiếng Việt.
  3. **Tầng bằng chứng đối chiếu:** Khối 3 số liệu thực tế (*Điểm trung bình `25%`*, *Số câu sai `15/20 câu (75%)`*, *Xu hướng gần nhất `-10 điểm % (30% → 20%)`*) khớp tuyệt đối với câu giải thích và nút mở thẳng trang chi tiết chủ đề để kiểm tra lại từng bài làm.
  4. Bổ sung `RecommendationRuleBanner` có phần `<details>` mở rộng ví dụ minh họa quy tắc 3 điều kiện để người dùng mới hiểu cơ chế xếp hạng mà không làm rối màn hình mặc định.

### Quyết định 2: Thiết kế khả năng tiếp cận "Không chỉ dựa vào màu sắc" (`NFR11`)
- **Vấn đề:** Người dùng khiếm khuyết thị giác màu hoặc xem trên màn hình độ sáng thấp khó phân biệt trạng thái nếu chỉ dùng chấm màu xanh/vàng/đỏ.
- **Giải pháp:**
  - **Mã hóa kép (Dual Coding):** Mọi trạng thái phân loại (`✓ Mạnh`, `~ Trung bình`, `! Yếu`, `◌ Chưa đủ dữ liệu`, `— Chưa có dữ liệu`), xu hướng (`↑ Tăng`, `↓ Giảm`, `→ Ổn định`) và trạng thái tuần (`✓ Đã qua`, `● Tuần này`, `◌ Sắp tới`) đều kết hợp **màu nền + viền + ký hiệu hình học + chữ tiếng Việt**.
  - **Độ tương phản vượt chuẩn WCAG AA:** Toàn bộ cặp chữ–nền trong `tokens.css` đạt từ **`6.4 : 1` đến `17.7 : 1`** (vượt xa ngưỡng tối thiểu `4.5 : 1` cho chữ thường).
  - **Hỗ trợ biểu đồ và bàn phím:** Biểu đồ Recharts có `role="img"`, `aria-label`, `<Legend />`, đường tham chiếu ngưỡng `75%`/`50%` và bảng/danh sách số liệu đối chiếu ngay bên cạnh; hỗ trợ skip link *Chuyển tới nội dung chính*, vòng `:focus-visible` rõ nét và tôn trọng `prefers-reduced-motion`.

### Quyết định 3: Phân biệt tuyệt đối dữ liệu thiếu (`null`) với điểm `0%` (`NFR04`, `NFR08`)
- **Vấn đề:** Hiển thị `0%` cho bài chưa giao hoặc tuần sắp tới làm sai lệch nhận thức tiến độ và gây tâm lý tiêu cực cho sinh viên (như Persona Trần Thảo Vy).
- **Giải pháp:**
  - Tập trung hóa định dạng số tại `frontend/src/utils/format.ts`: `null` luôn hiển thị `"Chưa có dữ liệu"` hoặc `—`, còn giá trị số `0` hiển thị tường minh `"0%"`.
  - Biểu đồ đường tiến bộ tuần sử dụng `connectNulls={false}` để ngắt đường tại tuần chưa có dữ liệu (ví dụ Tuần 6) thay vì kéo đường xuống trục `0%`.
  - Bài chưa giao (`not_assigned`) trong bảng lịch sử hiển thị nhãn `— Chưa giao` và bị vô hiệu hóa ngay trong dropdown của biểu mẫu nhập kết quả (`ResultEntryForm`) nhằm phòng ngừa lỗi nhập liệu (*Error Prevention* theo Nielsen).

### Quyết định 4: Minh bạch dữ liệu thử nghiệm nhất quán trên mọi màn hình (`NFR07`)
- **Giải pháp:** Thành phần `DataSourceTag` (`ⓘ Dữ liệu thử nghiệm`) được tích hợp trực tiếp vào `PageHeader` ở tất cả 4 trang sau đăng nhập (khi `user.is_synthetic === true`), thanh bên trái và trang Đăng nhập, đồng thời gỡ bỏ nhãn trùng lặp trên thẻ KPI *Thời gian học* để tránh gây nhiễu thị giác.

### Quyết định 5: Kiến trúc thành phần mô-đun & Xử lý đồng nhất trạng thái UI (`NFR08`, `NFR10`)
- **Giải pháp:** Chia giao diện thành **5 nhóm thư mục rõ trách nhiệm** (`layout`, `common`, `dashboard`, `charts`, `recommendation` — xem [`component-list.md`](../04-design/component-list.md)). Mọi khung dữ liệu bất đồng bộ đều đi qua `QueryStateBoundary`, đảm bảo 4 trạng thái (*Loading Skeleton*, *Lỗi mạng kèm nút Thử lại có chống bấm lặp*, *Trạng thái rỗng có hướng dẫn*, *Dữ liệu thành công*) được xử lý đồng nhất trên toàn ứng dụng.

### Quyết định 6: Tinh chỉnh giao diện qua rà soát thực tế trước đóng băng (`W5-A4`, `W5-A5`)
Qua hai lượt rà soát khả năng tiếp cận (`A4-01` đến `A4-08`) và rà soát ngôn ngữ đối chiếu kịch bản Usability Test (`A5-01` đến `A5-04`, chi tiết tại [`nfr04-nfr11-audit.md`](../05-testing/nfr04-nfr11-audit.md)), giao diện đã được tinh chỉnh nhiều chi tiết trực tiếp cải thiện tính dễ dùng (`NFR04`):
- Thay tiêu đề kỹ thuật `Chi tiết chủ đề #4` thành tên chủ đề tự nhiên (*Chi tiết chủ đề: Cây nhị phân*).
- Loại bỏ hoàn toàn mã nội bộ (`FR08`, `attempt_no`) khỏi giao diện người dùng cuối, thay bằng ngôn ngữ sinh viên dễ hiểu (*Cập nhật kết quả bài làm mới*, *lần làm sau cùng*).
- Gắn chú thích `· Chưa làm` ngay trong danh sách chọn bài của biểu mẫu nhập kết quả để hỗ trợ thao tác nhanh ở nhiệm vụ `T5`.
- Bổ sung đường viền phân tách rõ giữa thanh bên trái và vùng nội dung chính, tối ưu khoảng cách theo bội số `4px` cho các độ phân giải desktop phổ biến (`1280×720`, `1366×768`, `1440×900`, `1920×1080`).
