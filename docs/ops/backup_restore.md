<!-- docs/ops/backup_restore.md — Quy trình sao lưu và khôi phục PostgreSQL, MinIO và ChromaDB -->
<!-- Owner: P2 · Gate: Tuần 11, kiểm chứng Tuần 13 · Trạng thái: skeleton -->

# Quy trình sao lưu và khôi phục (Backup & Restore) — SkyInspect

> **Phụ trách:** P2

## 1. Thành phần cần sao lưu

1. **PostgreSQL:** `pg_dump` / `pg_restore` toàn bộ lược đồ và bản ghi audit.
2. **MinIO / S3:** đồng bộ bucket ảnh gốc, ảnh chú thích và tệp báo cáo PDF.
3. **ChromaDB:** sao lưu thư mục lưu trữ `chroma_data` và kịch bản tái lập index từ tài liệu + hồ sơ đã xác minh.

## 2. Kịch bản kiểm thử khôi phục (TODO — Tuần 11–13)

- [ ] Ghi lệnh chạy, tần suất sao lưu và kết quả chạy thử khôi phục sạch trên môi trường mới.
