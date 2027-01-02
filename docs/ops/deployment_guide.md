<!-- docs/ops/deployment_guide.md — Hướng dẫn triển khai cục bộ và ngoại tuyến -->
<!-- Owner: P2 · Gate: Tuần 2 (nháp), Tuần 15 (chốt) · Trạng thái: nháp S02 -->

# Hướng dẫn triển khai (Deployment Guide) — SkyInspect

> **Phụ trách:** P2 · **Thư mục hạ tầng:** `infra/`

## 1. Yêu cầu hệ thống dự kiến

- Hệ điều hành: Windows 11 (WSL2/Docker Desktop) hoặc Linux.
- GPU NVIDIA với VRAM ≥ 4 GB (CUDA) cho suy luận cục bộ YOLO + Ollama (`qwen2.5:3b` Q4_K_M) + `bge-m3`.
- Docker & Docker Compose.

## 2. Máy tham chiếu (đo ngày 2026-12-25)

| Hạng mục | Giá trị |
|---|---|
| Hệ điều hành | Windows 11 (bản 10.0.26300) |
| GPU | NVIDIA GeForce RTX 4060 Laptop GPU, khoảng 8 GB VRAM |
| RAM | 16 GB |
| Ổ đĩa | Ổ C: 473 GB, còn trống khoảng 20 GB |
| Docker Desktop | 4.103.0 (WSL 2, WSL 3.0.5) |

Lưu ý: yêu cầu tối thiểu của dự án là VRAM 4 GB; máy tham chiếu có nhiều hơn mức này. Ổ đĩa còn ít chỗ trống, nên chỉ chạy `postgres` và `minio` ở giai đoạn này.

## 3. Khởi động PostgreSQL và MinIO (Sprint S02)

Chỉ khởi động hai dịch vụ cần thiết, không chạy toàn bộ `docker compose up`.

1. Cài và mở Docker Desktop, chờ biểu tượng "Engine running" (màu xanh).
   - Nếu cài lỗi "Virtual Machine Platform": chạy `wsl --install` trong PowerShell quản trị, khởi động lại máy, rồi cài lại Docker Desktop bằng quyền quản trị (All-users).
2. Tạo tệp cấu hình (không commit `infra/.env`):
   ```
   copy infra\.env.example infra\.env
   ```
3. Mở `infra\.env` và điền ít nhất các biến sau (mật khẩu tự đặt, MinIO tối thiểu 8 ký tự):
   ```
   POSTGRES_HOST=localhost
   POSTGRES_PORT=5432
   POSTGRES_DB=skyinspect
   POSTGRES_USER=skyinspect
   POSTGRES_PASSWORD=<tự đặt>
   MINIO_ENDPOINT=localhost:9000
   MINIO_ROOT_USER=<tự đặt>
   MINIO_ROOT_PASSWORD=<tự đặt, >= 8 ký tự>
   MINIO_BUCKET_IMAGES=skyinspect-images
   MINIO_BUCKET_REPORTS=skyinspect-reports
   MINIO_USE_SSL=false
   ```
4. Khởi động hai dịch vụ:
   ```
   cd infra
   docker compose up -d postgres minio
   docker compose ps
   ```
   Cả hai dịch vụ phải ở trạng thái `Up`.
5. Dừng và khởi động lại (dữ liệu vẫn còn):
   ```
   docker compose down
   docker compose up -d postgres minio
   ```
   Không dùng `docker compose down -v`, vì lệnh này xóa dữ liệu.

## 4. Kiểm tra hoạt động

- **PostgreSQL:**
  ```
  docker compose exec postgres psql -U skyinspect -d skyinspect -c "\dx"
  ```
  Kết quả phải có extension `uuid-ossp` (do `init-scripts/01_create_db.sql` tạo).
- **MinIO:** mở `http://localhost:9001`, đăng nhập bằng `MINIO_ROOT_USER` và `MINIO_ROOT_PASSWORD` trong `.env`.
- **Bucket:** `init-scripts/02_minio_bucket.sh` hiện mới là bản khung và chưa được compose chạy. Tạm thời tạo tay hai bucket `skyinspect-images` và `skyinspect-reports` trong giao diện MinIO (Buckets, Create Bucket). Bucket vẫn còn sau khi khởi động lại.

## 5. Ghi chú về ảnh Docker của MinIO

Ảnh `minio/minio:latest` không còn tải được từ Docker Hub (lỗi `pull access denied`). Trong `infra/docker-compose.yml`, dịch vụ `minio` đã đổi sang `pgsty/silo:latest`, một bản fork của MinIO dùng cùng biến `MINIO_ROOT_USER`, `MINIO_ROOT_PASSWORD` và cùng cổng 9000/9001. Cần P1 xác nhận lựa chọn này; nếu nhóm chọn ảnh khác thì chỉ cần sửa dòng `image:`.

## 6. Nội dung cần hoàn thiện (TODO — Tuần 11, 15)

- [ ] Thêm `healthcheck` cho `postgres` và `minio` trong `docker-compose.yml`.
- [ ] Tự động tạo bucket bằng `02_minio_bucket.sh` (MinIO Client).
- [ ] Hướng dẫn cấu hình `.env` đầy đủ và khởi chạy bằng `infra/run.ps1` hoặc `infra/run.sh`.
- [ ] Hướng dẫn pre-pull model Ollama và vận hành ngoại tuyến (không cần Internet).
- [ ] Xử lý sự cố thường gặp (OOM VRAM 4 GB, lỗi kết nối MinIO/PostgreSQL/ChromaDB).