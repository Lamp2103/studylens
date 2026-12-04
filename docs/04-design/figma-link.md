# Liên kết Thiết kế Figma – StudyLens

> **Công việc:** `W1-A2` (Thành viên 1 – UI/UX + Frontend)
> **Tài liệu đầu vào:** [`personas.md`](../02-research/personas.md), [`mvp-scope.md`](../01-requirements/mvp-scope.md), [`seed-data-design.md`](../03-api/seed-data-design.md)

---

## 1. File Figma chính thức

- **Tên file:** `StudyLens – Wireframes (W1-A2)`
- **Trang (Page):** `Wireframe`
- **Đường dẫn:** https://www.figma.com/design/IhxjfOpLpe6DxAidbEmyVb
- **Kích thước chuẩn:** Desktop `1440 × 900` (`NFR09` – trình duyệt máy tính Chrome/Edge)
- **Dữ liệu minh họa:** Tài khoản thử nghiệm `sv02` – *Nguyễn Minh Khang*, môn `DEMO101 – Cấu trúc dữ liệu và giải thuật`, Tuần 5/6 (`NFR07`).

> **Checklist tuần 1:** Nhớ chia sẻ quyền xem (`Can view`) file Figma trên cho Thành viên 2 để phục vụ buổi review chéo `W1-C5`.

---

## 2. Danh sách 5 màn hình Low-Fi trên trang `Wireframe`

| # | Tên màn hình (Frame) | Route dự kiến | Yêu cầu đáp ứng | Liên kết trực tiếp (Node) |
|---|---|---|---|---|
| 1 | `01 - Dang nhap` | `/login` | `FR01`, `NFR06`, `NFR07` | https://www.figma.com/design/IhxjfOpLpe6DxAidbEmyVb?node-id=2-6 |
| 2 | `02 - Dashboard` | `/` | `FR02`, `FR04`, `FR12`, `NFR07`, `NFR11` | https://www.figma.com/design/IhxjfOpLpe6DxAidbEmyVb?node-id=2-29 |
| 3 | `03 - Chi tiet chu de` | `/topics/:id` | `FR03`, `FR04`, `FR08`, `NFR04`, `NFR08` | https://www.figma.com/design/IhxjfOpLpe6DxAidbEmyVb?node-id=3-3 |
| 4 | `04 - Tien bo theo tuan` | `/progress/weekly` | `FR07`, `NFR04`, `NFR11` | https://www.figma.com/design/IhxjfOpLpe6DxAidbEmyVb?node-id=3-119 |
| 5 | `05 - Goi y on tap` | `/recommendations` | `FR05`, `FR06`, `NFR05` | https://www.figma.com/design/IhxjfOpLpe6DxAidbEmyVb?node-id=3-228 |

---

## 3. Điểm nhấn thiết kế đã tích hợp trong Wireframe

1. **Giải thích gợi ý minh bạch (`FR05`, `FR06`, `NFR05`):** Màn hình `05 - Goi y on tap` hiển thị rõ thứ tự ưu tiên (`#1`–`#3`), điểm ưu tiên, chip lý do kích hoạt (`Điểm TB thấp`, `Tỷ lệ câu sai cao`, `Xu hướng giảm`), số liệu bằng chứng thực tế và ghi chú sẵn 2 trạng thái rỗng (`insufficient_data`, `no_topic_needs_review`).
2. **Không phụ thuộc màu sắc (`NFR11`):** Toàn bộ wireframe sử dụng thang xám trung tính kết hợp nhãn chữ và ký hiệu (`! Yếu`, `~ Trung bình`, `Mạnh`, `▼ Giảm`, `● Lần gần nhất`).
3. **Phân biệt `null` và `0%` (`NFR04`):** Có ghi chú rõ trạng thái *"Chưa có dữ liệu"* (tuần 6 chưa giao hoặc chủ đề chưa làm bài nào) tách biệt với điểm `0%`.
4. **Minh bạch dữ liệu mô phỏng (`NFR07`):** Thẻ thời gian học (`FR09` hoãn làm UI nhập) và trang đăng nhập đều gắn nhãn *"Dữ liệu thử nghiệm"*.
