<!-- docs/requirements/glossary.md — Bảng thuật ngữ chuyên ngành và nội bộ dự án -->
<!-- Owner: P1 · Gate: Tuần 2 · Trạng thái: skeleton -->

# Bảng thuật ngữ (Glossary) — SkyInspect

> **Phụ trách:** P1 · Cập nhật chung bởi cả nhóm khi xuất hiện thuật ngữ mới.

| Thuật ngữ | Viết tắt | Giải thích trong phạm vi SkyInspect |
|---|---|---|
| Crack | — | Vết nứt trên bề mặt tường công trình (1 trong 3 lớp lỗi mục tiêu). |
| Damp / Seepage | — | Vùng ẩm, thấm nước trên bề mặt tường. |
| Paint Peeling | — | Vùng bong tróc lớp sơn bề mặt tường. |
| Inspection | — | Một đợt kiểm tra cụ thể trên một tường/công trình tại một thời điểm. |
| Detection / Observation | — | Một vùng khuyết tật AI khoanh được trên một khung ảnh cụ thể. |
| Tracked Defect | — | Khuyết tật vật lý trên tường được theo dõi qua nhiều lần quan sát/đợt kiểm tra. |
| Local RAG | RAG | Retrieval-Augmented Generation chạy cục bộ (`bge-m3` + ChromaDB + Ollama `qwen2.5:3b`). |
| Confidence Gate (`τ`) | `τ` | Ngưỡng độ tin cậy cấu hình (mặc định `0.70`); dưới ngưỡng kích hoạt fallback & cờ `needs_review`. |
| Deterministic Severity Rules | — | Bộ quy tắc xác định mức độ nghiêm trọng chạy độc lập ngoài LLM. |
| Audit Trail | — | Dấu vết lưu model version, prompt version, ngữ cảnh truy xuất, lịch sử sửa và người phê duyệt. |
| Gate (Cổng kiểm tra) | — | Mốc nghiệm thu giai đoạn cuối tuần 2, 4, 8, 11, 13. |
