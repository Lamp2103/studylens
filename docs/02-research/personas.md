# Nghiên cứu người dùng, Persona & Kịch bản sử dụng – StudyLens

> **Công việc:** `W1-A1` (Thành viên 1 – UI/UX + Frontend)
> **Tài liệu nguồn:** Báo cáo tiến độ dự án – Tuần 1, [`mvp-scope.md`](../01-requirements/mvp-scope.md), [`requirements.md`](../01-requirements/requirements.md), [`seed-data-design.md`](../03-api/seed-data-design.md)
> **Lưu ý về dữ liệu (`NFR07`):** Các persona dưới đây là hồ sơ người dùng đại diện phục vụ thiết kế giao diện (wireframe/prototype) và kiểm thử khả dụng trong môn *Tương tác người–máy (HCI)*. Dữ liệu minh họa trong kịch bản được ánh xạ với bộ dữ liệu thử nghiệm của môn `DEMO101 – Cấu trúc dữ liệu và giải thuật` (6 tuần, 6 chủ đề, 18 bài đánh giá).

---

## 1. Tổng hợp nhu cầu người dùng

### 1.1. Chân dung nhóm người dùng mục tiêu
- **Đối tượng chính:** Sinh viên đại học (chủ yếu năm 1–3) đang theo học các học phần có cấu trúc kiến thức chia theo nhiều chủ đề nối tiếp nhau và có nhiều bài tập/bài kiểm tra định kỳ qua các tuần (trong phạm vi MVP: môn `DEMO101 – Cấu trúc dữ liệu và giải thuật`).
- **Môi trường sử dụng (`NFR09`):** Trình duyệt web trên máy tính (Chrome, Edge) tại nhà, thư viện hoặc phòng học, chủ yếu vào cuối tuần sau khi hoàn thành bài tập hoặc trong giai đoạn ôn thi giữa kỳ/cuối kỳ.
- **Thói quen hiện tại:** Lưu điểm rải rác trên LMS, bảng tính cá nhân hoặc ghi chú riêng lẻ; thường chỉ nhìn điểm tổng kết mà ít tổng hợp lại theo từng chủ đề hay theo dõi tỷ lệ câu sai theo thời gian.

### 1.2. Bảng tổng hợp nhu cầu cốt lõi (User Needs)

| Mã | Nhu cầu của sinh viên | Khó khăn hiện tại (Pain Point) | Ánh xạ yêu cầu (`FR`/`NFR`) | Màn hình liên quan (`W1-A2`) |
|---|---|---|---|---|
| **N1** | Truy cập nhanh và riêng tư vào dữ liệu học tập cá nhân | Lo ngại nhầm lẫn hoặc lộ kết quả học tập khi dùng chung máy ở phòng lab/thư viện | `FR01`, `FR12`, `NFR06` | Đăng nhập |
| **N2** | Nắm bắt nhanh tình hình học tập tổng thể tại một nơi duy nhất | Điểm số, tiến độ làm bài và thời gian học bị phân tán, phải tự cộng tính thủ công | `FR02`, `NFR01`, `NFR02` | Dashboard |
| **N3** | Biết rõ chủ đề nào đang làm tốt và chủ đề nào đang yếu kèm bằng chứng | Nhìn điểm trung bình chung không thấy rõ mình hổng kiến thức ở chương nào | `FR03`, `FR04`, `NFR03`, `NFR11` | Dashboard, Chi tiết chủ đề |
| **N4** | Nhận gợi ý ôn tập theo thứ tự ưu tiên và **hiểu rõ lý do đề xuất** | Các công cụ thống kê chỉ báo điểm thấp mà không giải thích nguyên nhân (điểm thấp, sai nhiều hay đang tụt dốc) nên khó tin tưởng để làm theo | `FR05`, `FR06`, `NFR05` | Gợi ý ôn tập |
| **N5** | Theo dõi và so sánh sự tiến bộ qua từng tuần | Không biết việc ôn tập tuần này có thực sự giúp cải thiện kết quả so với tuần trước hay không | `FR07`, `NFR04`, `NFR11` | Tiến bộ theo tuần |
| **N6** | Cập nhật kết quả bài làm mới và thấy hệ thống phản hồi ngay | Dữ liệu tĩnh nhanh lỗi thời; nếu nhập nhầm điểm hoặc thiếu dữ liệu, hệ thống dễ hiển thị sai lệch gây hoang mang | `FR08`, `NFR04`, `NFR08` | Chi tiết chủ đề / Form cập nhật kết quả, Dashboard |

