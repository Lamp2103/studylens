# Phiếu Quan sát Phiên Kiểm thử Khả năng Sử dụng (Usability Observation Sheet)

> Công việc **W5-C3** · Dùng 1 bản sao cho mỗi người tham gia (`P01`–`P08`)
> Nhập số liệu sau phiên vào bảng tổng hợp: [`../usability-results.xlsx`](../usability-results.xlsx)

---

## 1. Thông tin phiên kiểm thử

| Trường thông tin | Ghi nhận |
|---|---|
| Mã ẩn danh người tham gia | `P0__` |
| Ngày & giờ thực hiện | `____/____/2026` · `__:__` – `__:__` |
| Phiên bản hệ thống (Tag Git) | `M4` (`____`) |
| Trình duyệt & phiên bản (`NFR09`) | ☐ Google Chrome `________` · ☐ Microsoft Edge `________` |
| Hệ điều hành & độ phân giải | ______________________ · `____ × ____` |
| Người điều phối (Moderator) | ______________________ |
| Người quan sát (Observer) | ______________________ |
| Đã ký/xác nhận Mẫu đồng ý `NFR07`? | ☐ Đã xác nhận (`consent-form-nfr07.md`) |
| Đã chạy reset dữ liệu trước phiên? | ☐ Đã chạy (`./scripts/reset-db.sh` hoặc `.\scripts\reset-db.ps1`) |

---

## 2. Ghi nhận thực hiện 5 nhiệm vụ mẫu (`T1`–`T5`)

> **Quy ước cột Kết quả** (khớp công thức trong `usability-results.xlsx`):
> - `Dat` = Hoàn thành đúng, không cần gợi ý
> - `Can_goi_y` = Hoàn thành sau khi người điều phối gợi ý (chỉ gợi ý sau mốc `90 giây` bị kẹt)
> - `Khong_dat` = Không hoàn thành hoặc bỏ qua

| Mã | Nhiệm vụ & Đáp án kiểm chứng nhanh (`sv02`) | Kết quả (`Dat` / `Can_goi_y` / `Khong_dat`) | Thời gian (giây) | Số lỗi thao tác | Ghi chú hành vi & phát biểu *think-aloud* |
|---|---|---|---|---|---|
| **T1** | **Tìm chủ đề yếu nhất** (`FR02`, `FR04`, `NFR11`)<br/>*Đáp án:* **Đồ thị** (`25%`, nhãn **Yếu**, ngưỡng `< 50%`) · *Mục tiêu ≤ 60s* | | | | |
| **T2** | **Chi tiết chủ đề Cây nhị phân** (`FR03`)<br/>*Đáp án:* `2/3` bài đã làm (`BT1: 50%`, `BT2: 40%`), `Quiz: Chưa làm` · *Mục tiêu ≤ 60s* | | | | |
| **T3** | **So sánh tiến bộ tuần 4 vs tuần 5 & hiểu tuần 6** (`FR07`)<br/>*Đáp án:* Tuần 4 `50%` → Tuần 5 `35%` (giảm `15` điểm %); Tuần 6 = *Chưa có dữ liệu / Sắp tới* (`null` ≠ `0%`) · *Mục tiêu ≤ 90s* | | | | |
| **T4** | **Chọn nội dung ôn ưu tiên & nêu ≥ 2 lý do** (`FR05`, `FR06`, `NFR05`)<br/>*Đáp án:* Hạng 1 **Đồ thị** (`66,7`); 3 bằng chứng: `25%`, sai `15/20` (`75%`), giảm `10` điểm % (`30% → 20%`) · *Mục tiêu ≤ 90s* | | | | |
| **T5** | **Nhập kết quả mới & Đăng xuất** (`FR08`, `FR12`)<br/>*Thao tác:* Nhập **Cây nhị phân – Quiz** (`12/20`, sai `8` câu) → thấy cập nhật (`45% → 50%`, *Trung bình*) → **Đăng xuất** → thử bấm Back không vào lại được · *Mục tiêu ≤ 120s* | | | | |

---

## 3. Phỏng vấn nhanh & Ghi nhận `NFR07` / `NFR05`

1. **Người tham gia có tự nhận ra nhãn *"Dữ liệu thử nghiệm"* trong quá trình thao tác không (`NFR07`)?**
   - ☐ `Co` (Có nhận ra) · ☐ `Khong` (Không để ý)
   - Ghi chú: _______________________________________________________________
2. **Thông tin nào trên màn hình giúp bạn ra quyết định ôn tập nhanh nhất?**
   - _______________________________________________________________________
3. **Có chỗ nào khiến bạn phân vân hoặc khó hiểu (từ ngữ, biểu đồ, màu sắc, nút bấm)?**
   - _______________________________________________________________________
4. **Nếu cải thiện một điểm đầu tiên, bạn muốn sửa gì?**
   - _______________________________________________________________________

---

## 4. Checklist kết thúc phiên

- [ ] Người tham gia đã hoàn thành bảng hỏi SUS (10 câu) và 3 câu `E1`–`E3` ([`../sus-questionnaire.md`](../sus-questionnaire.md)).
- [ ] Đã nhập số liệu phiên `P0__` vào [`../usability-results.xlsx`](../usability-results.xlsx).
- [ ] Đã đóng cửa sổ ẩn danh và chạy `.\scripts\reset-db.ps1` (hoặc `./scripts/reset-db.sh`) sẵn sàng cho người tiếp theo.
