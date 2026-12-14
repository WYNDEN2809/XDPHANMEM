<!-- docs/test/test_cases.md — Danh sách ca kiểm thử chức năng và biên -->
<!-- Owner: Cả nhóm (P1 tổng hợp) · Gate: Tuần 4–13 · Trạng thái: skeleton -->

# Bộ ca kiểm thử (Test Cases) — SkyInspect

> **Phụ trách:** Cả nhóm đóng góp theo module; P1 tổng hợp và đối soát với SRS.

## 1. Bảng ca kiểm thử mẫu (TODO — bổ sung từ Tuần 3–4)

| Mã TC | Liên kết FR | Mô tả kịch bản | Kết quả kỳ vọng | Phụ trách | Trạng thái |
|---|---|---|---|---|---|
| `TC-AUTH-01` | `FR-AUTH` | Operator truy cập endpoint chỉ dành cho Admin | Trả về HTTP `403 Forbidden` | P1 | Skeleton |
| `TC-UPL-01` | `FR-UPL` | Tải tệp JPEG hỏng hoặc sai định dạng | Từ chối tải lên, trả thông báo lỗi rõ ràng | P2 | Skeleton |
| `TC-RAG-01` | `FR-RAG` | Bản ghi thiếu số đo kích thước gửi vào RAG | Không tự tạo số mm; kích hoạt cảnh báo/fallback | P4 | Skeleton |
| `TC-RAG-02` | `FR-RAG` | Output LLM sai schema hoặc `CONFIDENCE < 0.70` | Chuyển fallback, gắn cờ `needs_review`, không tự duyệt | P4 | Skeleton |
