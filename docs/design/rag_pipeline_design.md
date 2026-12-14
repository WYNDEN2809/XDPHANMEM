<!-- docs/design/rag_pipeline_design.md — Thiết kế pipeline Local RAG, prompt, schema và confidence gate -->
<!-- Owner: P4 · Gate: Tuần 2–4, chốt Tuần 12 · Trạng thái: skeleton -->

# Thiết kế Pipeline Local RAG — SkyInspect

> **Phụ trách:** P4 · **Thư mục mã nguồn:** `rag/`

## 1. Cấu hình cơ sở

- **Embedding:** `bge-m3`
- **Vector Store:** ChromaDB cục bộ, truy xuất `top_k = 5` theo độ tương đồng cosine.
- **Local LLM:** Ollama + `qwen2.5:3b` (lượng tử hóa `Q4_K_M`).
- **Ngưỡng tin cậy (Confidence Gate):** `τ = 0.70` (có thể cấu hình).

## 2. Schema đầu ra bắt buộc & nguyên tắc an toàn

- Đầu ra LLM bắt buộc có 4 trường: `REASONING`, `SEVERITY`, `RECOMMENDATION`, `CONFIDENCE`.
- **Kiểm tra đầu vào:** giá trị thiếu, không hữu hạn hoặc ngoài phạm vi phải được đánh dấu và không bịa số đo/tọa độ.
- **Deterministic Severity Rules:** quy tắc đánh giá mức độ nghiêm trọng chạy độc lập ngoài LLM (`rag/src/rules/severity_rules.py`).
- **Fallback:** nếu output sai schema hoặc `CONFIDENCE < τ`, chuyển phương án dự phòng thận trọng và gắn cờ `needs_review`.
- **Kiểm soát kho tri thức (KB):** Tuần 1–8 chỉ nạp tài liệu hướng dẫn; từ Tuần 9 trở đi chỉ upsert hồ sơ lịch sử đã được kỹ sư xác minh.

## 3. Kế hoạch chi tiết & thực nghiệm đối chứng (TODO — Tuần 2–13)

- [ ] Chốt định dạng chunking, metadata nguồn dẫn và phiên bản prompt (`rag/prompts/CHANGELOG.md`).
- [ ] Thiết kế bộ kiểm thử tính tay cosine similarity và kịch bản đối chứng (RAG vs no-retrieval vs template-based).
