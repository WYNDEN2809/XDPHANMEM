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
