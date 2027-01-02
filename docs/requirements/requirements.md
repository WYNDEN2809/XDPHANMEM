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

---

# SkyInspect – Thiết kế dữ liệu và hợp đồng API (SKYIN-8 · S02 · G1)

> Phụ trách: P1 – Dương Đình Kiên.
> Kiểm tra chéo: P2 – Nguyễn Huy Đức.
> Đầu vào: T01-P1, T01-P5.
> Phạm vi: thiết kế dữ liệu và hợp đồng API cho luồng kiểm tra một ảnh.
> Chưa triển khai xác thực thật, cơ sở dữ liệu thật và xử lý AI thật.

## 1. Quan hệ dữ liệu

```mermaid
erDiagram
    BUILDINGS ||--o{ WALLS : contains
    WALLS ||--o{ INSPECTIONS : has
    INSPECTIONS ||--o{ IMAGES : contains

    BUILDINGS {
        uuid id PK
        string building_code UK
        string building_name
    }

    WALLS {
        uuid id PK
        uuid building_id FK
        string wall_code UK
        string wall_name
    }

    INSPECTIONS {
        uuid id PK
        uuid wall_id FK
        string inspection_code UK
        date inspection_date
    }

    IMAGES {
        uuid id PK
        uuid inspection_id FK
        string file_name
        string sha256
        string status
    }
```

Sơ đồ trên mô tả các thực thể chính thuộc phạm vi S02.

ERD chi tiết: [erd.puml](../design/erd/erd.puml).

| Quan hệ              | Cardinality | Quy tắc                               |
| -------------------- | ----------- | ------------------------------------- |
| Công trình – Tường   | 1:N         | Mỗi tường thuộc đúng một công trình   |
| Tường – Đợt kiểm tra | 1:N         | Mỗi đợt kiểm tra thuộc đúng một tường |
| Đợt kiểm tra – Ảnh   | 1:N         | Mỗi ảnh thuộc đúng một đợt kiểm tra   |

### Quyết định thiết kế

- Sử dụng UUID làm khóa chính nội bộ.
- Sử dụng building_code, wall_code và inspection_code làm mã nghiệp vụ.
- Không lưu lặp building_id và wall_id trong bảng images.
- Kiểm tra quan hệ thông qua Inspection → Wall → Building.
- Chặn ảnh trùng SHA-256 trong cùng đợt kiểm tra.
- Các trường AI và rà soát được lưu trực tiếp trong hồ sơ ảnh ở S02.
- Các bảng ngoài phạm vi S02 tiếp tục giữ nguyên thiết kế skeleton.

## 2. Quy định trường dữ liệu

### 2.1. Trường bắt buộc khi gửi Request

| Trường          | Kiểu dữ liệu | Ý nghĩa               |
| --------------- | ------------ | --------------------- |
| building_code   | string       | Mã công trình         |
| wall_code       | string       | Mã tường              |
| inspection_code | string       | Mã đợt kiểm tra       |
| file_name       | string       | Tên ảnh JPEG          |
| image_source    | string       | Nguồn ảnh             |
| image_author    | string       | Tác giả ảnh           |
| image_license   | string       | Giấy phép sử dụng ảnh |

### 2.2. Trường tùy chọn

| Trường             | Kiểu dữ liệu       | Ràng buộc              |
| ------------------ | ------------------ | ---------------------- |
| source_video       | string hoặc null   | Tên video nguồn nếu có |
| frame_time_s       | number hoặc null   | Không âm               |
| captured_at        | datetime hoặc null | ISO 8601               |
| gps_lat            | number hoặc null   | Từ -90 đến 90          |
| gps_lon            | number hoặc null   | Từ -180 đến 180        |
| altitude_m         | number hoặc null   | Độ cao                 |
| distance_to_wall_m | number hoặc null   | Lớn hơn 0 nếu có       |

Trong S02, source_video và frame_time_s được điều chỉnh thành trường tùy chọn để hỗ trợ ảnh JPEG không được trích từ video.

Thiếu GPS không làm gián đoạn việc tạo hồ sơ.

### 2.3. Trường do hệ thống cung cấp

| Trường          | Ý nghĩa                         |
| --------------- | ------------------------------- |
| image_id        | UUID của ảnh                    |
| image_width_px  | Chiều rộng ảnh                  |
| image_height_px | Chiều cao ảnh                   |
| file_size_kb    | Dung lượng ảnh, tối đa 20480 KB |
| sha256          | Mã băm SHA-256 gồm 64 ký tự hex |
| uploaded_by     | Người tải ảnh                   |
| status          | Trạng thái xử lý                |
| created_at      | Thời điểm tạo hồ sơ             |

