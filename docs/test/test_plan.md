<!-- docs/test/test_plan.md — Kế hoạch kiểm thử tổng thể SkyInspect -->
<!-- Owner: P1, P2 · Gate: Tuần 4, cập nhật Tuần 8 & Tuần 13 · Trạng thái: skeleton -->

# Kế hoạch kiểm thử (Test Plan) — SkyInspect

> **Phụ trách:** P1 (nghiệp vụ/RBAC), P2 (hạ tầng/tích hợp), P3 (AI), P4 (RAG), P5 (UI/E2E).

## 1. Phạm vi kiểm thử

- **Unit test:** validation đầu vào/đầu ra, deterministic severity rules, đọc EXIF/XMP, tính toán cosine similarity đối chiếu thủ công.
- **API & Security test:** đăng nhập JWT, phân quyền RBAC giữa Operator/Inspector/Admin, upload tệp hỏng/trùng/vượt dung lượng.
- **Integration test (`tests/integration/`):** luồng xuyên suốt `upload → detect → RAG → review → report` và cơ chế retry không nhân đôi kết quả.
- **E2E UI test (`tests/e2e/`):** luồng thao tác chính trên trình duyệt bằng Playwright.
- **Đánh giá AI & RAG (`docs/test/benchmark/`):** mAP@0.5, P/R/F1 theo từng lớp trên công trình C, hallucination rate, latency (mean ± SD), đối chứng baseline.

## 2. Lịch kiểm thử theo cổng (TODO)

- [ ] Hoàn thiện tiêu chí vào/ra (Entry/Exit criteria) cho từng cổng (Tuần 4, 8, 11, 13, 14).
