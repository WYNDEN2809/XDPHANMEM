# SkyInspect — XDPHANMEM

> **Đề tài:** SkyInspect – Hệ thống phát hiện và báo cáo khuyết tật tường công trình từ ảnh với AI Detection (YOLO) và Local RAG (`bge-m3` + ChromaDB + Ollama/`qwen2.5:3b`).
> **Quản lý công việc:** Jira project `SKYIN` · **Quy mô:** 5 thành viên (`P1`–`P5`), 15 tuần, 5 cổng kiểm tra (Tuần 2, 4, 8, 11, 13).

## Tổng quan

SkyInspect hỗ trợ kiểm tra khuyết tật bề mặt tường công trình theo 3 nhóm chính:
- **Crack** (vết nứt)
- **Damp / Seepage** (ẩm, thấm nước)
- **Paint Peeling** (bong tróc sơn)

Hệ thống là công cụ **hỗ trợ ra quyết định** cho kỹ sư kiểm tra (Inspector), không thay thế kết luận kiểm định chính thức. Mọi kết quả AI/RAG đều trải qua kiểm tra lược đồ, ngưỡng độ tin cậy (`τ = 0.70`), quy tắc xác định mức độ độc lập với LLM, bước rà soát/phê duyệt của con người và lưu vết kiểm tra (audit trail).

## Nhóm thực hiện

| Mã | Thành viên | Vai trò chính | Phạm vi phụ trách trong repo |
|---|---|---|---|
| `P1` | Dương Đình Kiên | Backend và nghiệp vụ | `backend/` (xác thực, nghiệp vụ, audit), `docs/` (SRS, UML, ERD), tổng hợp `latex/` |
| `P2` | Nguyễn Huy Đức | Tiếp nhận ảnh và hạ tầng | `backend/` (upload, EXIF, MinIO, Redis/Celery), `infra/`, `.github/workflows/` |
| `P3` | Hoàng Minh Tâm | Dữ liệu và YOLO | `ai/`, `data/`, `docs/ops/labeling_guideline.md`, `docs/design/ai_training_design.md` |
| `P4` | Nguyễn Hoàng Khang | RAG và báo cáo | `rag/`, `docs/design/rag_pipeline_design.md` |
| `P5` | Đinh Trọng Nghĩa | Web và kiểm thử | `frontend/`, `tests/e2e/`, `docs/design/ui_flow.md`, `docs/ops/user_manual.md` |

## Cấu trúc kho mã nguồn

| Thư mục | Vai trò | Phụ trách chính | Bắt đầu từ đâu |
|---|---|---|---|
| [docs/](docs/README.md) | Tài liệu yêu cầu (SRS), thiết kế (UML, ERD, API), kiểm thử, vận hành và biên bản tuần | `P1` (điều phối), cả nhóm | Đọc [docs/README.md](docs/README.md) |
| [latex/](latex/README.md) | Báo cáo đồ án tổng hợp dạng LaTeX (tách biệt template trường tại `latex/template/`) | Cả nhóm (`P1` tổng hợp) | Đọc [latex/README.md](latex/README.md) |
| [backend/](backend/README.md) | Dịch vụ API FastAPI, xác thực JWT/RBAC, PostgreSQL, MinIO, Redis/Celery worker | `P1` (nghiệp vụ/quyền), `P2` (upload/storage/queue) | Đọc [backend/README.md](backend/README.md) |
| [ai/](ai/README.md) | Chuẩn bị dữ liệu, kiểm tra chất lượng ảnh, huấn luyện YOLO, inference service & đánh giá | `P3` | Đọc [ai/README.md](ai/README.md) |
| [rag/](rag/README.md) | Pipeline Local RAG (`bge-m3`, ChromaDB, Ollama `qwen2.5:3b`), prompt version, confidence gate, severity rules | `P4` | Đọc [rag/README.md](rag/README.md) |
| [frontend/](frontend/README.md) | Giao diện web React + Vite + TailwindCSS + shadcn/ui cho Operator, Inspector và Admin | `P5` | Đọc [frontend/README.md](frontend/README.md) |
| [infra/](infra/README.md) | Docker Compose, Dockerfile, cấu hình Ollama/Nginx, script khởi chạy cho máy VRAM ≥ 4 GB | `P2` | Đọc [infra/README.md](infra/README.md) |
| [tests/](tests/README.md) | Kiểm thử tích hợp end-to-end (upload → detect → RAG → review → report) và Playwright E2E | Cả nhóm | Đọc [tests/README.md](tests/README.md) |
| [data/](data/README.md) | Nơi chứa dataset cục bộ (không commit ảnh vào Git); chỉ theo dõi `data/README.md` | `P3`, `P2` | Đọc [data/README.md](data/README.md) |

