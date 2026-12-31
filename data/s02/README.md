# SkyInspect S02 · P3 · Bàn giao T03-P3

Ngày 26/12/2026. [Lô 02-B của P2](BATCH_02B.md) · [Báo cáo thử](TESTS.md) · [Ghi chú từng ảnh](DRAFT_ANNOTATIONS.md) · [Nguồn](sources.csv) · [Nhật ký](review_log.csv)

12 cặp đang chờ duyệt, 5 ứng viên loại. Ảnh demo S01 và nhãn minh họa trong demo_labels được giữ riêng. Số trong draft_validation_report.json là số nháp. validation_report.json chỉ tính mẫu được nhóm duyệt.

## Mở bộ thử

Giải nén riêng, mở PowerShell tại XDPHANMEM. Gói đi kèm sẵn ai/data/processed/s02_pilot/data.yaml và các thư mục images, labels. Dùng Python 3.12 như môi trường đã thử.

```powershell
python -m pip install pillow pyyaml ultralytics==8.3.228
python -m unittest discover -s ai/tests -v
python ai/src/prepare/review_drafts.py
python ai/src/prepare/check_demo_02a.py
python ai/src/prepare/audit_pilot.py
python ai/src/prepare/check_yolo_load.py --pilot
explorer.exe ai\data\processed\s02_review
```

Nếu thay nhãn gốc, đổi tên thư mục s02_pilot cũ để lưu bản trước rồi chạy `python ai/src/prepare/pilot.py` và kiểm tra lại. Không sửa trực tiếp bản sao trong pilot. File YAML trong pilot lấy thư mục chứa nó làm gốc. Không đưa ảnh, nhãn thật, tệp cache hoặc gói phân công lên Git.

## 2. Quy ước nguồn và chia tập

`sources.csv` có ID ảnh, ID nhóm nguồn/công trình/tường, tập dự kiến, nguồn, tác giả, giấy phép, lớp gợi ý, người gán, trạng thái, người duyệt, ghi chú. Giữ toàn bộ ảnh cùng tường/công trình/chuỗi chụp trong một tập. Nếu hai nguồn khác nhau thực chất là cùng công trình, phải hợp nhất group trước khi duyệt. Thư mục nguồn được đặt theo group_id.

- `train` dùng để phát triển mô hình về sau; `val` dùng chọn cấu hình; `test` công khai S02 chỉ kiểm thử pipeline sơ bộ.
- **Tập test chính thức Công trình C** ở giai đoạn sau vẫn phải tách biệt theo quy định dự án; không dùng public test S02 thay thế.
- Tỷ lệ 70/20/10 là mục tiêu tham khảo, không chia ngẫu nhiên từng ảnh. Danh sách ID thực tế được xuất vào `ai/data/splits/{train,val,test}.txt` khi build.
- Không đưa ảnh demo vào manifest đã duyệt. Ảnh không rõ giữ pending hoặc excluded, không gán nền.
- Khi phân phối ảnh, phải kèm tên tác giả, link nguồn, link giấy phép, chỉ rõ chuyển đổi JPEG/chuẩn hóa EXIF và tuân thủ điều kiện share-alike tương ứng. Không commit ảnh/dataset lớn lên Git.

## 3. Phân công ban đầu cho bộ thử

Các thư mục cạnh XDPHANMEM trong Lo_02 chứa ảnh sạch, nhãn đề xuất, ảnh xem trước và ghi công. P1 nhận 001, 002, 005. P2 nhận 003, 009, 014, 017. P4 nhận 004, 015. P5 nhận 011, 013, 016. P3 đối chiếu bản trả về với ảnh gốc, ghi sai lệch và phản hồi trong review_log.csv. P4 rà thứ Bảy 26/12/2026 theo khung giờ nhóm. Nếu hết khung giờ chưa phản hồi, ghi lại tình trạng thực tế theo quy định thẻ. Không đánh dấu hoàn tất trước thời hạn.

