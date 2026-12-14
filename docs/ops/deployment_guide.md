<!-- docs/ops/deployment_guide.md — Hướng dẫn triển khai cục bộ và ngoại tuyến -->
<!-- Owner: P2 · Gate: Tuần 2 (nháp), Tuần 15 (chốt) · Trạng thái: skeleton -->

# Hướng dẫn triển khai (Deployment Guide) — SkyInspect

> **Phụ trách:** P2 · **Thư mục hạ tầng:** `infra/`

## 1. Yêu cầu hệ thống dự kiến

- Hệ điều hành: Windows 11 (WSL2/Docker Desktop) hoặc Linux.
- GPU NVIDIA với VRAM ≥ 4 GB (CUDA) cho suy luận cục bộ YOLO + Ollama (`qwen2.5:3b` Q4_K_M) + `bge-m3`.
- Docker & Docker Compose.

## 2. Nội dung cần hoàn thiện (TODO — Tuần 2, 11, 15)

- [ ] Hướng dẫn cấu hình `.env` từ `.env.example` và khởi chạy bằng `infra/run.ps1` hoặc `infra/run.sh`.
- [ ] Hướng dẫn pre-pull model Ollama và vận hành ngoại tuyến (không cần Internet).
- [ ] Xử lý sự cố thường gặp (OOM VRAM 4 GB, lỗi kết nối MinIO/PostgreSQL/ChromaDB).
