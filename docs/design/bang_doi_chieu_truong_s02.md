# Bảng đối chiếu tên trường UI ↔ API — SkyInspect S02 (T02-P5)

**Phụ trách:** P5 (Đinh Trọng Nghĩa) · **Kiểm tra chéo:** P1 (Dương Đình Kiên)

**Nguồn:** [OpenAPI](../requirements/openapi_sample.yaml) · [JSON mẫu](../requirements/examples/image_record_ai_done.json) · [Bản phác Figma](https://www.figma.com/design/Dg7C6ExgQeGQi0u9pZcEvN/SkyInspect---Phac-thao?node-id=35-2&t=vefGMVKGGLGhHHcX-1)

## Hiển thị trên ba màn hình S02

Các bản SVG dưới đây đã cập nhật theo [quy ước dữ liệu thiếu của P1](../requirements/requirements.md). Chọn từng ảnh để xem ở kích thước đầy đủ khi mở tài liệu ngoại tuyến.

| Chưa chọn ảnh | Đã chọn ảnh | Tải ảnh thất bại |
| :---: | :---: | :---: |
| [![Chưa chọn ảnh](wireframes/s02_empty.svg)](wireframes/s02_empty.svg) | [![Đã chọn ảnh](wireframes/s02_selected.svg)](wireframes/s02_selected.svg) | [![Tải ảnh thất bại](wireframes/s02_error.svg)](wireframes/s02_error.svg) |

### Quy ước hiển thị dữ liệu thiếu

API dùng giá trị JSON `null` cho trường thiếu dữ liệu. Giao diện chỉ dùng dấu gạch ngang dài **—** hoặc thông báo theo từng trường. Không hiển thị chữ `null`, không dùng dấu gạch nối `-` thay cho **—** và không gửi ký hiệu hiển thị về API.

| Trạng thái | Dữ liệu | GPS | Người rà soát | Người duyệt |
| :--- | :--- | :--- | :--- | :--- |
| Chưa chọn ảnh hoặc tải thất bại | Chưa có bản ghi ảnh | **—** | **—** | **—** |
| Đã chọn ảnh, tải thành công | Bản ghi có các trường tương ứng bằng `null` | **Chưa có GPS** | **Chưa rà soát** | **Chưa duyệt** |

Màn đã chọn minh họa bản ghi đã lưu và có kết quả AI. Nếu có dữ liệu, hiển thị giá trị thực, kể cả số `0` hợp lệ. Ví dụ, `confidence = 0` vẫn hiện **0** và cờ **Cần xem xét**, còn `confidence = null` hiện **—** và không bật cờ theo ngưỡng.

### Đối chiếu từng trường

| Trường API | Vị trí và cách hiển thị | Ví dụ hoặc cách xử lý khi thiếu dữ liệu |
| :--- | :--- | :--- |
| `file` | Nút **Chọn ảnh** ở màn chưa chọn và màn lỗi | Tệp ảnh gửi trong request. |
| `building_code`, `wall_code`, `inspection_code` | Header màn đã chọn và màn lỗi | Mã công trình, tường và đợt kiểm tra. |
| `image_id` | Ẩn trên cả ba màn hình | Dùng nội bộ để liên kết ảnh với kết quả và báo cáo. |
| `file_name` | Header và Metadata màn đã chọn | `01_crack_in_the_wall.jpg`. |
| `image_source`, `image_author`, `image_license` | Dòng nguồn ảnh dưới Metadata màn đã chọn | Nguồn, tác giả và giấy phép. |
| `source_video`, `frame_time_s` | Metadata · Video nguồn, mốc video | `null` → **—** cho từng trường. |
| `captured_at` | Thông tin chụp · Thời gian chụp | `null` → **—**. Không dùng thời điểm tạo bản ghi thay thế. |
| `gps_lat`, `gps_lon` | Thông tin chụp · GPS (vĩ độ, kinh độ) | Một hoặc cả hai tọa độ là `null` → **Chưa có GPS**. |
| `altitude_m` | Thông tin chụp · Độ cao (m) | `null` → **—**. |
| `distance_to_wall_m` | Thông tin chụp · Khoảng cách đến tường (m) | `null` → **—**. |
| `image_width_px`, `image_height_px` | Metadata màn đã chọn: `480 × 640` | Chiều rộng và chiều cao ảnh. |
| `file_size_kb` | Metadata màn đã chọn: `134` | Dung lượng ảnh theo JSON mẫu. |
| `sha256` | Metadata màn đã chọn: giá trị rút gọn | Giá trị đầy đủ có trong JSON mẫu. |
| `class_name` | Kết quả phân loại · Loại khuyết tật | Mẫu `crack`. Với `null` hiện **Chưa phân tích**, với `unknown` hiện **Chưa rõ**. |
| `confidence` | Kết quả phân loại · Độ tin cậy phát hiện | Mẫu `0.82`. Dưới `0.70` hiện cờ **Cần xem xét**. Với `null` hiện **—**. |
| `severity` | Kết quả phân loại · Mức độ | Mẫu `medium` → **Trung bình**. Với `null` hiện **—**. |
| `ai_comment` | Kết quả phân loại · Nhận xét AI | `null` → **Chưa có nhận xét**. |
| `uploaded_by` | Thông tin quy trình · Người tải ảnh | `operator01`. |
| `reviewed_by` | Thông tin quy trình · Người rà soát | `null` → **Chưa rà soát**. |
| `approved_by` | Thông tin quy trình · Người duyệt | `null` → **Chưa duyệt**. |
| `status` | Màn đã chọn: `NEEDS_REVIEW` → nhãn **Cần kiểm tra** | **Tải ảnh thất bại** ở màn lỗi là nhãn giao diện, không phải giá trị `status`. |
| `created_at` | Thông tin quy trình màn đã chọn | Thời điểm tạo bản ghi trong JSON mẫu. |
| `ErrorResponse.code`, `ErrorResponse.message` | Chữ đỏ trong khung tải ảnh ở màn lỗi | Minh họa `DUPLICATE_IMAGE` và thông báo ảnh đã tồn tại trong cùng đợt kiểm tra. |

## Chỗ báo lỗi

Màn lỗi đặt mã lỗi và thông báo ngay trong khung tải ảnh. Bản phác minh họa trường hợp ảnh trùng: HTTP `409`, mã `DUPLICATE_IMAGE`. OpenAPI còn mô tả lỗi `404` không tìm thấy, `413` tệp quá lớn, `415` tệp không phải JPEG và `422` tệp hỏng hoặc dữ liệu không hợp lệ.

## Đề xuất tích hợp API và báo cáo RAG cho S03–S04

Theo mục 3.1 của bản tổng hợp S02, giao diện sẽ tách hai giá trị cùng tên `confidence` và nhóm thông tin báo cáo trong `rag_report`. Đây là phương án đề xuất cho P1 và P4 đối chiếu. OpenAPI S02 và [lược đồ báo cáo của P4](../../rag/schemas/report_schema.json) vẫn dùng tên trường hiện tại.

| Nguồn hiện tại | Trường đề xuất cho giao diện | Cách hiển thị |
| :--- | :--- | :--- |
| `ImageRecord.confidence` | `detection_confidence` (số từ 0 đến 1 hoặc `null`) | Giữ giá trị YOLO và ngưỡng cảnh báo dưới `0.70` như bảng S02. |
| `ReportComment.confidence` | `rag_report.report_confidence` (chuỗi hoặc `null`) | Hiện nguyên văn nhận định định tính. Chưa có báo cáo thì hiện **—**. Không quy đổi thành phần trăm. |
| `ImageRecord.severity`, `ReportComment.severity` | `severity` ở phần phân loại và `rag_report.severity` ở phần báo cáo | `low` → **Nhẹ**, `medium` → **Trung bình**, `high` → **Nặng**. Đề xuất bổ sung `unknown` cho API khi **Chưa đủ căn cứ**. Giữ `null` khi AI chưa chạy. |
| `ReportComment.review_required` | `rag_report.review_required` (boolean) | Khi `true`, hiện **Cần rà soát** trong báo cáo. Mức độ báo cáo `unknown` luôn yêu cầu rà soát. |
| `ReportComment.sources` | `rag_report.sources` (danh sách mã nguồn) | Hiện các mã `SRC-xxx` cạnh nhận xét, liên kết đến [bảng nguồn](../../rag/knowledge_base/guidelines/sources.md). |
| `ReportComment.measurement_status`, `ReportComment.width_mm` | `rag_report.measurement_status`, `rag_report.width_mm` | Hiển thị chiều rộng vết nứt theo trạng thái đo bên dưới. |

### Chiều rộng vết nứt

| Trạng thái đo | Giá trị `width_mm` | Hiển thị |
| :--- | :--- | :--- |
| `measured` | Số lớn hơn 0 | Giá trị đo kèm đơn vị mm. |
| `missing_scale` | `null` | **Thiếu chuẩn đo**. Báo cáo phải có `severity = unknown` và `review_required = true`. |
| `not_applicable` | `null` | **Không áp dụng**. |
| Không có thông tin đo | Không có trường | **—**. Không tự suy ra số đo từ ảnh. |
