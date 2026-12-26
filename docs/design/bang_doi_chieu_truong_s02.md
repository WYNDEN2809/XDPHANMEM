# Bảng đối chiếu tên trường UI ↔ API — SkyInspect S02 (T02-P5)

**Phụ trách:** P5 (Đinh Trọng Nghĩa) · **Kiểm tra chéo:** P1 (Dương Đình Kiên)

**Nguồn:** [OpenAPI](../requirements/openapi_sample.yaml) · [JSON mẫu](../requirements/examples/image_record_ai_done.json) · [Bản phác Figma](https://www.figma.com/design/Dg7C6ExgQeGQi0u9pZcEvN/SkyInspect---Phac-thao?node-id=35-2&t=vefGMVKGGLGhHHcX-1)

## Đối chiếu trường

Bảng đối chiếu ba trạng thái trên Figma với các trường trong OpenAPI. Dấu `—` ở màn đã chọn thể hiện giá trị `null` trong JSON mẫu. Các trường chưa hiển thị được ghi rõ để thuận tiện rà soát.

| Trường API | Hiển thị trên bản phác Figma | Ghi chú |
| :--- | :--- | :--- |
| `file` | Nút **Chọn ảnh** ở màn chưa chọn và màn lỗi | Tệp ảnh gửi trong request. |
| `building_code`, `wall_code`, `inspection_code` | Header màn đã chọn và màn lỗi | Mã công trình, tường và đợt kiểm tra. |
| `image_id` | Chưa hiển thị | ID bản ghi ảnh. |
| `file_name` | Header và Metadata màn đã chọn | `01_crack_in_the_wall.jpg`. |
| `image_source`, `image_author`, `image_license` | Dòng nguồn ảnh dưới Metadata màn đã chọn | Nguồn, tác giả và giấy phép. |
| `source_video`, `frame_time_s` | Metadata màn đã chọn: `—` | JSON mẫu có giá trị `null`. |
| `captured_at`, `gps_lat`, `gps_lon`, `altitude_m`, `distance_to_wall_m` | Chưa hiển thị | Các trường có trong API. |
| `image_width_px`, `image_height_px` | Metadata màn đã chọn: `480 × 640` | Chiều rộng và chiều cao ảnh. |
| `file_size_kb` | Metadata màn đã chọn: `134` | Dung lượng ảnh theo JSON mẫu. |
| `sha256` | Metadata màn đã chọn: giá trị rút gọn | Giá trị đầy đủ có trong JSON mẫu. |
| `class_name` | Kết quả phân loại: `crack` | Lớp trong JSON mẫu. |
| `confidence`, `severity` | Kết quả phân loại: `0.82`, `medium` | Giá trị trong JSON mẫu. |
| `ai_comment` | Kết quả phân loại: nhận xét mẫu | Nội dung từ JSON mẫu. |
| `uploaded_by`, `reviewed_by`, `approved_by` | Thông tin quy trình: `operator01`, `—`, `—` | Hai trường sau là `null` trong JSON mẫu. |
| `status` | Màn đã chọn: `NEEDS_REVIEW` → nhãn **Cần kiểm tra** | **Tải ảnh thất bại** ở màn lỗi là nhãn giao diện, không phải giá trị `status`. |
| `created_at` | Thông tin quy trình màn đã chọn | Thời điểm tạo bản ghi trong JSON mẫu. |
| `ErrorResponse.code`, `ErrorResponse.message` | Chữ đỏ trong khung tải ảnh ở màn lỗi | Minh họa `DUPLICATE_IMAGE` và thông báo ảnh đã tồn tại trong cùng đợt kiểm tra. |

## Chỗ báo lỗi

Màn lỗi đặt mã lỗi và thông báo ngay trong khung tải ảnh. Bản phác minh họa trường hợp ảnh trùng: HTTP `409`, mã `DUPLICATE_IMAGE`. OpenAPI còn mô tả lỗi `404` không tìm thấy, `413` tệp quá lớn, `415` tệp không phải JPEG và `422` tệp hỏng hoặc dữ liệu không hợp lệ.

Ba màn hình là bản phác tĩnh: chưa chọn ảnh, đã chọn ảnh và tải ảnh thất bại.
