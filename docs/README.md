# Mục lục tài liệu dự án SkyInspect

Thư mục `docs/` lưu toàn bộ tài liệu kỹ thuật theo quy trình phần mềm của dự án **SkyInspect** (5 thành viên `P1`–`P5`, 15 tuần, 5 cổng kiểm tra tại cuối tuần 2, 4, 8, 11, 13).

> **Nguồn tham chiếu ngoài Git (chỉ đọc cục bộ, KHÔNG commit vào repo):**
> Thư mục `D:\GiThub\XDPM\docs_rieng\` là bản nháp quản lý nội bộ của chủ dự án (chứa kế hoạch phân công 5 người 15 tuần `SkyInspect_Phan_cong_5_nguoi_15_tuan_v2.md` và file nhập Jira `SkyInspect_Jira_Tuan_01_15_v2.csv`). Không sao chép thư mục đó vào kho mã nguồn này.

## Thành viên phụ trách (`P1`–`P5`)

| Mã | Thành viên | Vai trò chính |
|---|---|---|
| `P1` | Dương Đình Kiên | Backend và nghiệp vụ (điều phối tài liệu & tổng hợp báo cáo) |
| `P2` | Nguyễn Huy Đức | Tiếp nhận ảnh và hạ tầng |
| `P3` | Hoàng Minh Tâm | Dữ liệu và YOLO |
| `P4` | Nguyễn Hoàng Khang | RAG và báo cáo |
| `P5` | Đinh Trọng Nghĩa | Web và kiểm thử |

## 1. Danh mục tài liệu và phân công

| Tài liệu | Phụ trách | Tuần viết / cập nhật / chốt | Đường dẫn |
|---|---|---|---|
| Kế hoạch triển khai 8 Epic & MVP | P1 | Đã có (cập nhật xuyên suốt) | [SKYINSPECT_IMPLEMENTATION_PLAN.md](SKYINSPECT_IMPLEMENTATION_PLAN.md) |
| Đề cương yêu cầu SkyInspect | P1 | Đã có (bản gốc tham chiếu) | [requirements/SkyInspect_VI.md](requirements/SkyInspect_VI.md) |
| Yêu cầu người dùng (User Requirements) | P1 | Viết T1–T2 · Chốt T8 | [requirements/user_requirements.md](requirements/user_requirements.md) |
| Đặc tả yêu cầu phần mềm (SRS) | P1 | Viết b1 T2 · Cập nhật T8 · Chốt T15 | [requirements/SRS.md](requirements/SRS.md) |
| Yêu cầu phi chức năng (NFR) | P1, P2 | Viết b1 T2 · Cập nhật T12 · Chốt T15 | [requirements/nfr.md](requirements/nfr.md) |
| Bảng thuật ngữ (Glossary) | P1 | Viết T1–T2 · Cập nhật khi cần | [requirements/glossary.md](requirements/glossary.md) |
| Sơ đồ UML (Use Case, Class, Sequence, Activity) | P1 | Viết b1 T2 · Cập nhật T8 · Chốt T15 | [design/uml/](design/uml/use_case.puml) |
| Sơ đồ thực thể kết hợp (ERD) | P1 | Viết b1 T2 · Cập nhật T9 · Chốt T15 | [design/erd/erd.puml](design/erd/erd.puml) |
| Lược đồ cơ sở dữ liệu (Database Schema) | P1 | Viết T2 · Cập nhật T9 · Chốt T15 | [design/database_schema.md](design/database_schema.md) |
| Kiến trúc tổng thể hệ thống | P1, P2 | Viết T2 · Cập nhật T8 · Chốt T15 | [design/architecture.md](design/architecture.md) |
| Hợp đồng REST API (OpenAPI) | P1, P2, P5 | Viết T2–T3 · Cập nhật T8 · Chốt T11 | [design/api_contract.md](design/api_contract.md) |
| Thiết kế dữ liệu & huấn luyện AI (YOLO) | P3 | Viết T2 · Cập nhật T6, T11 · Chốt T13 | [design/ai_training_design.md](design/ai_training_design.md) |
| Thiết kế pipeline Local RAG | P4 | Viết T2–T3 · Cập nhật T8 · Chốt T12 | [design/rag_pipeline_design.md](design/rag_pipeline_design.md) |
| Luồng màn hình giao diện (UI Flow) | P5 | Viết T1 · Cập nhật T5, T10 · Chốt T14 | [design/ui_flow.md](design/ui_flow.md) |
| Kế hoạch kiểm thử (Test Plan) | P1, P2 | Viết T4 · Cập nhật T8 · Chốt T13 | [test/test_plan.md](test/test_plan.md) |
| Bộ ca kiểm thử (Test Cases) | Cả nhóm | Viết T4–T8 · Cập nhật T12–T13 | [test/test_cases.md](test/test_cases.md) |
| Kết quả đo hiệu năng & Benchmark | P2, P3, P4 | Đo sơ bộ T2 · Khóa số liệu T13 | `docs/test/benchmark/` |
| Báo cáo kiểm thử theo tuần / cổng | P1 | Cập nhật mỗi cổng (T2, T4, T8, T11, T13) | `docs/test/reports/` |
| Hướng dẫn triển khai (Deployment Guide) | P2 | Nháp T2, T8 · Chốt T15 | [ops/deployment_guide.md](ops/deployment_guide.md) |
| Hướng dẫn sử dụng (User Manual) | P5 | Nháp T8 · Chốt T15 | [ops/user_manual.md](ops/user_manual.md) |
| Quy trình chụp ảnh hiện trường | P2, P3 | Bản 0 T4 · Bản 1 T5 · Chốt T14 | [ops/field_protocol_shooting.md](ops/field_protocol_shooting.md) |
| Hướng dẫn gán nhãn dữ liệu | P3 | Bản 0 T1 · Cập nhật T5 · Chốt T12 | [ops/labeling_guideline.md](ops/labeling_guideline.md) |
| Quy trình sao lưu & khôi phục | P2 | Viết T11 · Kiểm chứng T13 · Chốt T15 | [ops/backup_restore.md](ops/backup_restore.md) |
| Biên bản họp tuần & cổng kiểm tra | P1 | Hằng tuần (T1–T15) | [weeklies/templates/weekly_log.md](weeklies/templates/weekly_log.md) |
| Hình ảnh & sơ đồ dùng chung (cho LaTeX) | Cả nhóm | Cập nhật xuyên suốt | `docs/figures/` |

## 2. Cập nhật theo tuần

### Tuần 1–2 · Giai đoạn A: Khởi động từ số 0 (Cổng 1 — cuối Tuần 2)

| Tuần | Mã việc | Phụ trách | Tài liệu / Đầu ra cần hoàn thành | Trạng thái |
|---|---|---|---|---|
| Tuần 1 | `T01-P1` | P1 | Chốt phạm vi, bảng Must/Should/Could, cập nhật `user_requirements.md`, `glossary.md` | Chưa bắt đầu |
| Tuần 1 | `T01-P2` | P2 | So sánh mẫu thiết bị/phương án thu thập ảnh, khung `field_protocol_shooting.md` | Chưa bắt đầu |
| Tuần 1 | `T01-P3` | P3 | Định nghĩa 3 lớp lỗi, kiểm kê dữ liệu công khai, soạn `labeling_guideline.md` bản 0 | Chưa bắt đầu |
| Tuần 1 | `T01-P4` | P4 | Danh mục tài liệu hướng dẫn KB, chốt schema đầu vào/đầu ra trong `rag_pipeline_design.md` | Chưa bắt đầu |
| Tuần 1 | `T01-P5` | P5 | Phác luồng màn hình (`ui_flow.md`) và danh sách trường API ban đầu | Chưa bắt đầu |
| Tuần 2 | `T02-P1` | P1 | Viết `SRS.md` bản 1, `architecture.md`, `erd.puml`, `database_schema.md`, sơ đồ UML cơ bản | Chưa bắt đầu |
| Tuần 2 | `T02-P2` | P2 | Dựng `infra/docker-compose.yml`, CI, đo VRAM máy 4 GB (`docs/test/benchmark/`) | Chưa bắt đầu |
| Tuần 2 | `T02-P3` | P3 | Chuẩn hóa dữ liệu công khai và quy tắc chia tập (`ai_training_design.md`) | Đã có bộ thử, chờ P4 |
| Tuần 2 | `T02-P4` | P4 | Chạy Qwen + `bge-m3` + ChromaDB cục bộ, đo thời gian/bộ nhớ (`docs/test/benchmark/`) | Chưa bắt đầu |
| Tuần 2 | `T02-P5` | P5 | Dựng màn hình đăng nhập & bộ chọn công trình/tường/đợt bằng dữ liệu mẫu | Chưa bắt đầu |

> **Tiêu chí vượt Cổng 1 (cuối Tuần 2):** SRS bản 1, kiến trúc và ERD được nhóm thống nhất; kho mã nguồn, `docker-compose` và CI chạy đạt; đã chốt phương án thu thập ảnh và đo xong VRAM trên máy 4 GB.

## 3. Quy ước hình ảnh dùng chung với LaTeX

- Sơ đồ PlantUML (`*.puml`) xuất ảnh PNG/SVG vào `docs/design/uml/images/` và `docs/design/erd/images/`.
- Hình ảnh minh họa, biểu đồ, ảnh chụp màn hình dùng chung giữa Markdown và báo cáo LaTeX đặt trong `docs/figures/`.
- Tệp `latex/preamble.tex` đã cấu hình `\graphicspath{{figures/}{../docs/figures/}}` để chèn trực tiếp không cần nhân bản ảnh.
- Ảnh mẫu dùng chung: xem [anh_mau/README.md](../anh_mau/README.md)

