# Hướng dẫn Chuẩn bị Môi trường Demo & Kiểm thử Khả năng Sử dụng (Usability Test)

> Công việc **W5-A6** · Người thực hiện: Thành viên 1 (UI/UX + Frontend)
> Liên kết: [`usability-test-plan.md`](./usability-test-plan.md) · [`sus-questionnaire.md`](./sus-questionnaire.md) · [`seed-data-design.md`](../03-api/seed-data-design.md) · [`screenshots/README.md`](../04-design/screenshots/README.md)

---

## 1. Yêu cầu hệ thống & Khởi chạy môi trường

### 1.1 Yêu cầu tối thiểu (`NFR09`)
- **Hệ điều hành**: Windows 10/11, macOS hoặc Linux.
- **Công cụ nền**: Python `3.12` (hoặc `3.11`) và Node.js LTS (`24.14.1` theo `frontend/.nvmrc`).
- **Trình duyệt dùng để demo & kiểm thử**: Google Chrome hoặc Microsoft Edge bản mới nhất.
- **Độ phân giải màn hình**: Tối thiểu `1366×768` (khuyến nghị `1440×900` hoặc `1920×1080` khi chụp ảnh báo cáo).

### 1.2 Cài đặt lần đầu trên máy sạch
- **Git Bash / macOS / Linux** (chạy từ thư mục gốc `studylens/`):
  ```bash
  ./scripts/setup.sh
  ```
- **Windows PowerShell** (chạy từng bước từ thư mục gốc `studylens/`):
  ```powershell
  # 1. Thiết lập Backend & SQLite
  Push-Location backend
  python -m venv .venv
  .venv\Scripts\python.exe -m pip install -r requirements-dev.txt
  if (!(Test-Path .env)) { Copy-Item .env.example .env }
  .venv\Scripts\python.exe -m alembic upgrade head
  .venv\Scripts\python.exe -m app.seed.seed_data --reset
  Pop-Location

  # 2. Thiết lập Frontend
  Push-Location frontend
  npm ci
  if (!(Test-Path .env)) { Copy-Item .env.example .env }
  Pop-Location
  ```

### 1.3 Khởi chạy ứng dụng (Backend + Frontend)
- **Git Bash / macOS / Linux**:
  ```bash
  ./scripts/run-dev.sh
  ```
- **Windows PowerShell** (mở 2 cửa sổ terminal song song):
  ```powershell
  # Terminal 1 – Backend API (http://127.0.0.1:8000)
  Push-Location backend
  .venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
  ```
  ```powershell
  # Terminal 2 – Frontend UI (http://127.0.0.1:5173)
  Push-Location frontend
  npm run dev -- --host 127.0.0.1 --port 5173
  ```

> **Kiểm tra nhanh trước khi demo**:
> 1. Mở `http://127.0.0.1:8000/health` → phải trả về `{"status": "ok", ...}` (HTTP `200`).
> 2. Mở `http://127.0.0.1:5173/login` → hiển thị màn hình **Đăng nhập StudyLens** kèm thông báo dữ liệu thử nghiệm (`NFR07`).
> 3. **Lưu ý cổng Frontend**: Backend cấu hình CORS mặc định cho `http://127.0.0.1:5173` và `http://localhost:5173`. Đảm bảo không có tiến trình Vite cũ chiếm cổng `5173` khiến Vite tự nhảy sang `5174`.

---

## 2. Danh sách 5 tài khoản mô phỏng (`is_synthetic = 1`)

Toàn bộ dữ liệu trong bản demo là **dữ liệu mô phỏng (dữ liệu thử nghiệm)** của môn học `DEMO101 – Cấu trúc dữ liệu và giải thuật` (6 tuần, 6 chủ đề, 18 bài đánh giá; tuần hiện tại luôn là **Tuần 5/6** với đúng 1 bài ở tuần 6 ở trạng thái `Chưa giao`).

- **Mật khẩu chung cho cả 5 tài khoản**: `Demo@123`

