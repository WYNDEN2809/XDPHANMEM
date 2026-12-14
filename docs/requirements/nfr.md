<!-- docs/requirements/nfr.md — Yêu cầu phi chức năng và chỉ tiêu đo kiểm -->
<!-- Owner: P1, P2 · Gate: Tuần 2, cập nhật Tuần 12–13 · Trạng thái: skeleton -->

# Yêu cầu phi chức năng (NFR) — SkyInspect

> **Phụ trách:** P1 (đặc tả), P2/P3/P4 (đo kiểm thực tế).

## 1. Bảng chỉ tiêu NFR (mục tiêu ban đầu — chốt sau đo cấu hình cơ sở)

| Nhóm | Mã | Chỉ tiêu mục tiêu | Cách đo kiểm |
|---|---|---|---|
| Hiệu năng | `NFR-PERF-01` | AI Detection ≤ 3 giây/ảnh trên GPU (VRAM ≥ 4 GB) | Mean ± SD trên tập test (`docs/test/benchmark/`) |
| Hiệu năng | `NFR-PERF-02` | Sinh báo cáo RAG cục bộ ≤ 10 giây/khuyết tật | Mean ± SD qua Ollama `qwen2.5:3b` |
| Hiệu năng | `NFR-PERF-03` | Embedding (`bge-m3`) + retrieval ≤ 0,5 giây/truy vấn | Đo truy vấn ChromaDB top-5 |
| Độ chính xác | `NFR-ACC-01` | Phát hiện đạt `mAP@0.5 ≥ 0.6` hoặc `F1 ≥ 0.7` theo từng lớp | Đánh giá trên tập test độc lập (công trình C) |
| Độ chính xác | `NFR-ACC-02` | Tỷ lệ sinh thông tin không căn cứ (hallucination) < 5% | Chấm trên tập test, đối chứng baseline |
| Độ tin cậy | `NFR-REL-01` | Output sai schema hoặc `confidence < 0.70` phải fallback, không tự duyệt | Unit & integration test |
| Bảo mật | `NFR-SEC-01` | JWT + RBAC, băm mật khẩu, kiểm tra tệp tải lên, suy luận cục bộ mặc định | API security test |
| Tái lập | `NFR-REP-01` | Lưu random seed, model version, prompt version, cấu hình và audit trace | Kiểm tra bản ghi DB & báo cáo |

## 2. Ghi nhận điều chỉnh theo cấu hình phần cứng (TODO — Tuần 2 & Tuần 12)

- [ ] Cập nhật kết quả đo VRAM máy 4 GB (`T02-P2`) và quyết định chạy tuần tự hay song song.
