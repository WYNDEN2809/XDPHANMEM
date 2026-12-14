<!-- docs/design/ui_flow.md — Luồng màn hình và danh sách trường API phía Web -->
<!-- Owner: P5 · Gate: Tuần 1–2, cập nhật Tuần 5 & Tuần 10 · Trạng thái: skeleton -->

# Thiết kế luồng giao diện người dùng (UI Flow) — SkyInspect

> **Phụ trách:** P5 · **Thư mục mã nguồn:** `frontend/`

## 1. Luồng màn hình theo vai trò

- **Chung:** Đăng nhập (`Login`) → Trang tổng quan (`Dashboard`).
- **Operator:** Chọn Công trình / Tường / Đợt → Tải ảnh đơn hoặc lô (`UploadPage`) → Theo dõi hàng đợi xử lý (`ProcessingStatus`) → Xem ảnh gốc & metadata EXIF/XMP.
- **Inspector:** Hàng đợi rà soát (`ReviewQueue`) → Chi tiết rà soát ảnh chú thích & bounding box (`ReviewDetail`: xác nhận/sửa/bác bỏ, chỉnh nháp báo cáo, phê duyệt) → So sánh lịch sử theo thời gian (`CompareHistory`) → Xem & xuất PDF (`ReportDetail`, `ReportExport`).
- **Admin:** Quản lý người dùng & vai trò (`UserRoles`), danh mục lỗi (`DefectCategories`), cấu hình ngưỡng (`ThresholdConfig`), kho tri thức (`KnowledgeBase`), nhật ký kiểm tra (`AuditLog`).

## 2. Trạng thái giao diện bắt buộc (TODO — Tuần 1–5)

- [ ] Gắn nhãn trực quan phân biệt: nội dung AI tạo, kết quả fallback, cờ `needs_review` và kết luận đã phê duyệt.
- [ ] Phác wireframe/sơ đồ luồng màn hình và đối soát danh sách trường API với P1 (`T01-P5`).
