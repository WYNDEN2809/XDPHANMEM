### Liên kết Jira
- https://wydennguyen289.atlassian.net/browse/SKYIN-XX (thay bằng mã T02-P3)
- Gói ảnh và nhãn riêng [dán liên kết nhóm có quyền xem]

### Tóm tắt thay đổi
- Giữ ID 0 nứt, 1 ẩm/thấm, 2 bong sơn. Chuẩn hóa nhãn YOLO, cấu hình data.yaml và kiểm tra cặp ảnh/nhãn.
- Chia 12 ảnh theo 11 nhóm nguồn, 5 train, 4 val, 3 test. Có 34 khung và 2 ảnh nền. Tách 3 ảnh demo lô 02-A với 17 khung.
- Ultralytics 8.3.228 nạp thành công cả ba tập pilot. Đạt 13/13 unit test. Không trùng group_id giữa các tập. Xem data/s02/TESTS.md.
- Chờ đối chiếu 12 nhãn với nhóm và P4 rà soát. Mỗi lớp mới có một số ít ảnh, cần bổ sung trước huấn luyện. Không huấn luyện trong S02.

### Checklist Definition of Done
- [ ] P4 review mã nguồn và nhãn, ưu tiên 003, 005, 009, 014, 015, 016.
- [ ] Xác nhận đủ điều kiện Jira và phản hồi lô của nhóm.
- [x] Kiểm thử phần mềm, kiểm tra dữ liệu và nạp pilot đạt.
- [x] Bản vá không chứa ảnh dataset, trọng số hoặc tệp .env.
- [x] Cập nhật hướng dẫn dữ liệu và báo cáo thử.
- [ ] Kiểm tra tích hợp với nhánh đích trước khi merge.
