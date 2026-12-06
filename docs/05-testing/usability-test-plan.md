# Kế hoạch Kiểm thử Khả năng Sử dụng (Usability Test Plan) – StudyLens

> Công việc W3-C5, W4-C4 & W5-C2 · **Phiên bản 2.1 (Kịch bản bản cuối sau tập luyện nội bộ — sẵn sàng cho các phiên chính thức sau mốc đóng băng M4)**
> Liên kết yêu cầu: `FR01`–`FR08`, `FR12`, `NFR04`, `NFR05`, `NFR07`, `NFR09`, `NFR11`
> Tài liệu đi kèm: [`sus-questionnaire.md`](./sus-questionnaire.md) · [`technical-test-report.md`](./technical-test-report.md) · [`usability-results.xlsx`](./usability-results.xlsx) · [`consent-form-nfr07.md`](./usability-sessions/consent-form-nfr07.md) · [`observation-sheet-template.md`](./usability-sessions/observation-sheet-template.md)

---

## 1. Mục tiêu kiểm thử

Đánh giá mức độ dễ dùng, rõ ràng và đáng tin cậy của giao diện web **StudyLens** trên người dùng thật (sinh viên) trước khi đóng gói báo cáo cuối kỳ:

1. **Hiệu quả thực hiện tác vụ (`NFR04`)**: Sinh viên có thể tự tìm ra chủ đề yếu nhất, so sánh tiến bộ giữa các tuần, chọn nội dung cần ôn tập và cập nhật kết quả mới mà không cần hướng dẫn trước.
2. **Tính giải thích được (`FR05`, `FR06`, `NFR05`)**: Sinh viên hiểu rõ *vì sao* hệ thống gợi ý ôn một chủ đề và đối chiếu được con số bằng chứng ngay trên màn hình.
3. **Khả năng tiếp cận & phân biệt trạng thái (`NFR11`)**: Nhãn Mạnh/Trung bình/Yếu và tuần chưa có dữ liệu (`null` khác với điểm `0`) dễ phân biệt bằng cả chữ và biểu tượng, không chỉ dựa vào màu sắc.
4. **Minh bạch dữ liệu thử nghiệm (`NFR07`)**: Người tham gia nhận biết rõ đang dùng dữ liệu mô phỏng và hiểu phạm vi thu thập dữ liệu đánh giá.

---

## 2. Đối tượng & Kế hoạch tuyển người tham gia

- **Số lượng**: **5–8 sinh viên tự nguyện** (theo khuyến nghị Nielsen: 5 người phát hiện ~85% lỗi khả năng sử dụng chính; dự phòng 1–3 người tránh vắng mặt).
- **Tiêu chí tuyển chọn**:
  - Là sinh viên đại học (ưu tiên từng học hoặc đang học môn lập trình / Cấu trúc dữ liệu và giải thuật).
  - Chưa từng tham gia phát triển hoặc xem mã nguồn StudyLens.
  - Quen sử dụng trình duyệt web máy tính (Chrome hoặc Edge, đáp ứng `NFR09`).
- **Quy ước ẩn danh**: Mỗi người tham gia được gán mã `P01`–`P08`. Không lưu họ tên thật, MSSV hoặc email trong bảng kết quả phân tích.
- **Lịch trình dự kiến**:
  - **Tuần 3–4**: Mời 5–8 bạn sinh viên tự nguyện, chốt lịch thử nghiệm cá nhân (mỗi phiên 20–25 phút).
  - **Tuần 5**: Chạy thử nghiệm nháp (pilot) trên 1 người để chỉnh câu chữ nhiệm vụ nếu cần.
  - **Tuần 6**: Thực hiện kiểm thử chính thức với 5–8 người, tổng hợp điểm SUS và lỗi giao diện vào `docs/05-testing/technical-test-report.md` (Mốc M5).

---

## 3. Môi trường & Kịch bản dữ liệu

