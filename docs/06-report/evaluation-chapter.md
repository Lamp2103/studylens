# Bản nháp Chương Đánh giá — Phương pháp Đánh giá, Kiểm thử Kỹ thuật và Giới hạn

> Công việc **W5-C7** · Người phụ trách: Thành viên 3 (Analytics + Kiểm thử) · Trạng thái: Bản nháp M4 (ngày `2026-12-06`; Mục 3 để sẵn khung điền số liệu Usability Test thực tế từ `usability-results.xlsx` sau `W5-C3`/Tuần 6 để đạt Mốc M5)
> Nguồn đối chiếu: [`technical-test-report.md`](../05-testing/technical-test-report.md) · [`performance-benchmark.md`](../05-testing/performance-benchmark.md) · [`usability-test-plan.md`](../05-testing/usability-test-plan.md) · [`sus-questionnaire.md`](../05-testing/sus-questionnaire.md) · [`nfr04-nfr11-audit.md`](../05-testing/nfr04-nfr11-audit.md) · [`pr-review-w5.md`](../05-testing/pr-review-w5.md)

---

## 1. Phương pháp đánh giá

Để đánh giá toàn diện hệ thống **StudyLens** cả về độ chính xác kỹ thuật lẫn trải nghiệm thực tế của sinh viên, nhóm áp dụng **quy trình đánh giá hai trụ cột**:

### 1.1. Trụ cột 1 — Kiểm thử kỹ thuật tự động và đo đạc định lượng (`NFR01`–`NFR03`, `NFR05`–`NFR11`)
- **Kiểm thử hợp đồng & tích hợp (`NFR01`)**: Kiểm tra tự động đặc tả OpenAPI 3.1 (`openapi-spec-validator`, `jsonschema`), đối chiếu 16 file JSON mẫu với mã Backend và mock Frontend, cùng luồng đầu-cuối (đăng nhập → xem 5 màn hình → nộp kết quả `POST /results` → đối chiếu chỉ số & gợi ý → đăng xuất) trên cả 5 hồ sơ sinh viên `sv01`–`sv05`.
- **Đối chiếu độ chính xác toán học (`NFR03`)**: Cài đặt độc lập bản tham chiếu chuẩn `backend/tests/reference_metrics.py` từ tài liệu `metrics-definition.md`, sau đó so khớp 100% đầu ra của `app/analytics/metrics.py` và `app/analytics/recommender.py` trên mọi hồ sơ và ca biên làm tròn (`Decimal ROUND_HALF_UP`).
- **Kiểm chứng bất biến tính giải thích được (`NFR05`)**: Viết kiểm thử tự động xác nhận mọi gợi ý đều có tối thiểu 1 lý do, chuỗi `reason_text` khớp từng lý do trong `reasons`, và mọi con số trong câu giải thích đều đối chiếu khớp với `metrics`.
- **Đo hiệu năng (`NFR02`)**: Chạy script `backend/scripts/benchmark_get_endpoints.py` đo 20 lượt (sau làm ấm) cho toàn bộ 8 endpoint `GET` (và lượt tạo lười `cold` cho `GET /recommendations`) trên CSDL SQLite đã seed `sv02`.
- **Kiểm thử bảo mật, độ tin cậy & tiếp cận (`NFR06`, `NFR08`, `NFR09`, `NFR11`)**: Kiểm thử đơn vị và tích hợp cho xác thực JWT/bcrypt, từ chối dữ liệu sai, lỗi DB `503`/`500`, kết hợp rà soát độ tương phản WCAG AA (`≥ 4.5:1`), điều hướng bàn phím và kiểm thử giao diện tự động bằng Vitest + Testing Library.

