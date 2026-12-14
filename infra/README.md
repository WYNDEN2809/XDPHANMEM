# Hạ tầng & Triển khai cục bộ — SkyInspect (`infra/`)

Thư mục cấu hình Docker Compose, Dockerfile, Ollama (`qwen2.5:3b` Q4_K_M), Nginx reverse proxy và kịch bản khởi chạy cho máy có GPU NVIDIA VRAM ≥ 4 GB.

## Phụ trách

- **P2:** Dựng hạ tầng Docker Compose (Tuần 2), đo VRAM 4 GB, tối ưu hàng đợi tuần tự và hướng dẫn triển khai ngoại tuyến (Tuần 11–15).

## Bắt đầu từ đâu (từ Tuần 2)

1. Sao chép `.env.example` thành `.env` (không commit `.env`) và điền các biến cơ sở dữ liệu/MinIO/Redis/JWT/Ollama.
2. Tham khảo hướng dẫn triển khai tại [../docs/ops/deployment_guide.md](../docs/ops/deployment_guide.md).
3. Chạy `infra/run.ps1` (Windows) hoặc `infra/run.sh` (Linux/macOS) sau khi hoàn thiện cấu hình ở Tuần 2.

## Thành phần dịch vụ trong `docker-compose.yml`

- `postgres`: cơ sở dữ liệu quan hệ PostgreSQL (`init-scripts/01_create_db.sql`).
- `minio`: kho lưu trữ đối tượng S3-compatible (`init-scripts/02_minio_bucket.sh`).
- `redis`: hàng đợi tác vụ bất đồng bộ.
- `ollama`: máy chủ suy luận LLM cục bộ (`qwen2.5:3b` lượng tử hóa `Q4_K_M`).
- `backend`, `worker`: FastAPI API và Celery/RQ worker.
- `ai`: dịch vụ suy luận YOLO độc lập.
- `frontend`: giao diện React + Vite qua Nginx.
