# SkyInspect – requirements.md (SKYIN-3 · S01 · G1 Nền tảng)

> P1 phụ trách · P5 kiểm tra chéo. Phạm vi: **luồng kiểm tra một ảnh**, phục vụ bản phác một màn hình.
> Ảnh JPEG là một khung hình trích từ video drone có sẵn (nhóm không bay drone). Ngoài phạm vi sprint: nhập lô, video, nhật ký bay, hỏi đáp, bản đồ tường 2D, báo cáo tổng hợp.

## 1. Luồng một ảnh (các bước cần thiết)

| #   | Bước                                                      | Ai làm                     | Trạng thái sau bước         |
| --- | --------------------------------------------------------- | -------------------------- | --------------------------- |
| 1   | Chọn Công trình → Tường → Đợt kiểm tra                    | Operator                   | –                           |
| 2   | Tải lên 1 ảnh JPEG                                        | **Operator (đưa ảnh vào)** | `UPLOADED`                  |
| 3   | Kiểm tra tệp: đúng JPEG, ≤ 20 MB, không hỏng, không trùng | Hệ thống                   | `VALIDATED` hoặc `REJECTED` |
| 4   | AI phát hiện khuyết tật và tạo nhận xét                   | Hệ thống                   | `NEEDS_REVIEW`              |
| 5   | Xem ảnh, sửa lớp/mức độ/nhận xét nếu sai                  | **Inspector (kiểm tra)**   | `REVIEWED`                  |
| 6   | Phê duyệt kết quả                                         | **Inspector (duyệt)**      | `APPROVED`                  |

Admin không tham gia luồng này (chỉ quản lý người dùng và cấu hình).

## 2. Ví dụ điền mẫu cho bản phác (dữ liệu giả định, thay bằng dữ liệu thật)

| Nhóm       | Trường                                                | Ví dụ                                                                       | Nguồn / Bắt buộc                            |
| ---------- | ----------------------------------------------------- | --------------------------------------------------------------------------- | ------------------------------------------- |
| Công trình | `building_code` · `building_name`                     | `BLD-001` · Chung cư Sunrise – Block A                                      | Operator nhập · Có                          |
| Tường      | `wall_code` · `wall_name`                             | `BLD-001-W-N01` · Mặt Bắc, tầng 5–8                                         | Operator nhập · Có                          |
| Đợt        | `inspection_code` · `inspection_date`                 | `INS-20261217-01` · `2026-12-17`                                            | Hệ thống sinh · Operator chọn               |
| Ảnh        | `file_name`                                           | `drone_blockA_north_f000012.jpg`                                            | Hệ thống sinh · Có                          |
| Ảnh        | `source_video` · `frame_time_s`                       | `drone_blockA_north.mp4` · `12.0`                                           | Operator nhập · Có                          |
| Ảnh        | `image_width_px` × `image_height_px` · `file_size_kb` | `3840 × 2160` · `1850`                                                      | Hệ thống đọc                                |
| Ảnh        | `sha256` (phát hiện trùng)                            | `a3f9…c71e`                                                                 | Hệ thống tính                               |
| AI         | `class_name`                                          | `crack` · `damp_seepage` · `paint_peeling` · `unknown` ("Chưa rõ")          | Hệ thống                                    |
| AI         | `confidence` · `severity`                             | `0.82` · `medium`                                                           | Hệ thống (dưới `0.70` → cờ **Cần xem xét**) |
| AI         | `ai_comment`                                          | "Vết nứt mảnh chạy gần thẳng đứng, nên theo dõi và đo lại tại hiện trường." | P4 viết mẫu; gắn nhãn "do AI tạo"           |
| Quy trình  | `uploaded_by` · `reviewed_by` · `approved_by`         | `operator01` · `inspector01` · `inspector01`                                | Hệ thống ghi                                |
| Quy trình  | `status`                                              | `NEEDS_REVIEW`                                                              | Hệ thống                                    |

Quy ước: mã viết hoa, trường `snake_case`. Video không có EXIF/GPS nên các trường đó để trống, không chặn luồng. `severity` do rule quyết định, không do LLM.

## 3. Điều kiện đóng thẻ

- [ ] P5 chỉ được từng trường ở mục 2 trên bản phác, và giải thích đúng: **ai đưa ảnh vào** (Operator), **ai kiểm tra** (Inspector), **ai duyệt** (Inspector).
- [ ] Liên kết sản phẩm / PR: `<dán link>`
- [ ] Kết quả thử thực tế (4 ca): ảnh hợp lệ · tệp không phải JPEG · tệp hỏng · ảnh trùng → ghi kết quả vào: `<…>`
- [ ] P5 kiểm tra lại rồi chuyển **Đã xong**. Bàn giao tiếp: T01-P5, T02-P1.