> **Phạm vi hoãn lại trong MVP (không đưa vào luồng bắt buộc của wireframe tuần 1–2):**
> - Tự ghi nhận phiên học thời gian thực (`FR09` — chỉ hiển thị thẻ thời gian học từ dữ liệu mô phỏng có nhãn *"Dữ liệu thử nghiệm"*).
> - Bộ lọc nhiều môn học / nhiều khoảng thời gian (`FR10` — MVP cố định 1 môn `DEMO101`).
> - Các nút chấp nhận / bỏ qua / đánh dấu hoàn thành gợi ý (`FR11` — MVP tập trung hiển thị danh sách gợi ý ưu tiên và lý do giải thích rõ ràng).

---

## 2. Hồ sơ người dùng đại diện (Personas)

Nhóm xây dựng **2 persona** đại diện cho hai tình huống sử dụng điển hình nhất, giúp bao phủ cả luồng chính (phát hiện chủ đề yếu & nhận gợi ý có giải thích) lẫn các trạng thái biên quan trọng (dữ liệu thiếu, chưa đủ dữ liệu, làm lại bài để theo dõi tiến bộ).

---

### Persona 1 (Chính): Nguyễn Minh Khang — *"Học lệch chủ đề, cần biết ưu tiên ôn gì trước kỳ thi"*

- **Vai trò:** Sinh viên năm 2, ngành Công nghệ thông tin (20 tuổi).
- **Mức độ thành thạo công nghệ:** Khá (dùng laptop hằng ngày, quen thuộc với ứng dụng web và biểu đồ cơ bản).
- **Ánh xạ bộ dữ liệu thử nghiệm:** Tương ứng tài khoản **`sv02`** trong `DEMO101` (hoàn thành 15/17 bài đã giao, xu hướng tuần giảm `−15,0` điểm %, mạnh ở *Mảng và chuỗi* `91,7%` và *Danh sách liên kết* `80,0%`, nhưng yếu ở *Cây nhị phân* `45,0%` và *Đồ thị* `25,0%`).

> *"Mình biết điểm hai tuần gần đây đi xuống, nhưng nhìn một đống bài tập với quiz thì không biết nên bắt đầu ôn lại từ chủ đề nào trước cho kịp thi giữa kỳ."*

#### Bối cảnh & Thói quen học tập
- Đầu học kỳ Khang làm bài khá tốt ở các chủ đề nền tảng (*Mảng và chuỗi*, *Danh sách liên kết*).
- Từ tuần 4 trở đi, khối lượng bài tập môn khác tăng lên khiến Khang bỏ lỡ 2 bài và làm vội các bài về *Cây nhị phân*, *Đồ thị*, dẫn đến tỷ lệ câu sai tăng mạnh.
- Thường chỉ dành 15–20 phút tối Chủ nhật để rà soát tình hình học tập và lên kế hoạch ôn tập cho tuần sau.

#### Mục tiêu (Goals)
1. Trong vòng dưới 1 phút sau khi đăng nhập, nắm được điểm trung bình hiện tại, tiến độ hoàn thành bài và xu hướng đang tăng hay giảm.
2. Xác định ngay 2–3 chủ đề yếu nhất và xem lại lịch sử làm bài của từng chủ đề đó để biết mình sai nhiều ở bài nào.
3. Có danh sách ưu tiên ôn tập kèm lý do cụ thể (điểm thấp, tỷ lệ sai cao, hay điểm đang tụt dốc) để tin tưởng và quyết định thứ tự ôn bài.
4. Sau khi ôn và làm thêm/làm lại bài, nhập kết quả mới vào hệ thống để thấy điểm và gợi ý được cập nhật ngay.

#### Khó khăn / Điểm đau (Pain Points)
- Các bảng điểm thông thường chỉ liệt kê danh sách bài làm theo thời gian, không gom nhóm theo chủ đề nên khó nhìn ra bức tranh điểm mạnh/điểm yếu.
- Dễ bỏ qua các chủ đề có điểm trung bình chưa quá thấp nhưng đang có xu hướng giảm nhanh hoặc tỷ lệ câu sai cao (ví dụ *Sắp xếp và tìm kiếm* ở mức trung bình `65,0%` nhưng sai nhiều và đang giảm).
- Ngại giao diện quá nhiều chữ hoặc quá nhiều con số không có chú thích rõ ràng.