- **Thiết bị**: Máy tính xách tay/để bàn, độ phân giải tối thiểu `1366×768`, trình duyệt Chrome hoặc Edge bản mới nhất.
- **Tài khoản mô phỏng dùng cho kiểm thử**: `sv02` / `Demo@123` (`is_synthetic = true`, có đủ cả 3 nhóm Mạnh / Trung bình / Yếu, xu hướng giảm rõ rệt ở tuần 4–5 và 3 gợi ý ôn tập kèm đủ 3 loại lý do).
- **Trạng thái trước mỗi phiên**: Chạy một lệnh để đưa dữ liệu của `sv02` về trạng thái ban đầu giống nhau cho mọi người tham gia (chạy được ngay cả khi máy chủ Backend đang bật):
  - Windows PowerShell: `.\scripts\reset-db.ps1` (thêm `-Fresh` sau khi dừng server nếu muốn xóa hẳn file SQLite và chạy lại migration từ đầu).
  - Linux / macOS / Git Bash: `./scripts/reset-db.sh` (thêm `--fresh` để xóa hẳn file SQLite và chạy lại migration từ đầu).
- **Vai trò điều phối**:
  - 1 người điều phối (Moderator): đọc hướng dẫn, giao từng nhiệm vụ, nhắc người dùng nói suy nghĩ thành tiếng (*think-aloud*), không gợi ý nút bấm.
  - 1 người ghi chép (Observer): bấm giờ, ghi lại thao tác sai/lúng túng và nhận xét vào Phiếu quan sát (Mục 6).

---

## 4. Quy trình một phiên kiểm thử (20–25 phút)

| Giai đoạn | Thời lượng | Nội dung |
|---|---|---|
| 1. Giới thiệu & Đồng ý tham gia | 3 phút | Giải thích mục tiêu ("kiểm thử hệ thống, không kiểm tra năng lực của bạn"), đọc và xác nhận Thông báo thu thập dữ liệu (Mục 7). |
| 2. Làm quen & Đăng nhập | 2 phút | Cung cấp tài khoản `sv02` / `Demo@123`. Người tham gia tự đăng nhập và quan sát màn hình đầu tiên. |
| 3. Thực hiện 5 nhiệm vụ mẫu | 10–12 phút | Giao lần lượt từng nhiệm vụ `T1`–`T5`, bấm giờ và ghi nhận hoàn thành/lỗi. |
| 4. Khảo sát SUS & Phỏng vấn nhanh | 5–8 phút | Người tham gia tự điền bảng 10 câu hỏi SUS ([`sus-questionnaire.md`](./sus-questionnaire.md)) và trả lời 3 câu hỏi mở ngắn. |

---

## 5. Danh sách 5 nhiệm vụ mẫu (Sample Tasks)

### T1 – Tìm chủ đề yếu nhất (`FR02`, `FR04`, `NFR11`)
- **Đề bài đọc cho người tham gia**: *"Bạn vừa đăng nhập vào StudyLens. Hãy cho biết chủ đề nào bạn đang học yếu nhất, điểm trung bình là bao nhiêu, và hệ thống dựa vào đâu để xếp chủ đề đó vào nhóm yếu?"*
- **Tiêu chí hoàn thành**: Đọc đúng chủ đề **Đồ thị** (`25%`, nhãn **Yếu**) và nêu được ngưỡng phân loại (`< 50%`).
- **Thời gian kỳ vọng**: ≤ 60 giây.

### T2 – Xem chi tiết chủ đề & lịch sử bài làm (`FR03`)
- **Đề bài**: *"Hãy mở chi tiết chủ đề **Cây nhị phân**. Cho biết bạn đã làm bao nhiêu bài, bài nào chưa làm và điểm từng bài đã làm là bao nhiêu?"*
- **Tiêu chí hoàn thành**: Mở đúng trang chi tiết chủ đề 4, đọc đúng 2/3 bài đã làm (`Bài tập 1: 50%`, `Bài tập 2: 40%`) và nhận ra `Quiz` đang ở trạng thái **Chưa làm**.
- **Thời gian kỳ vọng**: ≤ 60 giây.

### T3 – So sánh tiến bộ giữa 2 tuần (`FR07`)
- **Đề bài**: *"Hãy xem tiến bộ học tập theo tuần và so sánh kết quả giữa tuần 4 với tuần 5 (tăng hay giảm bao nhiêu điểm %). Theo bạn, vì sao tuần 6 không có điểm trên biểu đồ?"*
- **Tiêu chí hoàn thành**: Vào trang Tiến bộ theo tuần, nêu đúng tuần 4 đạt `50%`, tuần 5 đạt `35%` (giảm `15` điểm %), và hiểu đúng tuần 6 là **tuần sắp tới / chưa có dữ liệu** chứ không phải điểm `0`.
- **Thời gian kỳ vọng**: ≤ 90 giây.