### 1.2. Trụ cột 2 — Kiểm thử khả năng sử dụng với người dùng thật (`NFR04`, `NFR05`, `NFR07`)
- **Đối tượng & Cỡ mẫu**: Mục tiêu **5–8 sinh viên tự nguyện** chưa từng tham gia phát triển StudyLens, quen sử dụng trình duyệt máy tính (Chrome hoặc Edge, `NFR09`). Theo khuyến nghị của Nielsen, cỡ mẫu 5 người giúp phát hiện phần lớn các lỗi khả năng sử dụng chính ở giai đoạn prototype.
- **Chuẩn hóa kịch bản dữ liệu**: Mọi người tham gia đều thao tác trên cùng một tài khoản mô phỏng **`sv02`** (`Demo@123`, có đủ cả 3 nhóm Mạnh/Trung bình/Yếu và 3 gợi ý ôn tập kèm đủ 3 loại lý do). Trước mỗi phiên, người điều phối chạy một lệnh (`./scripts/reset-db.sh` hoặc `.\scripts\reset-db.ps1`) và mở cửa sổ trình duyệt ẩn danh để đảm bảo trạng thái khởi đầu đồng nhất.
- **Quy trình phiên thử (20–25 phút/người)**:
  1. Giới thiệu mục tiêu và ký xác nhận **Mẫu thông báo thu thập dữ liệu `NFR07`** (`consent-form-nfr07.md`, mã ẩn danh `P01`–`P08`, không thu thập thông tin định danh cá nhân) — *3 phút*.
  2. Đăng nhập và làm quen màn hình Dashboard — *2 phút*.
  3. Thực hiện **5 nhiệm vụ mẫu (`T1`–`T5`)** theo phương pháp *think-aloud* (nói suy nghĩ thành tiếng), có 1 người điều phối (Moderator) và 1 người quan sát (Observer) ghi nhận mức hoàn thành (`Dat`/`Can_goi_y`/`Khong_dat`), thời gian (giây) và số lỗi thao tác vào phiếu quan sát (`observation-sheet-template.md`); chỉ gợi ý tối thiểu nếu người dùng bị kẹt quá `90 giây` — *10–12 phút*.
  4. Điền bảng khảo sát **SUS 10 câu tiếng Việt** (System Usability Scale — John Brooke, 1986; diễn giải theo thang Bangor et al., 2009 với mục tiêu **≥ 68/100**) và **3 câu hỏi bổ sung `E1`–`E3`** đo trực tiếp tính dễ hiểu & độ tin cậy của lời giải thích (`NFR05`) kèm phỏng vấn nhanh — *5–8 phút*.
- **Lý do không dùng thí nghiệm đối chứng A/B**: Theo quyết định thay đổi phạm vi đã chốt trước M4 (`docs/01-requirements/mvp-scope.md` mục 7), nhóm cắt phần so sánh A/B giữa giao diện chỉ thống kê và giao diện có gợi ý để tập trung bảo toàn chất lượng luồng cốt lõi (`FR01`–`FR08`, `FR12`), đồng thời thay thế bằng đánh giá trực tiếp tính giải thích được qua nhiệm vụ `T4` và bộ câu hỏi `E1`–`E3`.

---

## 2. Kết quả kiểm thử kỹ thuật (Mốc đóng băng M4)

### 2.1. Môi trường kiểm thử và kết quả tự động tổng thể

Kiểm thử kỹ thuật được thực hiện trên môi trường **Windows 11 (AMD64, 12 luồng CPU)**, Backend **Python `3.12.10`** (`FastAPI 0.162.2`, `SQLAlchemy 2.1.8`, `SQLite 3.49.1`, `pytest 9.2.0`, `ruff 0.17.4`), Frontend **Node.js `v24.14.1`** (`npm 11.11.0`, `React 19`, `Vite 6.4.6`, `Vitest 3.2.7`), trình duyệt máy tính **Microsoft Edge `158.0.4370.61`** (độ phân giải ≥ `1366×768`).

Tại mốc đóng băng tính năng **M4** (kiểm thử hồi quy `W5-C5`, ngày `2026-12-06`), toàn bộ **300 bài kiểm thử tự động** đều đạt:
- **Backend (`pytest`)**: **244 passed, 0 failed** (`38,35s`), trong đó có **98/98** test kiểm chứng độ chính xác toán học `NFR03` và **15/15** test hợp đồng OpenAPI 3.1 (`test_openapi_contract.py`); `ruff check` & `ruff format --check` đạt **0 lỗi** trên 77 file.
- **Frontend (`Vitest` & công cụ tĩnh)**: **56 passed, 0 failed** (`10` file test), `tsc --noEmit` (**0 lỗi**), `eslint` (**0 lỗi, 0 cảnh báo**), `prettier --check` (**100% đạt**), `vite build` thành công (`6,19s`), và **16/16** file mock khớp 100% với `docs/03-api/examples/`.

### 2.2. Bảng tổng hợp kết quả theo từng yêu cầu phi chức năng (`NFR01`–`NFR11`)