---

### Persona 2 (Phụ): Trần Thảo Vy — *"Bắt đầu muộn, cần theo dõi tiến bộ từng tuần và minh bạch khi thiếu dữ liệu"*

- **Vai trò:** Sinh viên năm 2, ngành Hệ thống thông tin (20 tuổi).
- **Mức độ thành thạo công nghệ:** Trung bình – khá (sử dụng tốt trình duyệt máy tính, thích giao diện trực quan, nhãn chữ rõ ràng).
- **Ánh xạ bộ dữ liệu thử nghiệm:** Đại diện cho hai trạng thái quan trọng của tài khoản **`sv04`** (tham gia muộn từ tuần 3, tiến độ 9/17 bài, có chủ đề *Chưa có dữ liệu* và *Chưa đủ dữ liệu*) kết hợp nhu cầu làm lại bài để theo dõi xu hướng tăng của **`sv01`**.

> *"Có mấy chương đầu mình chưa làm đủ bài nên rất sợ hệ thống chấm luôn là 0 điểm hay báo mình học yếu oan. Mình cũng muốn thấy rõ tuần sau mình có tiến bộ hơn tuần trước không."*

#### Bối cảnh & Thói quen học tập
- Do chuyển lớp học phần muộn từ tuần 3, Vy chưa làm bài nào ở *Danh sách liên kết* và mới làm 1 bài ở *Mảng và chuỗi*, *Sắp xếp và tìm kiếm*.
- Vy có tính cẩn thận: khi làm bài điểm chưa cao, bạn thường ôn lại lý thuyết rồi làm lại bài để cải thiện điểm số, sau đó muốn kiểm tra xem xu hướng học tập theo tuần có cải thiện không.

#### Mục tiêu (Goals)
1. Biết chính xác những chủ đề nào mình chưa có bài làm hoặc chưa đủ dữ liệu (dưới 2 bài) để không bị nhầm với điểm `0%` hay nhãn *Yếu*.
2. Tập trung ôn các chủ đề đã có đủ dữ liệu nhưng đang gặp vấn đề (ví dụ *Đồ thị*, *Ngăn xếp và hàng đợi*).
3. Theo dõi biểu đồ tiến bộ theo tuần để tạo động lực khi thấy điểm số cải thiện dần sau mỗi lần ôn và làm lại bài.
4. Khi nhập kết quả bài làm mới, nếu lỡ nhập sai định dạng hoặc vượt thang điểm tối đa, hệ thống báo lỗi rõ ràng bằng tiếng Việt để sửa ngay.

#### Khó khăn / Điểm đau (Pain Points)
- Nhiều công cụ thống kê mặc định tính bài chưa làm là `0 điểm`, làm kéo tụt điểm trung bình một cách sai lệch và gây nản lòng.
- Khó biết hệ thống tính điểm trung bình dựa trên lần làm đầu tiên hay lần làm gần nhất khi sinh viên làm lại một bài tập.
- Các biểu đồ chỉ dùng màu đỏ/xanh mà thiếu nhãn chữ hoặc số liệu cụ thể khiến khó đọc nhanh.

---

## 3. Kịch bản sử dụng hoàn chỉnh (User Scenarios)

Các kịch bản dưới đây được xây dựng theo đúng **Sơ đồ luồng tương tác người dùng** trong Báo cáo tuần 1 và ánh xạ trực tiếp sang **5 màn hình** của `W1-A2` (*Đăng nhập*, *Dashboard*, *Chi tiết chủ đề*, *Tiến bộ theo tuần*, *Gợi ý ôn tập*).

---

### Kịch bản 1 (Luồng chính): Phát hiện chủ đề yếu và nhận gợi ý ôn tập có giải thích

- **Nhân vật:** Nguyễn Minh Khang (Persona 1 – tài khoản `sv02`).
- **Ngữ cảnh:** Tối Chủ nhật tuần 5, Khang vừa làm xong bài kiểm tra của tuần và muốn lên kế hoạch ôn tập cho tuần 6 trước kỳ thi.
- **Mục tiêu:** Xác định chủ đề cần ưu tiên ôn tập nhất, hiểu nguyên nhân và cập nhật kết quả sau khi ôn.

