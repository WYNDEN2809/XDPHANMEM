<!-- docs/ops/labeling_guideline.md — Hướng dẫn gán nhãn 3 lớp khuyết tật cho cả nhóm -->
<!-- Owner: P3 · Gate: Tuần 1 (bản 0), cập nhật Tuần 5 · Trạng thái: skeleton -->

# Hướng dẫn gán nhãn dữ liệu (Labeling Guideline) — SkyInspect

> **Phụ trách:** P3 · **Áp dụng cho:** cả nhóm (P1–P5) trong các tuần gán nhãn 5, 6, 7, 9, 10, 12.

## 1. Định nghĩa 3 lớp nhãn

- `0: crack` — Vết nứt bề mặt tường.
- `1: damp_seepage` — Vùng ẩm, thấm nước, loang ố nước.
- `2: paint_peeling` — Vùng sơn bong tróc, phồng rộp lộ nền.

## 2. Quy tắc khoanh vùng & ca dễ nhầm (TODO — Tuần 1)

- [ ] Chèn ảnh ví dụ đạt/không đạt cho từng lớp và các ca dễ nhầm (bóng đổ, rêu, mạch vữa, vết bẩn).
- [ ] Quy định công cụ gán nhãn (CVAT / Label Studio), định dạng xuất YOLO và quy trình kiểm tra chéo (inter-annotator agreement).
