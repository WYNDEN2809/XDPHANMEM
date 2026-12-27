# Local RAG Reporting Pipeline — SkyInspect (`rag/`)

Mô-đun nghiên cứu và lập báo cáo khuyết tật cục bộ bằng **bge-m3 + ChromaDB + Ollama (`qwen2.5:3b` Q4_K_M)** kèm kiểm soát đầu ra chặt chẽ.

## Phụ trách

- **P4:** Kho tri thức, nhúng văn bản, truy xuất top-k (`k = 5`), câu lệnh có cấu trúc theo phiên bản, kiểm tra lược đồ, confidence gate (`τ = 0.70`), quy tắc mức độ nghiêm trọng độc lập và thực nghiệm đối chứng.

## Nguyên tắc an toàn bắt buộc

1. Kiểm tra bản ghi đầu vào trước khi nhúng và trước khi gọi LLM (không tự tạo số đo hoặc tọa độ bị thiếu).
2. Đầu ra LLM bắt buộc tuân thủ schema `REASONING / SEVERITY / RECOMMENDATION / CONFIDENCE`.
3. Nếu sai schema hoặc `CONFIDENCE < τ (0.70)` → kích hoạt `fallback.py` và gắn cờ `needs_review`.
4. Quy tắc mức độ nghiêm trọng (`src/rules/severity_rules.py`) chạy độc lập ngoài LLM.
5. Tuần 1–8 chỉ nạp tài liệu hướng dẫn (`knowledge_base/guidelines/`); từ Tuần 9 chỉ upsert hồ sơ đã được kỹ sư xác minh (`upsert_verified_only.py`).
6. Mọi thay đổi prompt phải tăng phiên bản trong `prompts/CHANGELOG.md` để phục vụ audit trail.

## Bắt đầu từ đâu (từ Tuần 1–2)

1. Đọc thiết kế pipeline tại [../docs/design/rag_pipeline_design.md](../docs/design/rag_pipeline_design.md).
2. Kiểm tra cấu hình cơ sở trong `configs/rag.yaml` và mẫu prompt tại `prompts/report_vi.md`.
3. Dữ liệu vector lưu cục bộ tại `chroma_data/` (đã loại trừ trong `.gitignore`).

## Sản phẩm S02 (T02-P4) — Bảng nguồn, lược đồ và hai mẫu nhận xét có nguồn

- [knowledge_base/guidelines/sources.md](knowledge_base/guidelines/sources.md) — bảng nguồn RAG cho 3 nhóm khuyết tật tường (`DOC-01`–`DOC-03`, `SRC-001`–`SRC-011`) và quy tắc sử dụng khi viết nhận xét.
- [examples/sample_reports.md](examples/sample_reports.md) — hai mẫu nhận xét giả định (Mẫu 01 đủ căn cứ dấu hiệu thấm nước, Mẫu 02 thiếu chuẩn đo chiều rộng vết nứt) và điểm đối chiếu cho P5.
- [schemas/report_schema.json](schemas/report_schema.json) — JSON Schema (Draft 2020-12) kiểm tra cấu trúc nhận xét 4 trường kèm thông tin truy nguồn và cờ `review_required`.
- [../docs/test/reports/test_results.md](../docs/test/reports/test_results.md) — báo cáo kiểm thử lược đồ `report_schema.json` (12/12 ca đạt).