#### Diễn biến từng bước
1. **Đăng nhập (`FR01`):**
   Khang mở StudyLens trên trình duyệt máy tính và đăng nhập bằng tài khoản `sv02`. Hệ thống xác thực thành công và chuyển sang màn hình **Dashboard**.
2. **Xem Dashboard tổng quan (`FR02`):**
   Trên Dashboard, Khang thấy ngay 4 nhóm thông tin chính:
   - Điểm trung bình hiện tại và tiến độ hoàn thành bài (`15/17` bài đã giao đến tuần 5).
   - Thẻ thời gian học (kèm ghi chú *"Dữ liệu thử nghiệm"* theo `NFR07`).
   - Chỉ báo xu hướng gần đây: **Giảm (`−15,0` điểm %)** kèm biểu tượng và nhãn chữ rõ ràng (`NFR11`).
   - Biểu đồ cột so sánh điểm trung bình của 6 chủ đề kèm nhãn phân loại (*Mạnh*, *Trung bình*, *Yếu*). Khang lập tức nhận thấy *Đồ thị* (`25,0%` – Yếu) và *Cây nhị phân* (`45,0%` – Yếu) thấp hơn hẳn *Mảng và chuỗi* (`91,7%` – Mạnh).
3. **Xem chi tiết chủ đề yếu (`FR03`, `FR04`):**
   Khang nhấp vào chủ đề **Đồ thị** để mở màn hình **Chi tiết chủ đề**. Tại đây, hệ thống hiển thị điểm trung bình (`25,0%`), số bài đã làm (`2/2` bài đã giao), tỷ lệ câu trả lời sai, nhãn **Yếu** và bảng lịch sử từng bài làm (tên bài, tuần, điểm quy đổi %, số câu sai, thời điểm làm). Khang nhận ra mình sai rất nhiều ở bài tuần 5.
4. **Xem Gợi ý ôn tập có giải thích (`FR05`, `FR06`, `NFR05`):**
   Khang chuyển sang màn hình **Gợi ý ôn tập**. Hệ thống hiển thị danh sách ưu tiên gồm 3 thẻ gợi ý:
   - **Ưu tiên #1 – Đồ thị** (điểm ưu tiên `66,7`): Kèm 3 lý do kiểm chứng được từ dữ liệu — *điểm trung bình thấp (`25,0%` < 50%)*, *tỷ lệ câu sai cao (≥ 40%)* và *kết quả gần đây có xu hướng giảm*.
   - **Ưu tiên #2 – Cây nhị phân** (điểm ưu tiên `50,7`): Kèm cả 3 lý do tương ứng với số liệu thực tế.
   - **Ưu tiên #3 – Sắp xếp và tìm kiếm** (điểm ưu tiên `49,5`): Dù ở mức *Trung bình* (`65,0%`), hệ thống vẫn giải thích rõ lý do cần chú ý là *tỷ lệ câu sai cao* và *xu hướng giảm*.
   Nhờ có số liệu bằng chứng đi kèm, Khang tin tưởng vào thứ tự ưu tiên và quyết định ôn **Đồ thị** trước, sau đó đến **Cây nhị phân**.
5. **Cập nhật kết quả học tập mới (`FR08`):**
   Sau khi ôn lại lý thuyết và làm lại bài tập tuần 5 của chủ đề *Đồ thị*, Khang mở biểu mẫu cập nhật kết quả, chọn bài tương ứng và nhập điểm mới (ví dụ `7/10`, số câu sai `3`). Hệ thống xác nhận lưu thành công, tự động ghi nhận đây là lần làm gần nhất (`attempt_no` mới) và cập nhật lại điểm trung bình, nhãn chủ đề, biểu đồ Dashboard cũng như danh sách gợi ý.
6. **Đăng xuất (`FR12`):**
   Khang hoàn thành phiên xem và nhấn **Đăng xuất** để kết thúc phiên an toàn trước khi rời máy.

- **Kết quả mong đợi:** Khang chọn được đúng chủ đề cần ôn tập mà không phải tự tổng hợp điểm thủ công; toàn bộ chỉ số và gợi ý tự động cập nhật nhất quán sau khi nhập kết quả mới.

---

### Kịch bản 2 (Theo dõi tiến bộ): So sánh kết quả qua các tuần sau khi ôn tập

