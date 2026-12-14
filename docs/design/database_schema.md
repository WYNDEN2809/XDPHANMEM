<!-- docs/design/database_schema.md — Mô tả chi tiết các bảng PostgreSQL và chỉ mục -->
<!-- Owner: P1 · Gate: Tuần 2 (Cổng 1), cập nhật Tuần 9 · Trạng thái: skeleton -->

# Lược đồ cơ sở dữ liệu (Database Schema) — SkyInspect

> **Phụ trách:** P1 · **Tham chiếu ERD:** [erd/erd.puml](erd/erd.puml)

## 1. Danh sách bảng dự kiến

- `users`: tài khoản, mật khẩu băm, vai trò (`operator`, `inspector`, `admin`), trạng thái hoạt động.
- `buildings`: thông tin công trình, địa chỉ, ghi chú.
- `walls`: mặt tường thuộc công trình, cấu hình lưới tọa độ (`grid_rows`, `grid_cols`).
- `inspections`: đợt kiểm tra theo tường, thời điểm, trạng thái tổng thể.
- `images`: ảnh gốc lưu tại MinIO, metadata EXIF/XMP (hoặc cờ thiếu metadata), vị trí ô lưới, trạng thái xử lý (`queued`, `processing`, `completed`, `failed`).
- `detections`: kết quả phát hiện AI (loại lỗi, confidence, bounding box, `model_version`, trạng thái xác nhận/sửa/bác bỏ bởi Inspector).
- `reports`: báo cáo kiểm tra theo đợt, phiên bản trước/sau chỉnh sửa, cờ `ai_generated`, `is_fallback`, `needs_review`, `is_stale`, người phê duyệt.
- `audit_logs`: dấu vết kiểm tra (`actor_id`, `action`, `prompt_version`, `model_version`, `retrieved_context`, `diff`).

## 2. Chi tiết cột & ràng buộc (TODO — Tuần 2)

- [ ] Định nghĩa kiểu dữ liệu, khóa ngoại, index và chiến lược migration bằng Alembic.
- [ ] Bổ sung tách bảng `tracked_defects` khỏi `detections` (kế hoạch Tuần 9 — `T09-P1`).
