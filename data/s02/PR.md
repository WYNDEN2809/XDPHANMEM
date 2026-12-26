### Liên kết Jira
- https://wydennguyen289.atlassian.net/browse/SKYIN-10
- Gói ảnh và nhãn riêng [dán liên kết nhóm có quyền xem]

### Tóm tắt thay đổi
- Giữ ID 0 nứt, 1 ẩm/thấm, 2 bong sơn. Chuẩn hóa nhãn YOLO, cấu hình data.yaml và kiểm tra cặp ảnh/nhãn.
- Chia 12 ảnh theo 11 nhóm nguồn, 5 train, 4 val, 3 test. Có 34 khung và 2 ảnh nền. Tách 3 ảnh demo lô 02-A với 17 khung.
- Ultralytics 8.3.228 nạp thành công cả ba tập pilot. Đạt 22/22 kiểm thử tự động. Không trùng group_id giữa các tập. Xem data/s02/TESTS.md.
- Nhận riêng lô 02-B do Nguyễn Huy Đức (P2) cung cấp và gán nhãn. Ultralytics nạp 6 ảnh, 19 khung (7 nứt, 6 nghi ẩm, 6 bong sơn). Chuẩn hóa chiều ảnh 07 theo EXIF, giữ nguyên tọa độ.
- Đối chiếu với 12 ảnh thử và 3 demo, phát hiện ảnh 06 trùng cảnh với s02_014 ở val. Giữ riêng 4 ảnh chờ rà và 1 ảnh cửa gara ngoài phạm vi. Không thêm ảnh hoặc thay nhãn vào các tập.
- Chờ P3 chốt nhãn và P4 rà soát. Mỗi lớp mới có một số ít ảnh, cần bổ sung trước huấn luyện. Không huấn luyện trong S02.

### Checklist Definition of Done
- [ ] Kiểm tra manifest nguồn của P2, nhất là ảnh 04. Đối chiếu 3 khung ảnh 06 với 1 khung s02_014.
- [ ] P4 review mã nguồn và nhãn, ưu tiên 003, 005, 009, 014, 015, 016.
- [ ] Xác nhận đủ điều kiện Jira và phản hồi lô của nhóm.
- [x] Kiểm thử phần mềm, kiểm tra dữ liệu và nạp pilot đạt.
- [x] Bản vá không chứa ảnh dataset, trọng số hoặc tệp .env.
- [x] Cập nhật hướng dẫn dữ liệu và báo cáo thử.
- [ ] Kiểm tra tích hợp với nhánh đích trước khi merge.
