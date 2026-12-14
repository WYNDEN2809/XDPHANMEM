-- infra/init-scripts/01_create_db.sql — Khởi tạo extension và cơ sở dữ liệu ban đầu cho PostgreSQL
-- Owner: P1, P2 · Gate: Tuần 2 · Trạng thái: skeleton

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
-- TODO (P1, Tuần 2): Bổ sung extension cần thiết; lược đồ bảng chính quản lý qua Alembic migrations.
