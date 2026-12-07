# Kết quả Kiểm thử Hồi quy Sau Đóng băng M4 & Biên bản Review Chéo PR Tuần 5 (W5-C5 & W5-C6)

> Công việc **W5-C5 & W5-C6** · Người thực hiện: Thành viên 3 (Analytics + Kiểm thử) · Ngày: `2026-12-06`
> Mục tiêu: Chạy kiểm thử hồi quy toàn hệ thống sau mốc đóng băng tính năng `M4`, xác nhận `NFR03` không lệch bản tham chiếu, và review chéo PR của Thành viên 1 (Frontend) & Thành viên 2 (Backend).

---

## 1. Kết quả kiểm thử hồi quy sau đóng băng M4 (`W5-C5`)

| Hạng mục kiểm thử | Lệnh thực thi | Kết quả | Trạng thái |
|---|---|---|---|
| **Backend — Toàn bộ Pytest** | `pytest -q` (trong `backend/`) | **244 passed, 0 failed** (`38,35s`) | **ĐẠT** |
| **Backend — Analytics ↔ Tham chiếu (`NFR03`)** | `test_metrics.py`, `test_recommender.py`, `test_reference_metrics.py` | **98/98 passed** (0 sai lệch trên `sv01`–`sv05` & mọi ca biên) | **ĐẠT** |
| **Backend — Hợp đồng OpenAPI 3.1** | `test_openapi_contract.py` | **15/15 passed** (khớp 11/11 route & 16/16 file JSON mẫu) | **ĐẠT** |
| **Backend — Lint & Format** | `ruff check .` & `ruff format --check .` | **0 lỗi** (77 file đạt chuẩn) | **ĐẠT** |
| **Frontend — TypeScript** | `npm run typecheck` | **0 lỗi** | **ĐẠT** |
| **Frontend — ESLint & Prettier** | `npm run lint` & `npm run format:check` | **0 lỗi, 0 cảnh báo** | **ĐẠT** |
| **Frontend — Vitest** | `npm run test` | **10 test files / 56 tests passed** | **ĐẠT** |
| **Frontend — Build Production** | `npm run build` (`tsc --noEmit && vite build`) | **Thành công** (`6,19s`, `dist/index.html` + assets) | **ĐẠT** |
| **Đồng bộ Mock ↔ OpenAPI Examples** | So sánh `frontend/src/mocks/**/*.json` ↔ `docs/03-api/examples/*.json` | **16/16 file khớp 100%, 0 sai lệch** | **ĐẠT** |

### Ghi chú về `FR11`
- Nhóm đã chính thức **cắt `FR09`, `FR10`, `FR11`** trước mốc đóng băng `M4` (ghi nhận tại [`docs/01-requirements/mvp-scope.md`](../01-requirements/mvp-scope.md) mục 7). Do đó không phát sinh endpoint hay test tính năng cho `FR11`; bài test `test_every_mvp_requirement_is_covered_by_an_endpoint` tiếp tục bảo vệ ranh giới phạm vi (xác nhận `FR09`/`FR10`/`FR11` không tồn tại trong `openapi.yaml`).

---

## 2. Nhận xét Review chéo PR — Phần Thành viên 1 (UI/UX + Frontend) (`W5-C6`)

**Phạm vi rà soát:** PR `#9` (`frontend`), commit `c2c2e33`, `frontend/src/pages/LoginPage.tsx`, `frontend/src/context/AuthContext.tsx`, `frontend/src/pages/TopicDetailPage.tsx`, `frontend/src/components/dashboard/ResultEntryForm.tsx`, `frontend/src/mocks/`, và `docs/05-testing/nfr04-nfr11-audit.md`.