## Kiến trúc công nghệ

- **Frontend:** ReactJS, Vite, Tailwind CSS, shadcn/ui, React Query
- **Backend API:** Python, FastAPI, Pydantic, SQLAlchemy, Alembic
- **Cơ sở dữ liệu & Lưu trữ:** PostgreSQL, MinIO (S3-compatible), Redis + Celery/RQ
- **AI Detection:** PyTorch, họ mô hình YOLO
- **Local RAG:** `bge-m3` (embedding), ChromaDB (vector store), Ollama + `qwen2.5:3b` (`Q4_K_M`)
- **Hạ tầng & CI:** Docker Compose, GitHub Actions

## Khởi động nhanh (dự kiến từ Tuần 2)

1. Sao chép tệp cấu hình mẫu và điền giá trị nội bộ (không commit `.env`):
   ```bash
   cp .env.example .env
   cp infra/.env.example infra/.env
   ```
2. Xem hướng dẫn dựng môi trường cục bộ bằng Docker Compose tại [infra/README.md](infra/README.md).
3. Đọc quy ước nhánh, commit và Definition of Done tại [CONTRIBUTING.md](CONTRIBUTING.md) trước khi mở Pull Request.

## Tài liệu quan trọng

- [Kế hoạch triển khai tổng thể](docs/SKYINSPECT_IMPLEMENTATION_PLAN.md)
- [Đề cương yêu cầu SkyInspect](docs/requirements/SkyInspect_VI.md)
- [Mục lục tài liệu dự án](docs/README.md)
- [Quy ước đóng góp & Definition of Done](CONTRIBUTING.md)
- [Lịch sử thay đổi](CHANGELOG.md)
## SkyInspect S01 – P3 | Data and YOLO

### Công việc thực hiện

- Chuẩn hóa danh sách 3 lớp khuyết tật.
- Bổ sung dấu hiệu nhận diện vào README.md.
- Ghi chú trường hợp dễ nhầm cho P4 và P5.

### Class mapping

- 0: crack – Nứt.
- 1: dampness – Ẩm hoặc thấm.
- 2: paint_peeling – Bong sơn.

### Kiểm tra

- [ ] Kiểm tra thứ tự và số lượng lớp.
- [ ] Quan sát bộ ảnh chung.
- [ ] Ghi nhận dấu hiệu thực tế.
- [ ] P2 giải thích được ba mã lớp.
- [ ] P2 xác nhận trường hợp dễ nhầm.

### Phạm vi

Không thực hiện gán nhãn hoặc huấn luyện YOLO trong Sprint S01.

### Reviewer

P2 – Kiểm tra chéo.

### Bàn giao tiếp

T01-P5, T02-P3.

### Dấu hiệu nhận diện

- Class 0 (crack): Đường nứt hoặc rạn trên bề mặt.
- Class 1 (dampness): Vết loang hoặc vùng đổi màu.
- Class 2 (paint_peeling): Lớp sơn bong tróc hoặc phồng rộp.

### Trường hợp dễ nhầm cho P4 và P5

Tường bị ẩm hoặc thấm có thể đồng thời xuất hiện
hiện tượng bong sơn.

Cần phân biệt vùng đổi màu với vùng sơn bị bong tróc.
Nếu không đủ thông tin từ ảnh, ghi nhận là chưa rõ.

### Kết quả quan sát ảnh mẫu

| Ảnh | Class dự kiến | Quan sát thực tế |
|---|---|---|
| 01_crack_in_the_wall.jpg | 0 | Chờ kiểm tra |
| 02_peeling_paint_bathroom.jpg | 2 | Chờ kiểm tra |
| 03_water_stain_wall.jpg | 1 | Chờ kiểm tra |
