# S02 P3 · V6 · 26/12/2026

Đối chiếu [lô 02-B của Nguyễn Huy Đức (P2)](BATCH_02B.md) trên Linux CPU, Python 3.12, Ultralytics 8.3.228 và PyTorch 2.6.0+cpu. Tất cả 6 ảnh giải mã được, giữ nguyên 19 khung trong tệp nhãn nhận. So sánh 6 × (12 ảnh thử + 3 ảnh demo) bằng dHash 64 bit ở ngưỡng 6. Chỉ có ảnh 06 trùng cảnh với s02_014 ở val. Đối chiếu lại bằng mắt. Không dùng dHash để xác nhận độc lập tuyệt đối.

```text
python -m unittest discover -s ai/tests -v     22/22 OK
ruff check ai/src rag/src                     PASS
check_batch_02b.py --require-pilot            6 pairs, 19 boxes, 90 comparisons, 1 flag
check_yolo_load.py --batch-02b                PASS 6 samples, 19 boxes (review only)
check_yolo_load.py --pilot                    PASS train 5/5, val 4/14, test 3/15 (images/boxes)
check_demo_02a.py                             PASS 3 images, 17 boxes
audit_pilot.py                                PASS 47 cross-split comparisons, 0 flags
validate_dataset.py                           exit 2, no approved train/val
```

Đã thử trang HTML ở bề rộng 1440 và 390 px. Sáu ảnh hiển thị được, ảnh 07 đúng chiều, bật tắt từng lớp khung ở ảnh 06 và chuyển ảnh bằng phím mũi tên đều đạt. [Kết quả chi tiết](batch_02b_report.json).

## Bộ thử V5 được giữ nguyên

| Tập | Ảnh | Nhóm | Nền | Khung nứt | Khung ẩm | Khung bong | Tổng khung |
|---|---:|---:|---:|---:|---:|---:|---:|
| Train | 5 | 4 | 1 | 2 | 2 | 1 | 5 |
| Val | 4 | 4 | 1 | 8 | 1 | 5 | 14 |
| Test | 3 | 3 | 0 | 4 | 4 | 7 | 15 |
| Tổng | 12 | 11 | 2 | 14 | 7 | 13 | 34 |

6 ảnh chứa nứt, 3 ảnh nghi ẩm, 3 ảnh bong sơn. 009 và 015 có hai lớp. 011 và 017 là nền. Không thiếu lớp nào theo split, nhưng cả ba lớp đều thiếu số lượng và đa dạng nguồn để huấn luyện. Bổ sung ảnh thực địa độc lập, ưu tiên ẩm và bong. Không dùng test công khai để công bố đánh giá Công trình C.

Đối chiếu 12 cặp với 4 thư mục phân công đạt. Tách nhóm đạt, không trùng pixel giải mã với demo hoặc giữa các ảnh. Kiểm tra 47 cặp khác tập bằng dHash 64 bit, ngưỡng 6, không có cảnh báo. Vẫn cần kiểm tra bằng mắt nếu hai tên nhóm chỉ cùng công trình.

Không có mẫu mới được duyệt. 12 ảnh thử chờ rà và 5 ứng viên bị loại thuộc danh sách V5. 02-A và 02-B có hồ sơ riêng. Chưa có xác nhận P4 hoặc kết quả huấn luyện. Xem [quy trình kiểm tra](README.md).

## Rà sau S02 · 29/12/2026

- Kiểm thử Linux Python 3.12 đạt 22/22 ca cũ và 4/4 ca bổ sung. Đã thay so sánh chuỗi YAML bằng so sánh đường dẫn tuyệt đối sau khi phân giải và thử thư mục có khoảng trắng. Đã cấu hình CI Windows và Linux, chưa có kết quả chạy Windows.
- Lô 02-A đạt 3 ảnh, 17 khung. Lô 02-B đạt 6 ảnh, 19 khung. Rà 90 cặp, đúng một cảnh trùng 06 với 014. Pilot nạp 5/4/3 ảnh và 5/14/15 khung theo thứ tự train, val, test. Chỉ kiểm tra nạp tệp, không đánh giá mô hình trên test.
- Bộ thật hiện 0 duyệt, 12 chờ, 5 bị loại. Kiểm tra trả mã 2, lệnh build bị chặn và chưa tạo thư mục chính thức. Chỉ fixture nhân tạo chạy thành công đường build và loader chính thức. Chưa đủ điều kiện đóng thẻ.
- Đối chiếu P2 đạt kiểm tra tĩnh Docker Compose v2.39.4 với bản sao cấu hình mẫu. Không truy cập được Docker Engine để xác nhận Postgres, MinIO, khởi động lại và extension uuid-ossp. P1 và P2 vẫn cần xác nhận lựa chọn pgsty/silo.