| Tài khoản | Họ tên hiển thị | Đặc điểm hồ sơ | Mục đích sử dụng khi Demo / Usability Test |
|---|---|---|---|
| **`sv02`** *(Chính)* | Sinh viên 02 (mô phỏng) | Tiến độ `15/17`, điểm TB `65%`, xu hướng **Giảm (`-15` điểm %)**; có đủ 3 nhóm Mạnh (`91,7%`, `80%`), Trung bình (`63,3%`, `65%`), Yếu (`45%`, `25%`); có **3 gợi ý ôn tập** kèm đủ 3 loại lý do. | **Tài khoản chính cho mọi phiên Usability Test (`T1`–`T5`)** và bộ ảnh chụp báo cáo chính. |
| `sv01` | Sinh viên 01 (mô phỏng) | Tiến độ `17/17`, xu hướng **Tăng (`+9,5` điểm %)**; có 1 bài làm lại nhiều lần (`50% → 70%`). | Demo xu hướng **Tăng** và quy tắc chỉ tính **lần làm gần nhất** trong lịch sử làm bài. |
| `sv03` | Sinh viên 03 (mô phỏng) | Tiến độ `17/17`, xu hướng **Ổn định (`+1,2` điểm %)**; mọi chủ đề đều đạt **Mạnh (`≥ 75%`)**. | Demo trạng thái **không có chủ đề nào cần ôn tập** (`empty_reason = no_topic_needs_review`). |
| `sv04` | Sinh viên 04 (mô phỏng) | Tiến độ `9/17`, bắt đầu muộn từ tuần 3; có chủ đề **Chưa có dữ liệu (`null`)** và **Chưa đủ dữ liệu (`< 2` bài)**. | Demo phân biệt `null` khác với điểm `0%` (`NFR08`) và trạng thái `insufficient_data`. |
| `sv05` | Sinh viên 05 (mô phỏng) | Tiến độ `17/17`, xu hướng **Ổn định**; nhiều chủ đề chạm đúng ngưỡng phân loại `75%` và `50%`. | Demo độ chính xác toán học tại **điểm biên** (`NFR03`). |

---

## 3. Quy trình Reset Dữ liệu Giữa Các Lượt Usability Test

Trong nhiệm vụ **T5 (`FR08`)**, mỗi người tham gia sẽ nhập thêm 1 kết quả mới (`Cây nhị phân – Quiz: 12/20 điểm, sai 8 câu`) cho tài khoản `sv02`. Do đó, **bắt buộc phải reset dữ liệu trước mỗi phiên mới** để mọi người tham gia (`P01`–`P08`) bắt đầu từ cùng một trạng thái giống hệt nhau.

### Checklist 5 bước chuẩn bị giữa các lượt (mất ~1 phút)
1. **Đặt lại dữ liệu SQLite về trạng thái chuẩn**:
   ```powershell
   Push-Location backend
   .venv\Scripts\python.exe -m app.seed.seed_data --reset
   Pop-Location
   ```
   *(Lệnh `--reset` chỉ xóa dữ liệu mô phỏng `is_synthetic = 1` và môn `DEMO101`, sau đó sinh lại đúng 18 bài, 77 lần làm bài và 73 phiên học với seed xác định.)*
2. **Xác nhận Backend đang hoạt động**: mở nhanh `http://127.0.0.1:8000/health` kiểm tra HTTP `200`.
3. **Đóng toàn bộ cửa sổ trình duyệt của lượt trước** và mở một **cửa sổ ẩn danh mới** (*Incognito* trên Chrome / *InPrivate* trên Edge) để đảm bảo không còn `localStorage`, cache hay lịch sử duyệt web của người trước.
4. **Mở sẵn trang đăng nhập**: `http://127.0.0.1:5173/login` ở chế độ toàn màn hình hoặc cửa sổ kích thước `≥ 1366×768`.
5. **Chuẩn bị bộ phiếu cho người tham gia**:
   - Thông báo thu thập dữ liệu & xác nhận tự nguyện (`NFR07` – [`usability-test-plan.md`](./usability-test-plan.md) mục 7).
   - Phiếu quan sát cho người ghi chép ([`usability-test-plan.md`](./usability-test-plan.md) mục 6.2).
   - Bảng câu hỏi SUS ([`sus-questionnaire.md`](./sus-questionnaire.md)).

---

## 4. Bộ ảnh chụp 5 màn hình cho báo cáo cuối kỳ

