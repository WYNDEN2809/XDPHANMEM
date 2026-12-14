# Kiểm thử tích hợp & E2E — SkyInspect (`tests/`)

Thư mục lưu các bộ kiểm thử cấp hệ thống chạy xuyên suốt giữa `backend/`, `ai/`, `rag/` và `frontend/`.

## Phụ trách

- **Cả nhóm** (`P1` điều phối kế hoạch kiểm thử tại [../docs/test/test_plan.md](../docs/test/test_plan.md); `P2` tích hợp pipeline; `P5` Playwright E2E).

## Cấu trúc

- `integration/`: kiểm thử end-to-end luồng `upload → detect → RAG → review → report` và cơ chế retry không trùng lặp.
- `e2e/`: kiểm thử giao diện trình duyệt bằng Playwright cho các vai trò Operator, Inspector, Admin.
- `fixtures/`: dữ liệu JSON mẫu, detection mẫu và ảnh thử nhỏ không chứa thông tin riêng tư (không đặt dataset lớn tại đây).