## 4. Tải và gán nhãn

Tại thư mục gốc repo, dùng Python 3.11+ (Windows PowerShell, nếu máy đã có môi trường ảo thì kích hoạt lại):

```powershell
python -m pip install pillow pyyaml
python ai/src/prepare/fetch_sources.py --contact "EMAIL_CUA_BAN"
```

Thay email giữ chỗ bằng email liên hệ của bạn. Script chỉ tải ảnh Commons về thư mục local, bỏ qua file đã có; hình tải về được chuyển thành RGB JPEG và chuẩn hóa chiều EXIF. Dùng `--assignee P1` (hoặc P2/P4/P5) để chỉ tải lô tương ứng. Nếu bị lỗi 403/429, mở từng link `source_url` trong CSV, tải ảnh thủ công và chuẩn hóa xoay EXIF trước khi gán nhãn. Không tự điền approved khi chưa xem ảnh và kiểm tra quyền.

Đường dẫn cặp tệp:

```text
ai/data/raw/<group_id>/<image_id>.jpg
ai/data/annotations/<group_id>/<image_id>.txt
```

Dùng CVAT/LabelImg hoặc công cụ xuất YOLO detection, giữ đúng tên ID. Một dòng gồm `class_id x_center y_center width height` chuẩn hóa 0–1. Ảnh nền đã kiểm tra có tệp TXT 0 byte, không thêm class 3. Gán hết vùng rõ ràng thuộc cả 3 lớp trong ảnh, không dựa vào suggested_class để gán tự động. Ảnh không chắc chắn: ghi lý do, giữ pending/excluded; không tạo nhãn đoán.

Sau khi P3 rà từng ảnh, nhãn, giấy phép, nhóm nguồn và tính đầy đủ, cập nhật status=approved và reviewer=P3 trong CSV. Đây không thay cho kiểm tra chéo P4.

## 5. Build và kiểm tra

```powershell
python -m unittest discover -s ai/tests -v
python ai/src/prepare/validate_dataset.py --report data/s02/validation_report.json
python ai/src/prepare/validate_dataset.py --build --report data/s02/validation_report.json
```

Công cụ kiểm tra mapping, nhóm không chồng tập, cặp ảnh/nhãn đã duyệt, giải mã JPEG, trùng pixel kể cả ảnh demo, ID và tọa độ khung, nền; thống kê số ảnh chứa từng lớp và số box. Không bắt được mọi ảnh gần trùng hoặc nhóm đặt sai: P3/P4 cần rà bằng mắt. Chỉ xuất dataset khi train và val đều có ảnh duyệt; không ghi đè bộ output đã tồn tại. Exit code 2 = chưa đủ train/val, 1 = có lỗi. Danh sách thiếu lớp được báo ngay cả khi train/val có ảnh.

Sau build, dùng `ai/data/processed/s02/data.yaml` (đường dẫn tuyệt đối được sinh trên máy đang build) để làm đầu vào YOLO. `ai/configs/data.yaml` là cấu hình mẫu portable, không phải file dùng trực tiếp để train. Nếu chuyển máy, build lại. Chạy kiểm thử nạp train/val bằng môi trường Ultralytics/PyTorch đã được nhóm chốt phiên bản; không cần model hoặc huấn luyện:

```powershell
python ai/src/prepare/check_yolo_load.py
```