| Mã NFR | Tiêu chí đánh giá | Kết quả kiểm chứng tại M4 | Trạng thái |
|---|---|---|---|
| **NFR01** | Tính đúng đắn chức năng (11 endpoint & 5 trang) | Backend `244 passed`, Frontend `56 passed`, khớp 11/11 route `openapi.yaml` v0.1.0 | **ĐẠT** |
| **NFR02** | Hiệu năng: mọi `GET` phản hồi `< 2000 ms` | Trung bình `3,33–9,13 ms`, tối đa `10,95 ms` (warm) và `44,34 ms` (cold lazy-create `/recommendations`) | **ĐẠT** |
| **NFR03** | Độ chính xác chỉ số khớp bản tham chiếu | 0 sai lệch giữa `app/analytics/` và `reference_metrics.py` trên cả 5 sinh viên `sv01`–`sv05` và ca biên | **ĐẠT** |
| **NFR04** | Khả năng sử dụng (`SUS ≥ 68`, hoàn thành `≥ 85%`) | Kịch bản, phiếu quan sát, bảng tính tự động đã hoàn tất (`W5-C2`–`W5-C4`); chờ số liệu phiên thực tế | *Chờ M5* |
| **NFR05** | Tính giải thích được của gợi ý | 100% gợi ý thỏa 4 bất biến: `≥ 1` lý do, `reason_text` khớp `reasons`, số liệu khớp `metrics`, `evidence_json` hợp lệ | **ĐẠT** |
| **NFR06** | Bảo mật & không lộ thông tin nội bộ | Chặn `401` đủ 9/9 route bảo vệ (gồm `alg=none`), thu hồi `jti` khi logout, cấm `SECRET_KEY` mặc định ở production, cô lập dữ liệu, lỗi `500` không lộ stack trace | **ĐẠT** |
| **NFR07** | Minh bạch dữ liệu thử nghiệm & đồng ý tham gia | API trả `is_synthetic = true`, UI hiển thị nhất quán nhãn *"Dữ liệu thử nghiệm"*, có mẫu đồng ý `consent-form-nfr07.md` | **ĐẠT** |
| **NFR08** | Độ tin cậy & xử lý ca biên an toàn | Xử lý đúng 0 bài làm (`null` ≠ `0`), tuần 0, sau tuần 6, DB lỗi (`503`/`500`), từ chối dữ liệu sai biên/ngày lịch sai/JSON hỏng (`422`) mà không hỏng DB | **ĐẠT** |
| **NFR09** | Tương thích trình duyệt máy tính (Chrome, Edge) | Đạt kiểm tra kỹ thuật & Edge `158.0.4370.61` (≥ `1366×768`); xác nhận bổ sung 1 lượt trên Google Chrome khi chạy Usability Test | **ĐẠT (kỹ thuật & Edge)** |
| **NFR10** | Khả năng bảo trì & tách lớp kiến trúc | `app/analytics/` độc lập hoàn toàn khỏi FastAPI/SQLAlchemy, Triple-Sync DB đạt, script `setup.sh`/`run-dev.sh`/`reset-db.sh`/`.ps1` chạy sạch | **ĐẠT** |
| **NFR11** | Khả năng tiếp cận (WCAG AA, bàn phím, nhãn) | Tương phản mọi cặp màu từ `6.4:1` đến `17.7:1` (vượt chuẩn AA `4.5:1`), nhãn có chữ + biểu tượng, bảng số liệu kèm biểu đồ, `:focus-visible` & skip-link | **ĐẠT** |

### 2.3. Tóm tắt số đo hiệu năng (`NFR02` — Lượt đo M4, `W5-B4`)

| Endpoint | Min (ms) | Avg (ms) | P95 (ms) | Max (ms) | So với ngưỡng `2000 ms` |
|---|---:|---:|---:|---:|---|
| `GET /recommendations` *(cold / tạo lười lần đầu)* | 44,34 | 44,34 | 44,34 | 44,34 | Nhanh hơn **45 lần** |
| `GET /health` | 3,02 | 3,33 | 3,55 | 3,57 | ĐẠT |
| `GET /auth/me` | 4,33 | 4,59 | 5,00 | 5,02 | ĐẠT |
| `GET /dashboard/summary` | 8,29 | 9,13 | 9,92 | 10,95 | ĐẠT |
| `GET /topics` | 8,59 | 8,98 | 9,38 | 9,41 | ĐẠT |
| `GET /topics/4/results` | 7,87 | 8,96 | 9,44 | 9,73 | ĐẠT |
| `GET /analysis/strengths-weaknesses` | 7,99 | 9,08 | 9,71 | 9,71 | ĐẠT |
| `GET /recommendations` *(cached)* | 4,98 | 5,90 | 6,34 | 6,41 | ĐẠT |
| `GET /progress/weekly` | 8,55 | 9,13 | 9,55 | 9,87 | ĐẠT |

---

## 3. Kết quả Đánh giá Khả năng Sử dụng & SUS *(Cập nhật số liệu thật từ `usability-results.xlsx` sau `W5-C3`/Tuần 6)*

*(Mục này tổng hợp số liệu thu thập từ 5–8 sinh viên tự nguyện sau mốc đóng băng M4; mọi công thức tính tỷ lệ hoàn thành và điểm SUS được trích xuất trực tiếp từ [`docs/05-testing/usability-results.xlsx`](../05-testing/usability-results.xlsx).)*

### 3.1. Tổng hợp các chỉ số định lượng chính