### T4 – Chọn nội dung ôn tập & kiểm chứng lý do (`FR05`, `FR06`, `NFR05`)
- **Đề bài**: *"Nếu tối nay bạn chỉ có thời gian ôn một chủ đề, hệ thống khuyên bạn ôn chủ đề nào trước nhất? Hãy đọc và cho biết ít nhất 2 lý do cụ thể kèm số liệu mà hệ thống đưa ra."*
- **Tiêu chí hoàn thành**: Vào trang Gợi ý ôn tập, chọn đúng gợi ý hạng 1 (**Đồ thị**), nêu được ít nhất 2 trong 3 bằng chứng (điểm TB `25%`, sai `15/20` câu = `75%`, bài gần nhất giảm `10` điểm % từ `30%` xuống `20%`).
- **Thời gian kỳ vọng**: ≤ 90 giây.

### T5 – Cập nhật kết quả mới & đăng xuất (`FR08`, `FR12`)
- **Đề bài**: *"Giả sử bạn vừa làm xong bài **Cây nhị phân – Quiz** được 12/20 điểm (sai 8 câu). Hãy nhập kết quả này vào hệ thống, kiểm tra xem gợi ý hoặc chỉ số có cập nhật không, sau đó đăng xuất khỏi tài khoản."*
- **Tiêu chí hoàn thành**: Nhập và lưu thành công kết quả mới, thấy số liệu/gợi ý được làm mới, đăng xuất về trang đăng nhập và xác nhận bấm nút Back không xem lại được dữ liệu.
- **Thời gian kỳ vọng**: ≤ 120 giây.

---

## 6. Tiêu chí đánh giá & Mẫu phiếu quan sát

### 6.1 Chỉ số định lượng mục tiêu
| Chỉ số | Mục tiêu đạt |
|---|---|
| Tỷ lệ hoàn thành nhiệm vụ không cần trợ giúp | ≥ 85% tổng số lượt nhiệm vụ |
| Điểm SUS trung bình (`NFR04`) | ≥ 68 / 100 |
| Tỷ lệ người tham gia hiểu đúng lý do gợi ý (`NFR05`) | 100% ở nhiệm vụ T4 |
| Tỷ lệ nhận biết đúng nhãn "Dữ liệu thử nghiệm" (`NFR07`) | ≥ 80% |

### 6.2 Mẫu phiếu quan sát (dùng 1 phiếu cho mỗi người tham gia)

```markdown
- Mã người tham gia: P0__
- Ngày kiểm thử: ____/____/2026
- Trình duyệt / Hệ điều hành: ____________________
- Người điều phối: ________________ | Người ghi chép: ________________

| Nhiệm vụ | Hoàn thành? (Đạt / Cần gợi ý / Không đạt) | Thời gian (giây) | Số lần bấm nhầm | Ghi chú hành vi / phát biểu think-aloud |
|---|---|---|---|---|
| T1 – Chủ đề yếu nhất | | | | |
| T2 – Chi tiết chủ đề | | | | |
| T3 – So sánh 2 tuần | | | | |
| T4 – Chọn nội dung ôn & lý do | | | | |
| T5 – Nhập kết quả & đăng xuất | | | | |

Câu hỏi phỏng vấn nhanh sau khi hoàn thành:
1. Thông tin nào trên màn hình giúp bạn ra quyết định ôn tập nhanh nhất?
2. Có chỗ nào khiến bạn phân vân hoặc khó hiểu (từ ngữ, biểu đồ, màu sắc, nút bấm)?
3. Bạn có nhận thấy dấu hiệu cho biết đây là dữ liệu thử nghiệm không?
```

---

## 7. Mẫu thông báo thu thập dữ liệu & đồng ý tham gia tự nguyện (`NFR07`)