Dung lượng file được quy đổi theo 1 KB = 1024 byte và làm tròn lên số nguyên.

### 2.4. Trường chờ AI hoặc người rà soát

| Trường      | Giá trị ban đầu |
| ----------- | --------------- |
| class_name  | null            |
| confidence  | null            |
| severity    | null            |
| ai_comment  | null            |
| reviewed_by | null            |
| approved_by | null            |

## 3. Quy ước hiển thị dữ liệu thiếu

Response giữ đủ 28 trường bắt buộc của S02. Trường mở rộng `rag_report` có thể vắng mặt hoặc nhận giá trị `null` khi chưa có báo cáo.

Các trường thiếu dữ liệu được trả về dưới dạng null.

| Trường                     | Cách hiển thị    |
| -------------------------- | ---------------- |
| gps_lat, gps_lon           | Chưa có GPS      |
| captured_at                | —                |
| altitude_m                 | —                |
| distance_to_wall_m         | —                |
| source_video, frame_time_s | —                |
| class_name = null          | Chưa phân tích   |
| class_name = unknown       | Chưa rõ          |
| confidence, severity       | —                |
| ai_comment                 | Chưa có nhận xét |
| reviewed_by                | Chưa rà soát     |
| approved_by                | Chưa duyệt       |

Không tự tạo tọa độ GPS hoặc số đo khi dữ liệu không có.

Ba lớp YOLO giữ đúng thứ tự trong `data/classes.txt`:

- 0: crack.
- 1: damp_seepage.
- 2: paint_peeling.

Trong `class_name`, `unknown` chỉ dùng cho hồ sơ nghiệp vụ khi chưa xác định được lớp lỗi. Trong `severity`, `unknown` nghĩa là chưa đủ căn cứ phân mức.

Khi confidence nhỏ hơn 0.70, giao diện hiển thị cờ Cần xem xét.

Severity được xác định bằng quy tắc nghiệp vụ độc lập với LLM.

### 3.1. Đề xuất tích hợp API, RAG và giao diện S03–S04

**Bản thử nghiệm B3, chờ P4 và P5 xác nhận.** [OpenAPI](openapi_sample.yaml) giữ 28 trường bắt buộc và bổ sung `rag_report` tùy chọn.
Script kiểm tra thêm sự khớp nhau của UUID, mức độ và sự tồn tại của mã nguồn trong danh mục. Backend cần kiểm tra lại các quy tắc này khi tích hợp.

| Dữ liệu                 | Quy ước đề xuất                                                                                                                                         |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `confidence`            | Điểm YOLO từ 0 đến 1. Khi chưa có điểm, trả `null`. Chỉ hiện cờ “Cần xem xét” khi có điểm dưới 0.70.                                                    |
| `rag_report`            | Báo cáo theo [schema P4](../../rag/schemas/report_schema.json). Cho phép thiếu trường này ở phản hồi S02. Khi tích hợp, trả `null` nếu chưa có báo cáo. |
| `rag_report.confidence` | Nhận định bằng lời, bắt buộc khi có báo cáo. Không quy đổi thành phần trăm.                                                                             |
| `severity`              | `null` khi chưa đánh giá. Khi đã đánh giá, dùng `low`, `medium`, `high` hoặc `unknown` nếu thiếu căn cứ. Giao diện hiện “Chưa xác định” với `unknown`.  |
| `rag_report.severity`   | Dùng cùng kết quả quy tắc nghiệp vụ với `severity` của ảnh. Khi có báo cáo, hai giá trị phải giống nhau và khác `null`.                                 |
| `image_id`              | API dùng UUID. Nếu báo cáo có `image_id`, giá trị phải trùng UUID của ảnh. Mã minh họa như `IMG-001` chỉ dùng trong ví dụ độc lập.                      |
| `ai_comment`            | Giữ nhận xét ngắn của hồ sơ. Hiển thị riêng lập luận, khuyến nghị và nguồn của báo cáo khi có.                                                          |

**Khi có báo cáo**, P4 cung cấp đủ `reasoning`, `severity`, `recommendation`, `confidence`, `sources` và `review_required`.
Mỗi báo cáo có ít nhất một mã nguồn dạng `SRC-001`, không lặp và có trong [danh mục nguồn](../../rag/knowledge_base/guidelines/sources.md).
Nếu mức độ là `unknown`, bắt buộc `review_required = true`. Giao diện vẫn báo cần rà soát khi cờ này bật, kể cả khi điểm YOLO cao.

