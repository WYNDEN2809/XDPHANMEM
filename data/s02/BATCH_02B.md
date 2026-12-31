# Lô 02-B · Đối chiếu nhãn của P2

**Nguyễn Huy Đức (P2) cung cấp và gán nhãn** bằng makesense.ai ngày 25/12/2026 cho T02-P2. P3 tiếp nhận cho SKYIN-10 ngày 26/12/2026. P2 tự kiểm 4/19 khung của ảnh 09 và ghi nhận 0 chỉnh sửa. Phiếu chưa phân tập và chưa xác nhận chất lượng thay cho P3, P4.

[Biên nhận và mã kiểm tra](batch_02b.json) · [Báo cáo kiểm thử](batch_02b_report.json) · [Nhật ký](review_log.csv) · [Quay lại hồ sơ S02](README.md)

## Kết quả

| Lớp | Ảnh | Số khung |
|---|---|---:|
| 0 · Nứt | 04, 05 | 7 |
| 1 · Nghi ẩm hoặc thấm | 06, 07 | 6 |
| 2 · Bong sơn | 08, 09 | 6 |
| **Tổng** | **6 ảnh** | **19** |

6 cặp JPEG/TXT đầy đủ. Đã giữ nguyên từng tệp nhãn của P2. Ảnh 07 lưu ngang 4320 × 3240 với EXIF 6. Bản rà hiển thị dọc 3240 × 4320, đúng theo khung đã gán. Mỗi bản rà là JPEG RGB đã chuẩn hóa, bỏ EXIF. Trang HTML thu nhỏ ảnh và vẽ khung riêng, có thể ẩn bằng ô chọn.

## Phản hồi đề xuất cho P2 và P4

| Ảnh | Nhận xét | Việc cần rà |
|---|---|---|
| 04 | Hai khung bám theo vết nứt cạnh cửa sổ. | Kiểm tra chỗ nối giữa hai khung và phân biệt với mạch đá. Đã đối chiếu nguồn với manifest của P2. |
| 05 | Năm khung đánh dấu các đoạn chính. Một số nhánh mảnh chạy tiếp ở nửa phải. | Rà đoạn nối giữa khung 1 và 3, nhánh bên phải và cuối khung 4. Tách đường rạn khỏi vệt bẩn. |
| 06 | Trùng cảnh với s02_014 ở val. P2 khoanh ba mảng rời, bản thử khoanh một dải. | Đối chiếu ba vùng với khung cũ. Chỉ giữ một phiên bản sau khi thống nhất ranh giới và dấu hiệu ẩm. |
| 07 | Ảnh dọc sau khi xoay 90° theo EXIF. Có các đốm sẫm dọc góc tường và sát nền. | Phân biệt mốc với vết ố. Kiểm tra mép trần và vùng sát chân tường trước khi chốt lớp 1. |
| 08 | Hai khung đánh dấu vùng bong trên tường phải và phần tường phía trên lò sưởi. | Rà các mảng rời bên trái và mép phải ngoài khung 1. Không gán phần tường sáng nếu chưa thấy mất lớp phủ. |
| 09 | Bề mặt là cửa gara, nằm ngoài phạm vi tường của dự án. | Giữ làm ví dụ ngoài phạm vi. Không chuyển thành ảnh nền. Đề nghị thay bằng ảnh tường bong sơn. |

Các nhận xét trên là kết quả đối chiếu có hỗ trợ của AI, chưa gửi cho thành viên. 04, 05, 07, 08 chờ rà. 09 ngoài phạm vi. Chưa gán tập cho bất kỳ ảnh mới nào.

**Ảnh 06** có kích thước 2080 × 1560. Ảnh `s02_014` ở val có kích thước 4160 × 3120. Hai ảnh có dHash cách nhau 0 bit, cùng đường viền vết hư hại và cùng chân tường khi xem trực tiếp. Giữ nhóm `kebabknight_rising_damp` ở val. P2 khoanh sát ba mảng rời, bản thử khoanh cả dải. Khi nhóm chốt, chọn một cách khoanh trên ảnh chuẩn. Không cộng thành bốn khung và không tạo mẫu mới.

## Nguồn ảnh từ manifest của P2

Tệp ZIP khi tiếp nhận không kèm manifest. Bản trên [nhánh chính](../../ai/data/manifest.csv) tại `1b38720` đã bổ sung nguồn 04. Việc đối chiếu nguồn không thay cho phê duyệt khung. Ảnh chuyển đổi giữ điều kiện giấy phép tương ứng của ảnh gốc.

| Ảnh | Tệp tham chiếu trên Commons | Tác giả ảnh | Giấy phép |
|---|---|---|---|
| 04 | [St Columba’s Protestant Church, vết nứt tường phía bắc](<https://commons.wikimedia.org/wiki/File:St_Columba's_Protestant_Church_crack_in_North_wall_close-up.jpg>) | A.-K. D. | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 05 | [Cracks in wall form mountainscape.jpg](<https://commons.wikimedia.org/wiki/File:Cracks_in_wall_form_mountainscape.jpg>) | Jidanni | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| 06 | [Rising-damp.jpg](<https://commons.wikimedia.org/wiki/File:Rising-damp.jpg>) | Kebabknight | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 07 | [Mold on wall2.jpg](<https://commons.wikimedia.org/wiki/File:Mold_on_wall2.jpg>) | שי אבידן | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 08 | [Derelict house (peeling paint) - geograph.org.uk - 4351742.jpg](<https://commons.wikimedia.org/wiki/File:Derelict_house_(peeling_paint)_-_geograph.org.uk_-_4351742.jpg>) | Evelyn Simak / Geograph | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) |
| 09 | [Peeling Paint 2 UK.jpg](<https://commons.wikimedia.org/wiki/File:Peeling_Paint_2_UK.jpg>) | Si Griffiths | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |

## Chạy từ thư mục gốc XDPHANMEM

Dùng Python 3.11 trở lên với Pillow và PyYAML. Đặt ZIP gốc của P2 cạnh thư mục dự án hoặc đổi đường dẫn ở lệnh đầu. Dữ liệu nằm trong `ai/data/processed/s02_02b/`, đã được Git bỏ qua. Không sửa trực tiếp bản nhận. Nếu cần rà nhãn thay thế, tạo bản sao ngoài các tập.

```powershell
python ai/src/prepare/check_batch_02b.py --zip ..\SkyInspect_S02_Lo02-B_P2.zip
python ai/src/prepare/check_batch_02b.py
Start-Process .\ai\data\processed\s02_02b\So_sanh_02B.html
```

Lần đầu kiểm tra mã SHA-256 của gói, ảnh và nhãn trước khi công bố bản rà. Lần sau kiểm tra lại và giữ dữ liệu đã có. `pilot_checked: false` nghĩa là máy chưa có bộ thử V5. Lệnh sau yêu cầu bộ thử đầy đủ. Hai lệnh cuối cần môi trường Ultralytics của nhóm.

```powershell
python ai/src/prepare/check_batch_02b.py --require-pilot
python ai/src/prepare/check_yolo_load.py --batch-02b
python ai/src/prepare/check_yolo_load.py --pilot
```

Lệnh nạp 02-B đọc cả 6 ảnh để phát hiện lỗi định dạng, kể cả ảnh ngoài phạm vi. Không có bước huấn luyện, duyệt tự động hoặc ghi vào train, val, test. Báo cáo 02-B tách riêng khỏi thống kê `sources.csv` và `validation_report.json`.
