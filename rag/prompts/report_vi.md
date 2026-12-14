<!-- rag/prompts/report_vi.md — Mẫu prompt tạo nháp báo cáo tiếng Việt -->
<!-- Owner: P4 · Gate: Tuần 1–3 · Prompt Version: v0.1.0 · Trạng thái: skeleton -->

# Prompt tạo báo cáo khuyết tật (Tiếng Việt) — v0.1.0

> **Quy tắc bắt buộc:** Chỉ sử dụng thông tin trong bản ghi đầu vào và ngữ cảnh truy xuất (`top_k = 5`). Không tự suy diễn kích thước thực tế (mm/m²) hoặc tọa độ GPS nếu đầu vào đánh dấu thiếu.

## Cấu trúc đầu ra yêu cầu (JSON / Schema cố định)

- `REASONING`: lập luận ngắn gọn có trích mã nguồn ngữ cảnh truy xuất.
- `SEVERITY`: một trong 3 mức `low` | `medium` | `high` (được đối chiếu độc lập bởi `severity_rules.py`).
- `RECOMMENDATION`: khuyến nghị theo dõi/xử lý gắn nguồn tài liệu hướng dẫn.
- `CONFIDENCE`: điểm tự đánh giá trong `[0.0, 1.0]` (chỉ dùng làm tín hiệu giám sát với ngưỡng `τ = 0.70`).

<!-- TODO (P4, Tuần 1–3): Hoàn thiện nội dung system prompt, user prompt template và 2 ví dụ thiếu số đo. -->