Nếu có `width_mm` thì phải có `measurement_status` và ngược lại.

| measurement_status | width_mm     | Điều kiện bổ sung                                |
| ------------------ | ------------ | ------------------------------------------------ |
| `missing_scale`    | `null`       | `severity = unknown` và `review_required = true` |
| `measured`         | Số lớn hơn 0 | Dùng số đo thực tế                               |
| `not_applicable`   | `null`       | Không áp dụng phép đo chiều rộng                 |

**Ví dụ** — YOLO nhận diện vết nứt với điểm 0.82 nhưng ảnh thiếu chuẩn đo.
Giao diện hiển thị điểm 0.82, mức độ “Chưa xác định” và yêu cầu rà soát.

**P5 đối chiếu** [bảng trường giao diện](../design/bang_doi_chieu_truong_s02.md) với mục 3 của S02.
Khi thiếu dữ liệu, dùng “Chưa có GPS”, “Chưa rà soát” và “Chưa duyệt” tương ứng.
Đề xuất ẩn UUID trên màn hình chính, đưa thời điểm chụp, độ cao và khoảng cách vào phần chi tiết ảnh, dùng dấu “—” nếu chưa có giá trị.

## 4. Trạng thái hồ sơ

| Trạng thái   | Ý nghĩa                       |
| ------------ | ----------------------------- |
| UPLOADED     | Đã tiếp nhận ảnh              |
| VALIDATED    | Ảnh đã qua kiểm tra           |
| REJECTED     | Ảnh hoặc dữ liệu không hợp lệ |
| NEEDS_REVIEW | Chờ Inspector rà soát         |
| REVIEWED     | Đã rà soát                    |
| APPROVED     | Đã phê duyệt                  |

## 5. JSON Request mẫu

Endpoint: `POST /api/v1/images`.

Content-Type: `multipart/form-data`.

Request gồm hai thành phần:

- file: tệp JPEG.
- metadata: JSON theo schema ImageCreate.

### Metadata tối thiểu, không có GPS

```json
{
  "building_code": "BLD-001",
  "wall_code": "BLD-001-W-N01",
  "inspection_code": "INS-20261217-01",
  "file_name": "01_crack_in_the_wall.jpg",
  "image_source": "Wikimedia Commons (anh_mau/README.md)",
  "image_author": "Kate Jewell (Geograph)",
  "image_license": "CC BY-SA 2.0"
}
```

File mẫu: [image_create_request_min.json](examples/image_create_request_min.json).

## 6. JSON Response mẫu

HTTP Status: `201 Created`.

```json
{
  "image_id": "3f2b8c1e-5a47-4d0e-9b36-7c1a2e9d4f10",
  "building_code": "BLD-001",
  "wall_code": "BLD-001-W-N01",
  "inspection_code": "INS-20261217-01",
  "file_name": "01_crack_in_the_wall.jpg",
  "image_source": "Wikimedia Commons (anh_mau/README.md)",
  "image_author": "Kate Jewell (Geograph)",
  "image_license": "CC BY-SA 2.0",
  "source_video": null,
  "frame_time_s": null,
  "captured_at": null,
  "gps_lat": null,
  "gps_lon": null,
  "altitude_m": null,
  "distance_to_wall_m": null,
  "image_width_px": 480,
  "image_height_px": 640,
  "file_size_kb": 134,
  "sha256": "ed237d6a25c53dba938772af9c95f310739222841b72727218e376ff55750e30",
  "class_name": null,
  "confidence": null,
  "severity": null,
  "ai_comment": null,
  "uploaded_by": "operator01",
  "reviewed_by": null,
  "approved_by": null,
  "status": "VALIDATED",
  "created_at": "2026-12-17T10:20:00+07:00"
}
```

File mẫu: [image_record_response.json](examples/image_record_response.json).

Kích thước ảnh, dung lượng và SHA-256 được tính trực tiếp từ ảnh JPEG thật trong thư mục anh_mau/.

UUID, tài khoản người tải, thời gian tạo và trạng thái xử lý là dữ liệu giả định phục vụ kiểm thử hợp đồng API.

## 7. Danh sách JSON mẫu