### Các điểm đạt tốt (đã xử lý đủ 3/3 nhận xét từ Tuần 4)
1. **Hoàn thiện luồng xác thực (`FR01`, `FR12`, `NFR06`)**: `LoginPage.tsx` đã có biểu mẫu đầy đủ, kiểm tra rỗng trước khi gọi API, hiển thị `AlertBanner` lỗi chuẩn và gắn nhãn `DataSourceTag` (*"Dữ liệu thử nghiệm"*, `NFR07`). `AuthContext.tsx` gọi `POST /auth/logout`, xóa sạch cache TanStack Query (`queryClient.clear()`) và điều hướng về `/login` (`replace: true`), chặn nút Back xem lại dữ liệu cũ.
2. **Hoàn thiện nhập kết quả bài làm (`FR08`)**: `TopicDetailPage.tsx` đã tích hợp `ResultEntryForm` kèm `useCreateResult`, kiểm tra phía client và làm mới toàn bộ truy vấn liên quan sau khi lưu.
3. **Chất lượng mã & tiếp cận (`NFR11`)**: `56/56` test Vitest xanh, `typecheck`/`lint`/`format:check` sạch tuyệt đối, `16/16` mock khớp 100% `docs/03-api/examples/`, và biên bản `nfr04-nfr11-audit.md` ghi rõ bảng độ tương phản WCAG AA cùng 5 bản sửa tiếp cận bàn phím/biểu đồ.

### Góp ý nhỏ (không chặn mốc M4)
- Khi chạy `npm run build`, Vite báo cảnh báo chunk JS chính (`778 kB`) vượt mốc mặc định `500 kB` do gói `recharts`. Đây không phải lỗi chức năng và không ảnh hưởng demo cục bộ; nếu còn thời gian sau M5 có thể cấu hình `build.rollupOptions.output.manualChunks` cho `recharts` (không bắt buộc sửa trong giai đoạn đóng băng M4).

---

## 3. Nhận xét Review chéo PR — Phần Thành viên 2 (Backend + API) (`W5-C6`)

**Phạm vi rà soát:** PR `#8` (`backend`), PR `#11`, các commit `1de0f94`, `eec2551`, `docs/03-api/openapi.yaml`, `scripts/reset-db.sh`/`.ps1`, `scripts/setup.sh`, `backend/app/services/results.py`, `backend/app/core/config.py`, `backend/tests/test_auth.py`, `backend/tests/test_reliability.py`, và `docs/06-report/technical-architecture-chapter.md`.

### Các điểm đạt tốt
1. **Chốt hợp đồng API bản cuối (`W5-B3`)**: `docs/03-api/openapi.yaml` đã nâng lên bản chính thức `0.1.0`, đồng bộ mô tả `POST /auth/logout` theo cơ chế thu hồi `jti` thực tế; `test_openapi_contract.py` siết chặt kiểm tra đúng **11/11** route và đạt `15/15`.
2. **Tăng cường bảo mật & độ tin cậy (`W5-B4`, `W5-B6`)**:
   - Đã bổ sung kiểm thử chặn `401` trên đủ 9/9 endpoint bảo vệ (gồm cả tấn công JWT `alg=none`), cấm `SECRET_KEY` mặc định ở `production`, cô lập dữ liệu khi `POST /results`, và kiểm thử từ chối dữ liệu sai không làm hỏng DB.
   - Bản sửa lỗi ngày lịch không hợp lệ (`2026-02-31`, `2026-13-01`) tại `backend/app/services/results.py` chuyển từ `500` sang `422 validation_error` rất thiết thực; bổ sung CORS cổng `4173` hỗ trợ chạy bản `vite preview`.
3. **Đóng gói demo & Usability Test (`W5-B2`, `W5-B5`, `W5-B7`)**: Script một lệnh `scripts/reset-db.sh` và `scripts/reset-db.ps1` hoạt động ngay cả khi `uvicorn` đang mở; `scripts/setup.sh` chạy lại nhiều lần không lỗi nhờ `--reset`; bản nháp chương kỹ thuật `docs/06-report/technical-architecture-chapter.md` đầy đủ 5 phần theo phân công.

### Góp ý nhỏ (không chặn mốc M4)
- Lưu ý không commit file DB cục bộ `backend/data/studylens.db` (hiện vẫn hiện `M` trong `git status` nếu đã từng được theo dõi trước đó — cần giữ sạch khi gắn tag M4).

---

## 4. Kết luận chung trước mốc đóng băng M4
- **Phê duyệt (Approved)** cả hai nhánh Frontend và Backend cho mốc đóng băng tính năng **M4**.
- Toàn bộ **300 bài kiểm thử tự động** (`244` Backend + `56` Frontend), linter/formatter và build production đều xanh. Từ thời điểm gắn tag `M4`, nhóm chuyển sang chế độ **chỉ sửa lỗi nghiêm trọng** (nếu phát sinh trong các lượt Usability Test thực tế) và tập trung thu thập dữ liệu đánh giá + viết báo cáo cuối kỳ.