> **THÔNG BÁO THU THẬP DỮ LIỆU & XÁC NHẬN THAM GIA TỰ NGUYỆN**
>
> **Dự án**: StudyLens – Hệ thống phân tích kết quả học tập và gợi ý ôn tập có giải thích (Bài tập lớn học phần).
>
> 1. **Mục đích**: Đánh giá mức độ dễ sử dụng và dễ hiểu của giao diện web StudyLens để cải thiện sản phẩm và tổng hợp vào báo cáo môn học.
> 2. **Dữ liệu sử dụng trong phiên thử**: Tài khoản và điểm số hiển thị trên ứng dụng hoàn toàn là **dữ liệu mô phỏng (dữ liệu thử nghiệm)**, không liên quan đến kết quả học tập thật của bạn.
> 3. **Dữ liệu chúng tôi ghi nhận**: Thời gian hoàn thành từng nhiệm vụ, số lỗi thao tác, ý kiến góp ý bằng lời và điểm khảo sát SUS. Chúng tôi **không** thu thập họ tên, MSSV, email, mật khẩu cá nhân hay quay phim khuôn mặt.
> 4. **Bảo mật & Ẩn danh**: Mọi ghi chép chỉ gắn mã ẩn danh (`P01`–`P08`) và chỉ sử dụng trong phạm vi bài tập lớn này.
> 5. **Quyền tự nguyện**: Việc tham gia hoàn toàn tự nguyện. Bạn có quyền bỏ qua bất kỳ câu hỏi nào hoặc dừng buổi thử nghiệm bất cứ lúc nào mà không cần nêu lý do.
>
> - [ ] Tôi đã đọc thông báo trên và đồng ý tham gia buổi đánh giá khả năng sử dụng StudyLens.
> - Mã ẩn danh: `P0__` · Ngày xác nhận: `____/____/2026`

---

## 8. Kịch bản điều phối chi tiết (Moderator Script)

### 8.1 Checklist chuẩn bị trước mỗi phiên (3 phút)
1. Đặt lại dữ liệu mô phỏng về trạng thái chuẩn bằng một lệnh (chạy được ngay khi Backend đang bật):
   ```bash
   # Linux / macOS / Git Bash
   ./scripts/reset-db.sh

   # Windows PowerShell
   .\scripts\reset-db.ps1
   ```
2. Khởi chạy hệ thống bằng `./scripts/run-dev.sh` (Backend `:8000`, Frontend `:5173`) và kiểm tra `http://127.0.0.1:8000/health` trả `200 ok`.
3. Mở trình duyệt Chrome hoặc Edge ở **cửa sổ ẩn danh (Incognito/InPrivate)** để đảm bảo không còn `localStorage` hay lịch sử cũ, mở sẵn `http://127.0.0.1:5173/login`.
4. Chuẩn bị sẵn bản in/form của Thông báo `NFR07` (Mục 7), Phiếu quan sát (Mục 6.2 — ghi rõ phiên bản/tag M4 đang dùng) và Bảng câu hỏi SUS ([`sus-questionnaire.md`](./sus-questionnaire.md)).

### 8.2 Lời dẫn mở đầu & quy tắc think-aloud
- *"Cảm ơn bạn đã tham gia buổi đánh giá StudyLens. Hôm nay chúng mình kiểm thử **giao diện của hệ thống**, không phải kiểm tra năng lực của bạn — không có câu trả lời đúng hay sai. Trong lúc thao tác, nhờ bạn nói thành tiếng những gì bạn đang nhìn thấy hoặc đang băn khoăn để nhóm ghi nhận."*
- Nếu người tham gia hỏi *"Bấm nút này có đúng không?"*, người điều phối trả lời trung lập: *"Bạn cứ làm theo cách bạn nghĩ là tự nhiên nhất."*
- Chỉ gợi ý tối thiểu nếu người tham gia bị kẹt quá **90 giây** ở một bước (và ghi nhận vào cột **"Cần gợi ý"** trong Phiếu quan sát).

### 8.3 Ghi nhận tập luyện nội bộ (W5-C2) & tinh chỉnh kịch bản bản cuối
Qua lượt tập luyện nội bộ giữa các thành viên trước mốc đóng băng M4, nhóm đã rà soát và chốt các điểm tinh chỉnh sau:
1. **Rút ngắn thời gian chuẩn bị giữa hai phiên từ 5 phút xuống < 1 phút**: Chuyển sang dùng script một lệnh `./scripts/reset-db.sh` / `.\scripts\reset-db.ps1` (không cần tắt `uvicorn` giữa các phiên).
2. **Đối chiếu đáp án chuẩn cho 5 nhiệm vụ `T1`–`T5` trên dữ liệu `sv02` mới nhất**:
   - `T1`: Chủ đề yếu nhất là **Đồ thị** (`25%`, nhãn **Yếu**, ngưỡng `< 50%`).
   - `T2`: **Cây nhị phân** có `2/3` bài đã làm (`Bài tập 1: 50%`, `Bài tập 2: 40%`), `Quiz` ở trạng thái **Chưa làm**.
   - `T3`: Tuần 4 đạt `50%`, tuần 5 đạt `35%` (giảm `15` điểm %); tuần 6 là **Sắp tới / Chưa có dữ liệu** (`null`, khác điểm `0%`).
   - `T4`: Gợi ý hạng 1 là **Đồ thị** (điểm ưu tiên `66,7`) với 3 bằng chứng: điểm TB `25%`, sai `15/20` câu (`75%`), bài gần nhất giảm `10` điểm % (`30% → 20%`).
   - `T5`: Sau khi nhập **Cây nhị phân – Quiz** (`12/20` điểm, sai `8` câu), điểm TB Cây nhị phân tăng từ `45%` (**Yếu**) lên `50%` (**Trung bình**) và danh sách gợi ý tự động cập nhật; sau khi **Đăng xuất**, bấm nút Back quay lại bị chặn về `/login`.
