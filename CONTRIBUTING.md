# Hướng dẫn Đóng góp & Quy ước Làm việc – StudyLens

Tài liệu này quy định quy trình Git, quy ước đặt tên nhánh/commit và nguyên tắc phối hợp giữa hai thành viên (Frontend & Backend) trong dự án **StudyLens**.

---

## 1. Quy ước Nhánh (Branching Strategy)

- **`main`**: Nhánh ổn định, luôn chạy được. Không push trực tiếp lên `main`; mọi thay đổi phải đi qua Pull Request (PR) và được thành viên còn lại review.
- **`develop`** *(hoặc nhánh tích hợp theo tuần)*: Nhánh gom các tính năng đã hoàn thiện trước khi merge vào `main`.
- **`feature/<mã-việc>-<mô-tả-ngắn>`**: Nhánh phát triển cho từng tính năng/nhiệm vụ cụ thể.
  - Ví dụ: `feature/w2-auth-login`, `feature/w2-dashboard-ui`, `feature/w3-recommendations-engine`.
- **`fix/<mô-tả-ngắn>`**: Nhánh sửa lỗi.
- **`docs/<mô-tả-ngắn>`**: Nhánh cập nhật tài liệu thiết kế, đặc tả, báo cáo.

---

## 2. Quy ước Commit (Conventional Commits)

Sử dụng định dạng:

```text
<type>(<scope>): <mô tả ngắn gọn> (<mã công việc nếu có>)
```

- **`type`**:
  - `feat`: Thêm tính năng mới
  - `fix`: Sửa lỗi
  - `docs`: Cập nhật tài liệu (`docs/`, `README.md`, `CONTRIBUTING.md`)
  - `refactor`: Tái cấu trúc mã nguồn (không đổi hành vi)
  - `test`: Thêm hoặc sửa kiểm thử tự động
  - `chore`: Cấu hình công cụ, dependencies, scripts
- **`scope`**: `backend`, `frontend`, `api`, `db`, `design`, `research`, `docs`.
- **Ví dụ**:
  - `feat(frontend): scaffold Vite React TypeScript app with routing, ESLint and Prettier (W1-A3)`
  - `feat(backend): implement POST /auth/login and GET /auth/me (FR01)`
  - `docs(api): update openapi.yaml and example payloads for weekly progress`

---

## 3. Nguyên tắc Phối hợp Bắt buộc

1. **Contract-First API (`docs/03-api/openapi.yaml`)**:
   - Mọi thay đổi về đường dẫn, tham số hoặc cấu trúc JSON của API phải cập nhật `docs/03-api/openapi.yaml` và `docs/03-api/examples/*.json` **trước**, thông báo cho thành viên còn lại, chạy `pytest tests/test_openapi_contract.py` pass rồi mới sửa mã Backend/Frontend.
2. **Đồng bộ Cơ sở dữ liệu (Triple-Sync)**:
   - Khi thay đổi cấu trúc bảng SQLite, phải đồng bộ cả 3 nơi trong cùng một PR: `backend/app/models/`, migration trong `backend/alembic/versions/`, và DDL tham chiếu `docs/03-api/schema.sql`.
   - Không sửa file migration đã được merge vào `main`; luôn tạo revision mới.
3. **Độ chính xác Chỉ số (`NFR03`, `NFR05`)**:
   - Mọi thay đổi công thức tính điểm, nhãn hoặc gợi ý phải cập nhật `docs/03-api/metrics-definition.md` → `backend/tests/reference_metrics.py` → test → `backend/app/analytics/`.
4. **File Cấu hình Backend chỉ dùng ASCII**:
   - Các file `alembic.ini`, `requirements.txt`, `requirements-dev.txt`, `pyproject.toml`, `.env.example`, `.python-version` trong `backend/` chỉ được chứa ký tự ASCII (tiếng Anh) để tránh lỗi mã hóa trên Windows (kiểm tra tự động bởi `test_config_files.py`).
5. **Không commit file nhạy cảm hoặc sinh tự động**:
   - Tuyệt đối không commit `.env`, `backend/data/*.db`, `.venv/`, `node_modules/`, `frontend/dist/`.

---

## 4. Kiểm tra Trước khi Tạo Pull Request

### Đối với Backend (chạy từ `backend/`)
```bash
pytest
ruff check .
ruff format --check .
```

### Đối với Frontend (chạy từ `frontend/`)
```bash
npm run lint
npm run format:check
npm run typecheck
npm run test
npm run build
```

---

## 5. Quy trình Pull Request & Review Chéo

1. Kéo phiên bản mới nhất từ `main` và giải quyết xung đột (nếu có) trước khi mở PR.
2. Điền đầy đủ thông tin theo mẫu tại `.github/pull_request_template.md`, nêu rõ mã công việc (`W2-A1`, `FR05`, ...) và cách kiểm thử.
3. Thành viên còn lại review tối thiểu:
   - Mã nguồn khớp hợp đồng `openapi.yaml` và phạm vi MVP.
   - Các bài kiểm thử tự động và linter đều pass.
   - Không có file rác hoặc thay đổi ngoài phạm vi PR.
4. Sau khi được duyệt (`Approve`), merge PR vào `main` và xóa nhánh feature đã hoàn tất.
