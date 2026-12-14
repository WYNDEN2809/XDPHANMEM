<!-- docs/design/api_contract.md — Hợp đồng REST API giữa Frontend và Backend -->
<!-- Owner: P1, P2, P5 · Gate: Tuần 2–3, cập nhật Tuần 8 · Trạng thái: skeleton -->

# Hợp đồng REST API (API Contract) — SkyInspect

> **Phụ trách:** P1 (nghiệp vụ/RBAC), P2 (upload/job), P5 (đối soát trường phía UI).
> **Tiền tố mặc định:** `/api/v1` · **Tài liệu sinh tự động:** OpenAPI/Swagger tại `/docs` khi chạy FastAPI.

## 1. Nhóm endpoint chính

| Nhóm | Tiền tố | Vai trò được phép | Phụ trách |
|---|---|---|---|
| Xác thực | `/api/v1/auth` | Công khai / đã đăng nhập | P1 |
| Người dùng | `/api/v1/users` | Admin | P1 |
| Công trình | `/api/v1/buildings` | Operator, Inspector, Admin | P1 |
| Tường / Mặt ngoài | `/api/v1/walls` | Operator, Inspector, Admin | P1 |
| Đợt kiểm tra | `/api/v1/inspections` | Operator, Inspector, Admin | P1 |
| Tải ảnh & metadata | `/api/v1/images` | Operator, Inspector, Admin | P2 |
| Phát hiện & rà soát | `/api/v1/detections` | Inspector, Admin (xem: Operator) | P1, P3 |
| Báo cáo & xuất PDF | `/api/v1/reports` | Inspector, Admin | P1, P4, P2 |
| Kho tri thức (KB) | `/api/v1/knowledge-base` | Admin (xem nguồn: Inspector) | P4, P1 |
| Quản trị & Audit | `/api/v1/admin` | Admin | P1 |

## 2. Chi tiết Request / Response Schema (TODO — Tuần 2–3)

- [ ] Chuẩn hóa format lỗi chung (`code`, `message`, `details`).
- [ ] Chốt payload từng endpoint và đồng bộ với OpenAPI từ `backend/app/api/v1/`.
