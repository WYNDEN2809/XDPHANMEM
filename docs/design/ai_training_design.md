<!-- docs/design/ai_training_design.md — Thiết kế dữ liệu, nhãn, chia tập và huấn luyện YOLO -->
<!-- Owner: P3 · Gate: Tuần 2, cập nhật Tuần 6 & Tuần 11 · Trạng thái: S02 pilot -->

# Thiết kế dữ liệu & huấn luyện AI Detection — SkyInspect

> **Phụ trách:** P3 · **Thư mục mã nguồn:** `ai/`

## 1. Lớp khuyết tật mục tiêu

- ID 0 · `crack` — Vết nứt.
- ID 1 · `damp_seepage` — Ẩm, thấm nước.
- ID 2 · `paint_peeling` — Bong tróc sơn.

## 2. Chiến lược chia tập (tránh rò rỉ dữ liệu)

- **Bắt buộc chia theo công trình và tường**, không chia ngẫu nhiên theo ảnh để tránh khung hình kế nhau nằm ở cả train và test.
- Tập học (`train`): ảnh công khai chuẩn hóa + ảnh công trình A, B (trừ tường validation).
- Tập chọn cấu hình (`val`): 1–2 tường giữ riêng từ công trình A, B.
- Tập kiểm thử (`test`): công trình C giữ tách biệt hoàn toàn, khóa nhãn trước khi đánh giá cuối (Tuần 11–12).

## Bộ thử S02

12 ảnh thuộc 11 nhóm độc lập theo group_id. Hai ảnh cùng nhà khách giữ trong train. Dùng nhóm nguồn để chia trước khi tạo biến thể. Ảnh nền có tệp nhãn rỗng. Dữ liệu YOLO detection gồm ID, tâm x, tâm y, chiều rộng, chiều cao chuẩn hóa. YAML portable đặt cùng cấp images và labels trong ai/data/processed/s02_pilot. [Báo cáo](../../data/s02/TESTS.md) tách kết quả nạp dữ liệu và phê duyệt nhãn. Chưa đủ dữ liệu để huấn luyện.

## 3. Kế hoạch huấn luyện & đánh giá (TODO — Tuần 2–13)

- [ ] Kiểm kê dataset công khai (SDNET2018, CODEBRIM) kèm giấy phép và phân loại nhãn bounding box vs image-level.
- [ ] Ghi cấu hình huấn luyện (`train_w0.yaml`, `train_w1.yaml`), seed ngẫu nhiên, phiên bản YOLO và nơi train.
- [ ] Chốt quy tắc tiền xử lý độ mờ/ánh sáng (`blur_light_check.py`) và gộp phát hiện trùng trên ảnh chồng lấp.
- [ ] Tiêu chí báo điểm: chỉ tính `mAP@0.5` / `F1` cho lớp có đủ cỡ mẫu (≥ 30 khuyết tật trong tập test); lớp ít hơn báo số đếm.