- **Nhân vật:** Sinh viên đã ôn tập đều đặn qua nhiều tuần (tương ứng hành vi tài khoản `sv01` hoặc Persona 1 ở tuần tiếp theo).
- **Ngữ cảnh:** Cuối tuần 5, sinh viên muốn đánh giá lại hiệu quả của kế hoạch ôn tập trong suốt 5 tuần qua và kiểm tra xem lần làm lại bài có giúp cải thiện điểm số hay không.
- **Mục tiêu:** Đọc được xu hướng tiến bộ theo tuần và hiểu rõ sự thay đổi giữa hai tuần gần nhất.

#### Diễn biến từng bước
1. **Truy cập màn hình Tiến bộ theo tuần (`FR07`):**
   Từ thanh điều hướng trên Dashboard, sinh viên chọn mục **Tiến bộ theo tuần**.
2. **Quan sát biểu đồ xu hướng và bảng so sánh tuần:**
   - Hệ thống hiển thị biểu đồ đường thể hiện điểm trung bình (%) qua từng tuần có dữ liệu (tuần 1 → tuần 5), có nhãn trục rõ ràng và chú thích số liệu khi di chuột/đọc bảng kèm theo (`NFR11`).
   - Phần tóm tắt xu hướng nêu rõ mức chênh lệch giữa hai tuần gần nhất có dữ liệu (ví dụ với `sv01`: tuần 4 đạt `73,8%`, tuần 5 đạt `83,3%`, chênh lệch **`+9,5` điểm %** → trạng thái **Tăng**).
3. **Kiểm tra tác động của việc làm lại bài (`FR03`):**
   Sinh viên mở lại chủ đề đã từng làm lại bài (lần 1 đạt `50%`, lần 2 đạt `70%`). Lịch sử hiển thị đầy đủ cả 2 lần làm để đối chiếu, đồng thời ghi chú rõ hệ thống chỉ dùng **lần làm gần nhất (`70%`)** để tính điểm trung bình và xu hướng.
4. **Kiểm tra lại mục Gợi ý ôn tập (`FR05`):**
   Khi tất cả các chủ đề đã ổn định và không còn chủ đề nào thỏa điều kiện yếu/sai nhiều/giảm, màn hình Gợi ý hiển thị trạng thái trống tích cực (*"Hiện không có chủ đề nào cần ưu tiên ôn tập"* — `no_topic_needs_review`) thay vì màn hình trắng lỗi.

- **Kết quả mong đợi:** Sinh viên nhìn thấy rõ sự tiến bộ qua từng tuần và nhận được phản hồi tích cực, minh bạch khi tình hình học tập đã cải thiện.

---

### Kịch bản 3 (Trạng thái biên & Dữ liệu thiếu): Xử lý chủ đề chưa có / chưa đủ dữ liệu và kiểm tra lỗi nhập liệu

- **Nhân vật:** Trần Thảo Vy (Persona 2 – tài khoản `sv04`).
- **Ngữ cảnh:** Vy mới tham gia môn học từ tuần 3 nên mới hoàn thành `9/17` bài. Bạn đăng nhập StudyLens để xem tình trạng hiện tại và thử nhập kết quả một bài tập mới.
- **Mục tiêu:** Hiểu đúng trạng thái các chủ đề chưa đủ bài mà không bị nhầm là học yếu, đồng thời nhận được phản hồi rõ ràng nếu nhập liệu sai.

#### Diễn biến từng bước
1. **Nhận diện dữ liệu thiếu trên Dashboard và danh sách chủ đề (`FR02`, `FR04`, `NFR04`, `NFR11`):**
   - Chủ đề **Danh sách liên kết** (0 bài đã làm) hiển thị dấu `—` cùng nhãn chữ **Chưa có dữ liệu** (tuyệt đối không hiển thị `0%` hay nhãn *Yếu*).
   - Chủ đề **Mảng và chuỗi** (`70,0%`, 1 bài) và **Sắp xếp và tìm kiếm** (`75,0%`, 1 bài) hiển thị điểm tham khảo kèm nhãn **Chưa đủ dữ liệu** (vì cần tối thiểu 2 bài để xếp loại Mạnh/Trung bình/Yếu).
2. **Xem Gợi ý ôn tập với dữ liệu một phần (`FR05`, `FR06`):**
   Hệ thống chỉ gợi ý những chủ đề đã đủ dữ liệu và thỏa quy tắc (ví dụ *Đồ thị* và *Ngăn xếp và hàng đợi*), đồng thời không đưa các chủ đề *Chưa có dữ liệu* hoặc *Chưa đủ dữ liệu* vào danh sách cảnh báo yếu.
