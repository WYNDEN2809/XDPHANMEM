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
| [data/](data/README.md) | Nơi chứa dataset cục bộ (không commit ảnh vào Git); theo dõi `data/README.md` và `data/classes.txt` | `P3`, `P2` | Đọc [data/README.md](data/README.md) |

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

## SkyInspect S01 – P3 | Dữ liệu và YOLO

Đầu vào: T01-P2. Sản phẩm: [classes.txt](data/classes.txt) và ghi chú này.

| ID | Class | Dấu hiệu nhận biết |
|---|---|---|
| 0 | `crack` | Đường nứt hoặc rạn trên bề mặt. |
| 1 | `damp_seepage` | Vùng đổi màu hoặc vệt loang nghi do ẩm/thấm. |
| 2 | `paint_peeling` | Lớp sơn mất hoặc bong, lộ bề mặt bên dưới. |

Giữ nguyên thứ tự ID; thống nhất với [cấu hình YOLO](ai/configs/data.yaml).

### Quan sát ảnh mẫu

| Ảnh | ID dự kiến | Dấu hiệu quan sát trực tiếp |
|---|---|---|
| [01_crack_in_the_wall.jpg](anh_mau/01_crack_in_the_wall.jpg) | 0 | Đường nứt tối, ngoằn ngoèo chạy gần dọc qua các hàng gạch. |
| [02_peeling_paint_bathroom.jpg](anh_mau/02_peeling_paint_bathroom.jpg) | 2 | Nhiều mảng màu xanh bị mất, lộ lớp sáng màu bên dưới. |
| [03_water_stain_wall.jpg](anh_mau/03_water_stain_wall.jpg) | 1 (chưa rõ nguyên nhân) | Các vệt xám kéo dọc trên tường trắng, phù hợp dấu hiệu nghi ẩm/thấm; chưa xác nhận được nguồn nước chỉ từ ảnh. |

### Điểm dễ nhầm cho P4 và P5

Ẩm/thấm (ID 1) có thể đi kèm bong sơn (ID 2). Vùng đổi màu chưa đủ để kết luận bong sơn; cần thấy dấu hiệu mất lớp sơn hoặc mép bong. Vệt bẩn và bóng đổ cũng có thể giống vết ẩm. Nếu không đủ rõ, ghi “chưa rõ”; không tạo thêm ID. P4 không suy diễn nguyên nhân hoặc mức độ từ ảnh; P5 giữ hiển thị trạng thái chưa rõ.

### Kết quả kiểm tra và bàn giao

- [x] Kiểm tra đủ ba lớp và đúng thứ tự; đối chiếu `ai/configs/data.yaml`: PASS.
- [x] Quan sát trực tiếp ba ảnh có trong `anh_mau/`; ghi dấu hiệu ở bảng trên.
- [ ] P2 xác nhận đây là bộ ảnh chung T01-P2 và giải thích ba mã cùng điểm dễ nhầm.
- [ ] Đính kèm liên kết PR sau khi push lên GitHub.
- [ ] P2 kiểm tra lại trước khi chuyển Đã xong.

Bàn giao tiếp: T01-P5, T02-P3. Dự kiến 6 giờ (4 giờ chính, 1 giờ kiểm tra chéo, 1 giờ ghép). Không khoanh ảnh, gán nhãn hoặc huấn luyện YOLO trong S01.


## SkyInspect S02 – P3

[Hồ sơ bàn giao](data/s02/README.md) · [Nguồn và giấy phép](data/s02/sources.csv) · [Kiểm thử](data/s02/TESTS.md)

Bộ thử gồm 12 ảnh, 34 khung, 2 ảnh nền và 11 nhóm nguồn. Lô 02-A có 3 ảnh demo và 17 khung riêng. Lô [02-B của Nguyễn Huy Đức (P2)](data/s02/BATCH_02B.md) có 6 ảnh và 19 khung để đối chiếu riêng. Ảnh 06 trùng cảnh với `s02_014` ở val. Chờ P3 và P4 rà nhãn.
