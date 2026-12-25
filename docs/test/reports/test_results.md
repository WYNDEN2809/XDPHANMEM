# SkyInspect · Kết quả kiểm thử cấu trúc nhận xét

**T02-P4 · 24/12/2026 · 12/12 ca đạt**

Trình kiểm tra chấp nhận cả 2 mẫu hợp lệ và từ chối đúng cả 10 mẫu không hợp lệ. Một ca đạt khi kết quả thực tế khớp với kết quả mong đợi.

**Phạm vi** — Kiểm tra [report_schema.json](../../../rag/schemas/report_schema.json) bằng Python, thư viện `jsonschema` 4.26.0 và `Draft202012Validator`. Bản thân schema đã vượt qua bước `check_schema`. Hai đầu vào lấy từ mảng `examples`, tương ứng với [hai mẫu nhận xét giả định](../../../rag/examples/sample_reports.md).

## 1. Hai mẫu hợp lệ

| Ca | Đầu vào | Mong đợi | Thực tế | Kết quả | Điểm cần đối chiếu |
|---|---|---|---|---|---|
| TC01 | IMG-001 | Chấp nhận | Chấp nhận · 0 lỗi | Đạt | Ghi nhận dấu hiệu nghi thấm, giữ mức độ chưa xác định. |
| TC02 | IMG-002 | Chấp nhận | Chấp nhận · 0 lỗi | Đạt | Thiếu chuẩn đo, để trống số đo bằng `null` và yêu cầu xem lại. |

## 2. Mười mẫu không hợp lệ

Mỗi ca bắt đầu từ bản gốc IMG-002 và chỉ thay đổi trường ghi trong bảng. Các thay đổi không cộng dồn. Cột thực tế liệt kê các quy tắc JSON Schema báo lỗi, mỗi quy tắc chỉ ghi một lần trong cùng ca.

| Ca | Thay đổi trên IMG-002 | Mong đợi | Thực tế | Kết quả | Lý do |
|---|---|---|---|---|---|
| TC03 | Bỏ `reasoning` | Từ chối | Từ chối · `required` | Đạt | Thiếu trường bắt buộc. |
| TC04 | Bỏ `severity` | Từ chối | Từ chối · `required` | Đạt | Thiếu trường bắt buộc. |
| TC05 | Bỏ `recommendation` | Từ chối | Từ chối · `required` | Đạt | Thiếu trường bắt buộc. |
| TC06 | Bỏ `confidence` | Từ chối | Từ chối · `required` | Đạt | Thiếu trường bắt buộc. |
| TC07 | `"width_mm": 2` | Từ chối | Từ chối · `type` | Đạt | Thiếu chuẩn đo nên 2 mm không có căn cứ. |
| TC08 | `"width_mm": 0` | Từ chối | Từ chối · `exclusiveMinimum`, `type` | Đạt | Số 0 không thay thế được giá trị chưa đo. Bề rộng dạng số phải lớn hơn 0. |
| TC09 | `"review_required": false` | Từ chối | Từ chối · `const` | Đạt | Cả mức độ chưa xác định và tình trạng thiếu chuẩn đo đều yêu cầu xem lại. |
| TC10 | `"severity": "low"` | Từ chối | Từ chối · `const` | Đạt | Khi thiếu chuẩn đo, mẫu này phải giữ mức độ `unknown`. |
| TC11 | `"sources": []` | Từ chối | Từ chối · `minItems` | Đạt | Danh sách phải có ít nhất một mã nguồn. |
| TC12 | `"confidence": " "` | Từ chối | Từ chối · `pattern` | Đạt | Chuỗi chỉ có một dấu cách, thiếu nội dung đánh giá. |

## 3. Kiểm tra lại

1. Mở `rag/schemas/report_schema.json` và khởi tạo `Draft202012Validator` với toàn bộ schema.
2. Chạy `iter_errors` cho `examples[0]` và `examples[1]`. Cả hai danh sách lỗi phải rỗng.
3. Với từng ca TC03–TC12, sao chép mới `examples[1]`, áp dụng thay đổi trong bảng và đối chiếu lỗi trả về.

**Giới hạn** — Kết quả chỉ xác nhận 12 hành vi của schema trên dữ liệu giả định. TC11 kiểm tra danh sách nguồn rỗng. Việc mã SRC có tồn tại trong [sources.md](../../../rag/knowledge_base/guidelines/sources.md) và có hỗ trợ đúng nhận xét hay không cần được kiểm tra riêng. Chưa thử trên ảnh thực tế hoặc chạy toàn bộ hệ thống RAG.