3. **Xử lý lỗi khi nhập kết quả mới (`FR08`, `NFR08`):**
   Vy mở biểu mẫu nhập kết quả và vô tình nhập điểm `12` cho bài tập có thang điểm tối đa là `10` (hoặc chọn nhầm bài của tuần 6 chưa được giao). Hệ thống từ chối lưu, giữ nguyên dữ liệu cũ và hiển thị thông báo lỗi tiếng Việt cụ thể ngay tại trường bị sai để Vy chỉnh lại thành giá trị hợp lệ và lưu thành công.

- **Kết quả mong đợi:** Người dùng có dữ liệu chưa đầy đủ vẫn hiểu chính xác tình trạng của mình, không bị gây hiểu nhầm giữa *"chưa làm"* và *"0 điểm"*, và không gặp lỗi hệ thống khi nhập nhầm dữ liệu.

---

## 4. Ánh xạ sang Wireframe (`W1-A2`) & Kiểm thử người dùng

### 4.1. Đầu vào thiết kế cho 5 màn hình Wireframe (`W1-A2`)

| Màn hình (`W1-A2`) | Nhiệm vụ chính từ Persona & Kịch bản | Lưu ý thiết kế UX / Accessibility (`NFR01`, `NFR04`, `NFR05`, `NFR11`) |
|---|---|---|
| **1. Đăng nhập** | Xác thực nhanh tài khoản demo (`sv01`–`sv05`), báo lỗi rõ khi sai mật khẩu | Giữ biểu mẫu tối giản; thông báo lỗi rõ ràng nhưng không tiết lộ sai tài khoản hay mật khẩu (`NFR06`) |
| **2. Dashboard** | Tóm tắt 4 chỉ số cốt lõi (điểm TB, tiến độ, xu hướng, thời gian học) + biểu đồ cột theo chủ đề | Phân biệt rõ `Chưa có dữ liệu` với `0%`; gắn nhãn *"Dữ liệu thử nghiệm"* cho thời gian học; nhãn phân loại có cả chữ và màu |
| **3. Chi tiết chủ đề** | Xem điểm, tỷ lệ câu sai, nhãn phân loại, lịch sử các lần làm bài và mở form nhập kết quả mới (`FR08`) | Ghi chú rõ *"Tính theo lần làm gần nhất"*; form nhập kết quả có thông báo lỗi theo từng trường (`NFR08`) |
| **4. Tiến bộ theo tuần** | Biểu đồ đường theo tuần + so sánh chênh lệch 2 tuần gần nhất có dữ liệu | Luôn hiển thị nhãn trục, đơn vị `%`, mũi tên/nhãn chữ (*Tăng / Giảm / Ổn định / Chưa đủ dữ liệu*) |
| **5. Gợi ý ôn tập** | Danh sách chủ đề xếp hạng theo mức độ ưu tiên kèm thẻ lý do giải thích và số liệu bằng chứng | Mỗi thẻ bắt buộc hiển thị lý do cụ thể (`NFR05`); thiết kế sẵn 2 trạng thái rỗng (*Chưa đủ dữ liệu* và *Không có chủ đề cần ôn*) |

### 4.2. Bộ nhiệm vụ kiểm thử khả dụng (Usability Test Tasks) đề xuất
Rút trực tiếp từ 3 kịch bản trên để phục vụ giai đoạn đánh giá người dùng (Mục 8.2 – Báo cáo tuần 1):
1. **Task 1 (Xác định điểm yếu):** Đăng nhập bằng `sv02`, tìm chủ đề yếu nhất và cho biết điểm trung bình cùng số bài đã làm của chủ đề đó.
2. **Task 2 (Đọc lý do gợi ý):** Mở trang *Gợi ý ôn tập*, chọn chủ đề cần ưu tiên số 1 và nêu ít nhất 2 lý do khiến hệ thống đề xuất ôn chủ đề này.
3. **Task 3 (So sánh tiến bộ tuần):** Mở trang *Tiến bộ theo tuần* và cho biết kết quả gần đây đang tăng, giảm hay ổn định so với tuần trước đó (bao nhiêu điểm %).
4. **Task 4 (Cập nhật dữ liệu):** Nhập một kết quả bài làm mới cho chủ đề *Đồ thị* và kiểm tra xem Dashboard/Gợi ý có cập nhật lại chỉ số hay không.
