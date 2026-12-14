<!-- docs/design/architecture.md — Kiến trúc tổng thể hệ thống SkyInspect -->
<!-- Owner: P1, P2 · Gate: Tuần 2 (Cổng 1), cập nhật Tuần 8 · Trạng thái: skeleton -->

# Kiến trúc tổng thể hệ thống — SkyInspect

> **Phụ trách:** P1 (kiến trúc nghiệp vụ), P2 (hạ tầng & hàng đợi).

## 1. Sơ đồ kiến trúc 5 khối

```mermaid
flowchart LR
    Web[React + Vite Web Dashboard] --> API[FastAPI Backend]
    API --> PG[(PostgreSQL)]
    API --> S3[(MinIO / S3)]
    API --> Redis[(Redis Queue)]
    Redis --> Worker[Celery / RQ Worker]
    Worker --> YOLO[AI Detection Service - YOLO]
    Worker --> RAG[Local RAG - bge-m3 + ChromaDB + Ollama Qwen2.5:3B]
```

## 2. Trách nhiệm từng thành phần (TODO — Tuần 2)

- [ ] Mô tả chi tiết luồng dữ liệu, giao thức giao tiếp và xử lý lỗi/retry.
- [ ] Cập nhật kiến trúc lập lịch hàng đợi sau kết quả đo VRAM trên máy 4 GB (`T02-P2`).
- [ ] Chi tiết nguyên tắc an toàn AI/RAG (schema validator, confidence gate `τ = 0.70`, deterministic severity rules, chỉ upsert dữ liệu đã xác minh).
