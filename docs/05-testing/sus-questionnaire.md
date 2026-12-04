# Bảng Câu Hỏi Đánh Giá Khả Năng Sử Dụng – SUS (Tiếng Việt)

> Công việc W3-C5 · Phiên bản 1.0 · Thang đo chuẩn **System Usability Scale (John Brooke, 1986)**
> Dùng kèm: [`usability-test-plan.md`](./usability-test-plan.md) · Phục vụ: `NFR04`, `NFR05`

---

## 1. Hướng dẫn dành cho người tham gia

Sau khi hoàn thành các nhiệm vụ trên **StudyLens**, vui lòng đánh dấu **1 mức độ duy nhất** từ **1 đến 5** thể hiện cảm nhận ngay lúc này của bạn đối với từng phát biểu dưới đây. Không cần suy nghĩ quá lâu; nếu phân vân, hãy chọn mức trung lập (`3`).

- **1** = Hoàn toàn không đồng ý
- **2** = Không đồng ý
- **3** = Trung lập (không đồng ý cũng không phản đối)
- **4** = Đồng ý
- **5** = Hoàn toàn đồng ý

---

## 2. 10 câu hỏi SUS chuẩn hóa (tiếng Việt)

| STT | Phát biểu | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 1 | Tôi nghĩ rằng mình sẽ muốn sử dụng hệ thống StudyLens này thường xuyên. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 2 | Tôi thấy hệ thống phức tạp một cách không cần thiết. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 3 | Tôi nghĩ hệ thống này dễ sử dụng. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 4 | Tôi nghĩ mình sẽ cần sự hỗ trợ của người có chuyên môn kỹ thuật mới sử dụng được hệ thống này. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 5 | Tôi thấy các chức năng trong hệ thống được kết nối và tích hợp tốt với nhau. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 6 | Tôi thấy hệ thống có quá nhiều điểm thiếu nhất quán. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 7 | Tôi hình dung hầu hết sinh viên sẽ học cách dùng hệ thống này rất nhanh. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 8 | Tôi thấy hệ thống rất rườm rà, bất tiện khi thao tác. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 9 | Tôi cảm thấy tự tin khi sử dụng hệ thống này. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 10 | Tôi phải tìm hiểu rất nhiều thứ trước khi có thể bắt đầu sử dụng hệ thống này. | ☐ | ☐ | ☐ | ☐ | ☐ |

---

## 3. Câu hỏi bổ sung về tính giải thích được (`NFR05`)

*(Không tính vào điểm SUS; dùng để đánh giá riêng trọng tâm "gợi ý có giải thích" của StudyLens.)*

| STT | Phát biểu | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| E1 | Lý do hệ thống đưa ra cho mỗi gợi ý ôn tập dễ hiểu và rõ ràng. | ☐ | ☐ | ☐ | ☐ | ☐ |
| E2 | Các số liệu bằng chứng đi kèm giúp tôi tin tưởng hơn vào gợi ý ôn tập. | ☐ | ☐ | ☐ | ☐ | ☐ |
| E3 | Nhãn Mạnh/Trung bình/Yếu và biểu đồ tuần giúp tôi dễ nhận ra mình cần cải thiện phần nào. | ☐ | ☐ | ☐ | ☐ | ☐ |

**Góp ý tự do** (không bắt buộc):
- Điều bạn thích nhất ở StudyLens: _______________________________________________
- Điều bạn muốn cải thiện đầu tiên: _____________________________________________

---

## 4. Cách tính điểm SUS và thang diễn giải

### 4.1 Công thức tính cho từng người tham gia
1. Với các **câu lẻ** (1, 3, 5, 7, 9): `điểm_quy_đổi = giá_trị_chọn − 1` (từ 0 đến 4).
2. Với các **câu chẵn** (2, 4, 6, 8, 10): `điểm_quy_đổi = 5 − giá_trị_chọn` (từ 0 đến 4).
3. Cộng điểm quy đổi của cả 10 câu (tổng từ 0 đến 40), sau đó nhân với **2,5**:

$$\text{Điểm SUS} = \left(\sum_{i \in \{1,3,5,7,9\}} (x_i - 1) + \sum_{j \in \{2,4,6,8,10\}} (5 - x_j)\right) \times 2.5$$

Điểm SUS nằm trong khoảng **0 đến 100** (không phải phần trăm).

### 4.2 Thang diễn giải chuẩn (Bangor et al., 2009)
| Khoảng điểm SUS | Đánh giá | Hành động cho StudyLens |
|---|---|---|
| `< 50` | Kém (Không đạt) | Phải rà soát và thiết kế lại luồng chính |
| `50 – 67,9` | Dưới trung bình | Cần sửa các điểm gây lúng túng ghi trong phiếu quan sát |
| `68 – 80,2` | **Tốt (Đạt mục tiêu `NFR04`)** | Hoàn thiện các góp ý nhỏ nếu còn thời gian |
| `≥ 80,3` | Xuất sắc | Sẵn sàng cho demo và báo cáo cuối kỳ |

---

## 5. Bảng tổng hợp kết quả (điền ở tuần 6)

| Mã | Q1 | Q2 | Q3 | Q4 | Q5 | Q6 | Q7 | Q8 | Q9 | Q10 | Điểm SUS | E1 | E2 | E3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P01 | | | | | | | | | | | | | | |
| P02 | | | | | | | | | | | | | | |
| P03 | | | | | | | | | | | | | | |
| P04 | | | | | | | | | | | | | | |
| P05 | | | | | | | | | | | | | | |
| P06 | | | | | | | | | | | | | | |
| **TB** | | | | | | | | | | | **—** | | | |
