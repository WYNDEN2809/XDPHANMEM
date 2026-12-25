# S02 P3 · V5 · 25/12/2026

| Tập | Ảnh | Nhóm | Nền | Khung nứt | Khung ẩm | Khung bong | Tổng khung |
|---|---:|---:|---:|---:|---:|---:|---:|
| Train | 5 | 4 | 1 | 2 | 2 | 1 | 5 |
| Val | 4 | 4 | 1 | 8 | 1 | 5 | 14 |
| Test | 3 | 3 | 0 | 4 | 4 | 7 | 15 |
| Tổng | 12 | 11 | 2 | 14 | 7 | 13 | 34 |

6 ảnh chứa nứt, 3 ảnh nghi ẩm, 3 ảnh bong sơn. 009 và 015 có hai lớp. 011 và 017 là nền. Không thiếu lớp nào theo split, nhưng cả ba lớp đều thiếu số lượng và đa dạng nguồn để huấn luyện. Bổ sung ảnh thực địa độc lập, ưu tiên ẩm và bong. Không dùng test công khai để công bố đánh giá Công trình C.

Đối chiếu 12 cặp với 4 thư mục phân công đạt. Tách nhóm đạt, không trùng pixel giải mã với demo hoặc giữa các ảnh. Kiểm tra 47 cặp khác tập bằng dHash 64 bit, ngưỡng 6, không có cảnh báo. Vẫn cần kiểm tra bằng mắt nếu hai tên nhóm chỉ cùng công trình.

Kết quả trên Linux CPU với Python 3.12 và torch 2.6.0+cpu. Loader kiểm tra số ảnh và ID lớp trong từng ảnh. Chưa đánh giá độ chính xác mô hình.

```text
test_duplicate_pixels (test_s02_dataset.DatasetTests.test_duplicate_pixels) ... ok
test_group_leakage (test_s02_dataset.DatasetTests.test_group_leakage) ... ok
test_invalid_bbox (test_s02_dataset.DatasetTests.test_invalid_bbox) ... ok
test_missing_label (test_s02_dataset.DatasetTests.test_missing_label) ... ok
test_pilot_extra_file (test_s02_dataset.DatasetTests.test_pilot_extra_file) ... ok
test_pilot_snapshot_integrity (test_s02_dataset.DatasetTests.test_pilot_snapshot_integrity) ... ok
test_pilot_stale_label (test_s02_dataset.DatasetTests.test_pilot_stale_label) ... ok
test_unreviewed_excluded (test_s02_dataset.DatasetTests.test_unreviewed_excluded) ... ok
test_valid_build_and_background (test_s02_dataset.DatasetTests.test_valid_build_and_background) ... ok
test_truncated (test_stage_candidates.CandidateTests.test_truncated) ... ok
test_valid_original (test_stage_candidates.CandidateTests.test_valid_original) ... ok
test_wrong_dimensions (test_stage_candidates.CandidateTests.test_wrong_dimensions) ... ok
test_wrong_hash (test_stage_candidates.CandidateTests.test_wrong_hash) ... ok

----------------------------------------------------------------------
Ran 13 tests in 0.097s

OK
Ultralytics 8.3.228
PASS train: decoded 5 samples, 5 boxes
PASS val: decoded 4 samples, 14 boxes
PASS test: decoded 3 samples, 15 boxes
PASS 02-A: 3 images, 17 boxes {0: 1, 2: 15, 1: 1}
```

validate_dataset.py trả mã 2 đúng theo quy tắc chỉ xuất ảnh được duyệt. Hiện 12 pending, 0 approved và 5 excluded. Chưa có xác nhận P4. Xem draft_validation_report.json, pilot_integrity_report.json và validation_report.json. Hướng dẫn tái lập nằm trong README.md cùng thư mục.