| Chỉ số đánh giá | Mục tiêu | Kết quả thực tế | Đánh giá |
|---|---|---|---|
| Số sinh viên tham gia tự nguyện (ẩn danh `P01`–`P08`) | 5 – 8 người | `___` người | ☐ Đạt / ☐ Ghi rõ cỡ mẫu nhỏ |
| Tỷ lệ hoàn thành nhiệm vụ `T1`–`T5` không cần trợ giúp (`NFR04`) | ≥ 85% | `___%` | ☐ Đạt / ☐ Chưa đạt |
| Thời gian hoàn thành trung bình tổng 5 nhiệm vụ | ≤ 420 giây | `___` giây | ☐ Đạt / ☐ Chưa đạt |
| Số lỗi thao tác trung bình / người | ≤ 2 lỗi | `___` lỗi | ☐ Tốt / ☐ Cần cải thiện |
| Điểm SUS trung bình (`NFR04`, thang 0–100) | ≥ 68 | `___ / 100` | ☐ Đạt / ☐ Chưa đạt |
| Điểm trung bình tính giải thích `E1`–`E3` (`NFR05`, thang 1–5) | ≥ 4,0 / 5 | `___ / 5` | ☐ Đạt / ☐ Chưa đạt |
| Tỷ lệ nhận biết nhãn *"Dữ liệu thử nghiệm"* (`NFR07`) | ≥ 80% | `___%` | ☐ Đạt / ☐ Chưa đạt |

### 3.2. Tổng hợp phản hồi định tính & các vấn đề giao diện ghi nhận
- **Điểm người dùng đánh giá tích cực nhất**: *(Điền sau khi tổng hợp sheet `Phan_Hoi_Loi`)*
- **Các lỗi/điểm gây phân vân phát hiện và mức độ ưu tiên (`P1`/`P2`/`P3`)**: *(Điền sau khi tổng hợp; nêu rõ phiên bản tag `M4` hay bản vá nào được dùng cho từng lượt)*

---

## 4. Các giới hạn của nghiên cứu đánh giá

Để đảm bảo tính khách quan khoa học khi diễn giải kết quả báo cáo, nhóm ghi nhận rõ 5 giới hạn chính sau:

1. **Dữ liệu học tập mô phỏng (`is_synthetic = 1`), chưa phải dữ liệu thật của sinh viên**: Toàn bộ điểm số, lịch sử bài làm và phiên học trong StudyLens do script `seed_data.py` tạo ra cho 1 môn học duy nhất (`DEMO101`). Trong phiên Usability Test, người tham gia đóng vai sinh viên `sv02` thay vì xem kết quả học tập thật của chính mình, nên mức độ quan tâm và động lực hành động có thể khác so với bối cảnh sử dụng thực tế trên LMS.
2. **Cỡ mẫu đánh giá nhỏ (5–8 sinh viên tự nguyện)**: Quy mô mẫu này phù hợp cho đánh giá khả năng sử dụng định tính (phát hiện các điểm nghẽn giao diện và kiểm tra tính dễ hiểu của lời giải thích), nhưng **không đủ lớn để suy luận thống kê** hay khẳng định hiệu quả phổ quát cho mọi nhóm sinh viên; điểm SUS và tỷ lệ hoàn thành chỉ mang ý nghĩa tham khảo trong phạm vi bài tập lớn.
3. **Không có nhóm đối chứng A/B**: Do đã chốt cắt thử nghiệm so sánh A/B trước M4 để bảo vệ tiến độ và chất lượng các chức năng cốt lõi, nhóm đánh giá tính giải thích được (`NFR05`) thông qua khả năng kiểm chứng bằng chứng ở nhiệm vụ `T4` và thang đo tự báo cáo `E1`–`E3`, chưa đo được chênh lệch định lượng về thời gian ra quyết định hay độ tin cậy giữa giao diện "có giải thích" và "không có giải thích".
4. **Đánh giá ngắn hạn trong một phiên đơn lẻ (20–25 phút)**: Phiên kiểm thử chỉ đo lường khả năng sử dụng tức thời (*usability*) và mức độ hiểu gợi ý, chưa có điều kiện theo dõi dài hạn qua nhiều tuần học để đo tác động thực tế của StudyLens lên sự cải thiện điểm số của sinh viên.
5. **Giới hạn môi trường kiểm thử hiệu năng và thiết bị**: Các số đo hiệu năng `NFR02` (`< 45 ms`) được thực hiện cục bộ trên SQLite với dữ liệu quy mô nhỏ (1 môn, 6 chủ đề, 18 bài, 5 sinh viên), chưa phản ánh tải đồng thời của hàng trăm sinh viên trên môi trường mạng thực tế; đồng thời giao diện chỉ được thiết kế và kiểm thử trên trình duyệt máy tính (`NFR09`), chưa đánh giá trên điện thoại di động.
