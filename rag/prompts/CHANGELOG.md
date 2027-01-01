<!-- rag/prompts/CHANGELOG.md — Nhật ký phiên bản câu lệnh bắt buộc cho Audit Trail -->
<!-- Owner: P4 · Gate: Tuần 1–15 · Trạng thái: active -->

# Prompt Version Changelog

Mọi chỉnh sửa câu lệnh trong `rag/prompts/` phải ghi rõ phiên bản, ngày thay đổi, lý do và kết quả kiểm thử để truy vết trong `audit_logs` và báo cáo thực nghiệm.

| Phiên bản | Ngày | Tệp thay đổi | Mô tả thay đổi | Người sửa | Ghi chú kiểm thử |
|---|---|---|---|---|---|
| `v0.2.0` | 2027-01-01 | `report_vi.md` | Tách hướng dẫn cho hai trạng thái đo. Giới hạn trích dẫn theo nhóm và mục trong top 5. Dùng độ tin cậy định tính theo lược đồ T02-P4. | P4 | [Hai truy vấn qua Ollama](../examples/query_results.json) đều đạt lược đồ và khớp các mã nguồn mẫu. |
| `v0.1.0` | 2026-12-13 | `report_vi.md`, `report_en.md` | Khởi tạo khung prompt và schema 4 trường bắt buộc | P4 (skeleton) | Chưa chạy thực nghiệm |