Script gọi YOLODataset để đọc toàn bộ train và val (tham khảo [Ultralytics data.dataset](https://docs.ultralytics.com/reference/data/dataset/) và [data.utils](https://docs.ultralytics.com/reference/data/utils/)). Đã chạy loader trên bộ thử. Bộ chính thức đang chờ duyệt. Ghi lại output thực tế trước khi đóng thẻ. Không huấn luyện khi dữ liệu thiếu.

## 6. Lô 02-A và bàn giao

Lô 02-A trả về gồm 3 ảnh trùng từng byte với demo S01. Xem [đối chiếu](demo_labels/README.md) và mở [So_sanh_02A.html](So_sanh_02A.html). Giữ riêng 17 khung, không cộng vào 34 khung pilot. Lô [02-B](BATCH_02B.md) do Nguyễn Huy Đức (P2) cung cấp và gán nhãn. Chỉ ảnh 06 khớp cảnh `s02_014`. Không coi lô này là xác nhận cho toàn bộ các ID được phân công. Giữ 19 khung nhận được ngoài thống kê bộ thử. Bốn thư mục phân công ban đầu nằm trong gói V5. Các ảnh, nhãn và bản xem trước thuộc gói bàn giao riêng. Để kiểm tra trên bản clone, chép ba thư mục raw, annotations và processed từ ai/data của gói V5 sang ai/data của bản clone sạch.

Xem [báo cáo](TESTS.md) và [thông tin bổ sung](CANDIDATES_NEXT.md). Giữ nguyên test Công trình C cho giai đoạn sau. Tập test công khai chỉ phục vụ kiểm tra dữ liệu. Không huấn luyện hoặc dùng kết quả nạp để kết luận độ chính xác.

## 7. Rà lại sau S02 · SKYIN-10

Ngày 29/12/2026, chưa ghi nhận tệp trả về 02-C (P5) và 02-D (P4). Các dòng `awaiting_return` chỉ là phân công. P5 có 011, 013, 016. P4 có 004, 015. Mỗi người còn nhận ba ảnh demo riêng. Không đưa ảnh demo vào các tập. Nguồn 04 đã đồng bộ với manifest của P2. 06 chỉ để đối chiếu với 014 ở val, không tạo ảnh học mới. Loại 09 khỏi phạm vi tường.

Mở phiếu ngoại tuyến trong gói V7. P4 làm 02-D trước khi xem nhãn nháp. P3 và P4 mỗi người rà 12 cặp độc lập. Ưu tiên 003, 005, 009, 014, 015 và 016. Mỗi người xuất một JSON sau khi rà xong. Phiếu ghi vai trò tự khai, cần xác nhận đúng người gửi. Đặt hai phiếu và thư mục `tra_ve` cạnh dự án hoặc thay đường dẫn ở ví dụ. Chỉ để JSON của 02-C, 02-D trong thư mục này.

```powershell
python ai/src/prepare/close_s02.py --returns ../tra_ve
python ai/src/prepare/close_s02.py --p3 ../S02_P3.json --p4 ../S02_P4.json
```

Mỗi lần chạy ghi báo cáo cục bộ tại `ai/data/processed/s02_receipts/report.json`. Có thể kết hợp ba tham số. Kiểm tra khung chưa ghép, thời gian và ghi chú trước khi thêm `--apply` vào lệnh. Chỉ P3 thực hiện bước này. Tệp trả về được đối chiếu theo lớp và IoU từ 0,5, đánh số khung từ 0. Kết quả tự động không thay đổi nhãn nguồn. Bộ so sánh giữ nguyên các ảnh chưa thống nhất ở trạng thái chờ. Chỉ cập nhật `approved` khi cả hai phiếu đồng ý với cùng phiên bản ảnh, nguồn và nhãn. Không dùng lại phiếu cũ sau khi sửa nhãn. Nếu phải chỉnh khung, tái tạo phiếu và rà lại.

Khi có đủ ảnh train và val đã duyệt, chạy hai lệnh sau từ thư mục dự án.

```powershell
python ai/src/prepare/validate_dataset.py --build --report data/s02/validation_report.json
if ($LASTEXITCODE -eq 0) { python ai/src/prepare/check_yolo_load.py }
```

Bộ thử w0 trước đây tách riêng. Chỉ dùng như bằng chứng chạy thử. Sau khi duyệt cần kiểm tra lại cỡ mẫu, bổ sung nguồn thực địa và huấn luyện lại trên bộ chính thức trước khi báo cáo kết quả chính thức.
