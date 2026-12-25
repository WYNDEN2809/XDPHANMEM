# Dữ liệu ảnh & Dataset (`data/`)

> **Quan trọng:** Toàn bộ nội dung trong `data/` (ngoại trừ `README.md`, `classes.txt` và metadata/nhãn demo nhỏ trong `data/s02/`) được loại trừ khỏi Git qua `.gitignore`. **Tuyệt đối không commit ảnh thật, ảnh công khai hay tệp nhãn nặng vào kho mã nguồn.**

## 1. Nguồn dữ liệu dự kiến

| Nguồn dữ liệu | Mục đích sử dụng | Giấy phép & Lưu ý sử dụng | Cách lấy / xin phép |
|---|---|---|---|
| **SDNET2018** | Khởi động / tham khảo lớp vết nứt (`crack`) | Theo điều khoản học thuật Utah State University (kiểm tra rõ giấy phép trước khi dùng). Lưu ý: nhiều phần là nhãn cả ảnh/mảnh, **không coi là bounding box** nếu chưa khoanh lại. | Tải từ kho học thuật chính thức của Utah State University; ghi rõ phiên bản tải và trích dẫn trong `latex/refs.bib`. |
| **CODEBRIM** | Khởi động / tham khảo đa lớp khuyết tật bê tông | Theo giấy phép công bố của nhóm tác giả (CVPR 2019); kiểm tra điều khoản nghiên cứu/phi thương mại. | Đăng ký/tải qua trang chính thức CODEBRIM và lưu lại bản sao giấy phép cục bộ. |
| **Ảnh tự chụp / Ảnh drone thực tế của nhóm** | Tinh chỉnh (`w1`, `v2`), tập chọn cấu hình và tập test độc lập (đặc biệt cho 2 lớp `damp_seepage` và `paint_peeling`) | Phải có sự đồng ý bằng văn bản của chủ sở hữu công trình; tuân thủ quy định bay nếu dùng drone; **làm mờ người, biển số xe và khu vực riêng tư** trước khi chia sẻ. | Thu thập theo quy trình [docs/ops/field_protocol_shooting.md](../docs/ops/field_protocol_shooting.md) (P2 & P3 phụ trách). |

## 2. Quy ước chia tập bắt buộc để tránh rò rỉ dữ liệu (Data Leakage)

Áp dụng theo Mục 5 & Mục 6 kế hoạch phân công và [docs/design/ai_training_design.md](../docs/design/ai_training_design.md):

1. **Chia theo công trình và tường**, **tuyệt đối không chia ngẫu nhiên theo ảnh** (vì hai khung hình kế nhau có thể chụp cùng một vết nứt).
2. **Tập huấn luyện (`train`):** dữ liệu công khai đã chuẩn hóa + ảnh thực tế Công trình A, B (trừ các tường để dành cho `val`). Chỉ áp dụng tăng cường ảnh (augmentation) trên tập này.
3. **Tập chọn cấu hình (`val`):** 1–2 tường giữ riêng của Công trình A, B — dùng để chọn trọng số YOLO, `k` và ngưỡng `τ`.
4. **Tập kiểm thử (`test`):** Công trình C tách biệt hoàn toàn (thu thập và cất riêng ở Tuần 11, khóa nhãn ở Tuần 12). Không dùng Công trình C để huấn luyện hoặc tinh chỉnh siêu tham số.
5. **Điểm công bố chính thức** được tính trên tập ảnh thực tế độc lập; dữ liệu công khai chỉ dùng để khởi động mô hình (`w0`).
6. Danh sách ID ảnh từng tập (không chứa tệp ảnh) được quản lý bằng Git tại `ai/data/splits/{train,val,test}.txt`.