| File                                                                      | Nội dung                            |
| ------------------------------------------------------------------------- | ----------------------------------- |
| [building.json](examples/building.json)                                   | Công trình                          |
| [wall.json](examples/wall.json)                                           | Tường                               |
| [inspection.json](examples/inspection.json)                               | Đợt kiểm tra                        |
| [image_create_request_min.json](examples/image_create_request_min.json)   | Request tối thiểu                   |
| [image_create_request_full.json](examples/image_create_request_full.json) | Request có metadata giả định đầy đủ |
| [image_record_response.json](examples/image_record_response.json)         | Response thiếu GPS                  |
| [image_record_ai_done.json](examples/image_record_ai_done.json)           | Response giả định sau xử lý AI      |
| [image_record_rag.json](examples/image_record_rag.json)                   | Báo cáo giả định khi thiếu chuẩn đo |

## 8. Hợp đồng OpenAPI

Phiên bản: OpenAPI 3.1.0, hợp đồng mẫu 0.3.0.

File đặc tả: [openapi_sample.yaml](openapi_sample.yaml).

OpenAPI tham chiếu trực tiếp [schema P4](../../rag/schemas/report_schema.json). Khi kiểm thử, giữ nguyên cấu trúc thư mục repo và [danh mục nguồn](../../rag/knowledge_base/guidelines/sources.md).

### Endpoint

| Method | Endpoint                  | Chức năng     | HTTP Status |
| ------ | ------------------------- | ------------- | ----------- |
| POST   | /api/v1/images            | Tạo hồ sơ ảnh | 201         |
| GET    | /api/v1/images/{image_id} | Xem hồ sơ ảnh | 200         |

### Mã lỗi dự kiến

| HTTP Status | Error Code       | Ý nghĩa                   |
| ----------: | ---------------- | ------------------------- |
|         404 | NOT_FOUND        | Không tìm thấy tài nguyên |
|         409 | DUPLICATE_IMAGE  | Ảnh trùng trong cùng đợt  |
|         413 | FILE_TOO_LARGE   | Ảnh vượt quá 20 MiB       |
|         415 | NOT_JPEG         | Không phải ảnh JPEG       |
|         422 | CORRUPT_FILE     | Tệp ảnh bị hỏng           |
|         422 | VALIDATION_ERROR | Metadata không hợp lệ     |

Ví dụ cấu trúc phản hồi lỗi:

```json
{
  "code": "DUPLICATE_IMAGE",
  "message": "Image already exists in this inspection."
}
```

Các endpoint và mã lỗi trên là hợp đồng thiết kế S02. Việc triển khai backend và xác thực thuộc các thẻ tiếp theo.

## 9. Kết quả kiểm thử

Script: [validate_examples.py](validate_examples.py).

Kết quả chi tiết: [ket_qua_kiem_tra.txt](ket_qua_kiem_tra.txt).

### Lệnh chạy lại

```powershell
py -m pip install PyYAML "jsonschema[format]" openapi-spec-validator
py docs/requirements/validate_examples.py
```

### Kết quả thực tế

| Nhóm kiểm thử                   | Số ca | Kết quả |
| ------------------------------- | ----: | ------- |
| OpenAPI hợp lệ                  |     1 | PASS    |
| JSON mẫu S02 hợp lệ             |     7 | PASS    |
| Thiếu GPS                       |     2 | PASS    |
| Dữ liệu không hợp lệ bị từ chối |    11 | PASS    |
| Nhãn nghiệp vụ unknown          |     1 | PASS    |
| Tích hợp hợp đồng API và RAG    |    35 | PASS    |
| Tổng cộng                       |    57 | PASS    |

Kết quả cuối cùng:

```text
ALL TESTS PASSED
```

Kết quả xác nhận JSON phù hợp với lược đồ thiết kế. Chưa phải kết quả kiểm thử HTTP, upload file thật, xử lý AI hoặc cơ sở dữ liệu.

## 10. Điều kiện đóng thẻ SKYIN-8

- [x] Hoàn thành sơ đồ quan hệ công trình, tường, đợt và ảnh.
- [x] Xác định trường bắt buộc và tùy chọn.
- [x] Có quy ước hiển thị dữ liệu thiếu.
- [x] Hoàn thành JSON Request và Response.
- [x] Hoàn thành OpenAPI 3.1 mẫu.
- [x] JSON mẫu vượt qua kiểm tra lược đồ.
- [x] Hồ sơ mẫu thiếu GPS vẫn hợp lệ theo schema.
- [ ] Hoàn thành khoanh ảnh lô 02-A và báo cáo P3.
- [ ] Đính kèm liên kết Pull Request.
- [ ] Ghi nhận kết quả kiểm tra chéo của P2.

Bàn giao tiếp: T03-P1, T03-P2.