Tất cả ảnh chụp giao diện thực tế (High-Fidelity Screenshots) được lưu tập trung tại thư mục [`docs/04-design/screenshots/`](../04-design/screenshots/README.md) để chèn trực tiếp vào chương Thiết kế & Triển khai của báo cáo cuối kỳ.

### Quy chuẩn chụp ảnh
- **Trạng thái dữ liệu**: Chạy `python -m app.seed.seed_data --reset` ngay trước khi chụp.
- **Tài khoản chụp chính**: `sv02` / `Demo@123`.
- **Khung hình**: Trình duyệt Chrome/Edge desktop ở độ phân giải **`1440×900`**, zoom `100%`, ẩn thanh bookmarks.

| STT | Tên file đích (`docs/04-design/screenshots/`) | Đường dẫn URL | Nội dung bắt buộc hiển thị trong ảnh |
|---|---|---|---|
| 1 | `01-login.png` | `/login` | Tiêu đề *Đăng nhập StudyLens*, form tên đăng nhập & mật khẩu, nhãn *Dữ liệu thử nghiệm*, không có lỗi. |
| 2 | `02-dashboard.png` | `/` | Header + 1 nhãn *Dữ liệu thử nghiệm*, 4 thẻ KPI (`65%`, `15 / 17 bài`, `Giảm -15 điểm %`, `Thời gian học`), biểu đồ cột 6 chủ đề, khối Điểm mạnh/Điểm yếu và thẻ gợi ý #1 (*Đồ thị*). |
| 3 | `03-topic-detail.png` | `/topics/4` | Tiêu đề *Chi tiết chủ đề: Cây nhị phân*, thanh chuyển 6 chủ đề, thẻ tóm tắt (`45%`, `Yếu`), bảng danh sách bài & lịch sử làm bài (`Đã làm`, `Chưa làm`), và biểu mẫu *Cập nhật kết quả bài làm mới*. |
| 4 | `04-weekly-progress.png` | `/progress/weekly` | Thẻ tóm tắt xu hướng (`Giảm -15 điểm %` giữa tuần 4 và tuần 5), biểu đồ đường 6 tuần (tuần 6 ngắt quãng `null`, không vẽ xuống `0%`), và bảng tiến bộ 6 tuần kèm ký hiệu trạng thái `✓` / `●` / `◌`. |
| 5 | `05-recommendations.png` | `/recommendations` | Banner quy tắc gợi ý có thể mở rộng ví dụ, danh sách **3 thẻ gợi ý** theo thứ tự ưu tiên (#1 *Đồ thị*, #2 *Cây nhị phân*, #3 *Ngăn xếp và hàng đợi*) kèm chip lý do, đoạn giải thích `reason_text` và các số liệu bằng chứng (`25%`, `15/20 câu`, `-10 điểm %`). |

---

## 5. Xử lý nhanh các sự cố thường gặp khi Demo

| Hiện tượng | Nguyên nhân thường gặp | Cách khắc phục nhanh |
|---|---|---|
| Đăng nhập báo lỗi mạng / không kết nối được máy chủ | Backend `:8000` chưa chạy hoặc Vite bị nhảy sang cổng `5174` (khác CORS `5173`). | Kiểm tra `http://127.0.0.1:8000/health`; tắt tiến trình Vite cũ rồi chạy lại đúng cổng `5173`. |
| Dữ liệu của `sv02` đã bị thay đổi từ lượt test trước | Chưa reset DB sau nhiệm vụ T5. | Chạy `backend/.venv/Scripts/python.exe -m app.seed.seed_data --reset` và tải lại trang. |
| Mở `/login` nhưng tự động chuyển vào Dashboard | Phiên đăng nhập trước vẫn còn token trong `localStorage`. | Bấm nút **Đăng xuất** ở góc dưới thanh bên trái, hoặc mở cửa sổ ẩn danh mới. |
| Muốn chạy thử giao diện Frontend độc lập không cần Backend | Chế độ mock đang tắt mặc định (`VITE_USE_MOCKS=false`). | Đặt `VITE_USE_MOCKS=true` trong `frontend/.env` rồi khởi động lại Vite (chỉ dùng để xem nhanh UI, không dùng cho Usability Test). |
