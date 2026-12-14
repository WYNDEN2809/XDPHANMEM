# Backend API & Workers — SkyInspect (`backend/`)

Dịch vụ backend nền tảng viết bằng **Python + FastAPI + Pydantic + SQLAlchemy + Alembic**, kết nối PostgreSQL, MinIO (S3-compatible) và hàng đợi Redis/Celery.

## Phụ trách

- **P1:** Xác thực JWT, phân quyền RBAC (`operator`, `inspector`, `admin`), CRUD công trình/tường/đợt, quản lý phát hiện, báo cáo và audit log.
- **P2:** Tiếp nhận ảnh đơn/lô, trích xuất EXIF/XMP, lưu MinIO, hàng đợi Redis/Celery, xuất PDF.

## Bắt đầu từ đâu (từ Tuần 2–3)

1. Tham khảo lược đồ dữ liệu tại [../docs/design/database_schema.md](../docs/design/database_schema.md) và hợp đồng API tại [../docs/design/api_contract.md](../docs/design/api_contract.md).
2. Sao chép `.env.example` ở thư mục gốc thành `.env` và điền thông tin PostgreSQL/MinIO/Redis/JWT.
3. Tạo môi trường ảo Python cục bộ (không commit `.venv/`) và cài đặt phụ thuộc theo `requirements.txt` / `requirements-dev.txt` hoặc `pyproject.toml` khi bắt đầu lập trình.
4. Chạy migration với Alembic (`migrations/`), khởi động FastAPI từ `app/main.py` và kiểm thử với `pytest` + `ruff`.

## Cấu trúc thư mục

- `app/core/`: cấu hình, bảo mật JWT, logging, dependency injection.
- `app/api/v1/endpoints/`: các router REST API theo tài nguyên.
- `app/models/`: định nghĩa bảng SQLAlchemy.
- `app/schemas/`: lược đồ Pydantic vào/ra tương ứng với models.
- `app/services/`: nghiệp vụ upload, metadata EXIF/XMP, severity rules, báo cáo, audit, lưu trữ MinIO, hàng đợi Redis.
- `app/db/`: session và base SQLAlchemy.
- `app/workers/`: cấu hình Celery và các tác vụ nền (`detection`, `embedding`, `report`).
- `migrations/`: lịch sử migration Alembic.
- `scripts/`: script khởi tạo dữ liệu mẫu (`seed_data.py`) và tài khoản quản trị (`create_admin.py`).