3. **Phân bổ thời lượng tối đa**: Giới thiệu + `NFR07` (3 phút) → Đăng nhập làm quen (2 phút) → 5 nhiệm vụ `T1`–`T5` (tối đa 12 phút, ngắt gợi ý ở mốc 90 giây/nhiệm vụ) → SUS + 3 câu hỏi mở (5–8 phút). Tổng thời gian gói gọn trong **20–25 phút**.
4. **Ghi nhận phiên bản bản build**: Bổ sung yêu cầu ghi rõ tag Git (`M4`) và tên/phiên bản trình duyệt Chrome hoặc Edge trên mỗi Phiếu quan sát để đối chiếu `NFR09` nếu có bản vá lỗi nhỏ giữa các lượt.

---

## 9. Kế hoạch chạy thử (Pilot) & Bảng lịch hẹn người tham gia

### 9.1 Chạy thử (Pilot) với 1–2 người trước phiên chính thức
Mục tiêu của pilot là kiểm tra câu chữ 5 nhiệm vụ `T1`–`T5` có gây hiểu nhầm không và tổng thời gian có gọn trong 20–25 phút không. Dữ liệu pilot không gộp vào điểm SUS chính thức nếu kịch bản bị chỉnh sửa sau pilot.

| Lượt Pilot | Mã | Ngày / Giờ dự kiến | Hình thức | Trạng thái | Ghi chú chỉnh sửa kịch bản |
|---|---|---|---|---|---|
| Tập luyện nội bộ (`W5-C2`) | `PL01` | 06/12/2026 | Nội bộ nhóm | ☑ Đã xong | Rà khớp số liệu `T1`–`T5` với `sv02`, chuyển reset sang script 1 lệnh (`reset-db.sh`/`.ps1`), chốt mốc can thiệp 90s |
| Pilot ngoài nhóm *(tùy chọn)* | `PL02` | ____/____/2026 · __:__ | Trực tiếp / Online | ☐ Chưa chạy / ☐ Đã xong | |

### 9.2 Bảng lịch hẹn người tham gia chính thức (5–8 sinh viên tự nguyện)
*(Điền lịch hẹn thực tế khi chốt với từng sinh viên tự nguyện; tối thiểu 5 người hoàn thành đầy đủ `T1`–`T5` + bảng SUS để đạt Mốc M5.)*

| Mã ẩn danh | Đối tượng (Năm / Chuyên ngành) | Ngày / Giờ hẹn | Trình duyệt (`NFR09`) | Xác nhận `NFR07` | Trạng thái phiên |
|---|---|---|---|---|---|
| `P01` | | ____/____/2026 · __:__ | Chrome / Edge | ☐ | ☐ Hẹn / ☐ Đã xong |
| `P02` | | ____/____/2026 · __:__ | Chrome / Edge | ☐ | ☐ Hẹn / ☐ Đã xong |
| `P03` | | ____/____/2026 · __:__ | Chrome / Edge | ☐ | ☐ Hẹn / ☐ Đã xong |
| `P04` | | ____/____/2026 · __:__ | Chrome / Edge | ☐ | ☐ Hẹn / ☐ Đã xong |
| `P05` | | ____/____/2026 · __:__ | Chrome / Edge | ☐ | ☐ Hẹn / ☐ Đã xong |
| `P06` *(dự phòng)* | | ____/____/2026 · __:__ | Chrome / Edge | ☐ | ☐ Hẹn / ☐ Đã xong |
| `P07` *(dự phòng)* | | ____/____/2026 · __:__ | Chrome / Edge | ☐ | ☐ Hẹn / ☐ Đã xong |
| `P08` *(dự phòng)* | | ____/____/2026 · __:__ | Chrome / Edge | ☐ | ☐ Hẹn / ☐ Đã xong |
