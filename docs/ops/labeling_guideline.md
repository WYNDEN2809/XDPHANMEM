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

## 3. Quy tắc S02 (bản triển khai)

- Dùng đúng `data/classes.txt` theo thứ tự 0/1/2.
- Khung chữ nhật sát vùng khuyết tật, không khoanh cả ảnh cho vết nhỏ; chỉ khoanh vùng quan sát được.
- Ẩm/thấm cần dấu hiệu phù hợp, vết bẩn/bóng đổ không tự động là ẩm. Bong sơn cần dấu hiệu mất lớp sơn; nếu hai lớp rõ ràng cùng xuất hiện, gán hai khung riêng.
- Ảnh không có cả ba lớp: TXT rỗng sau kiểm tra; ảnh chưa rõ phải để pending.
- Xuất YOLO detection, 5 trường mỗi dòng. Đối chiếu nhãn theo ảnh gốc đã chuẩn hóa chiều EXIF.
- Xem mẫu tại [data/s02/demo_labels](../../data/s02/demo_labels), quy trình giao lô và kiểm tra tại [data/s02/README.md](../../data/s02/README.md).

## 4. Nhãn do thành viên trả về

Đối chiếu theo nội dung và nhóm nguồn. Không dùng hai chữ số đầu tên ảnh để suy ra ID của bộ thử. Kiểm tra chiều ảnh mà người gán nhìn thấy trước khi xoay EXIF. Nếu người gán đã khoanh trên ảnh đứng thì chỉ xoay ảnh về chiều đứng một lần, giữ nguyên tọa độ chuẩn hóa. Khi có hai cách khoanh cùng một cảnh, giữ riêng hai bản đến lúc chốt. Không cộng dồn các khung hay đưa ảnh thu nhỏ sang tập khác.

Xem [lô 02-B do P2 cung cấp](../../data/s02/BATCH_02B.md) cho trường hợp ảnh 06 trùng cảnh ở kích thước khác, ảnh 07 có EXIF 6 và ảnh 09 ngoài phạm vi tường.
