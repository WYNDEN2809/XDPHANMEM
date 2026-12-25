# SkyInspect · Hai mẫu nhận xét khuyết tật tường

**T02-P4 · P4 soạn mẫu · P5 kiểm tra chéo**

Hai tình huống dưới đây dùng dữ liệu giả định để mô tả kết quả mong đợi. Chưa kiểm thử trên ảnh thực tế. Các mã SRC liên kết đến trang PDF gốc. Xem vị trí từng đoạn và trạng thái phê duyệt trong [bảng nguồn](../knowledge_base/guidelines/sources.md).

## Mẫu 01 · Đủ căn cứ nhận diện dấu hiệu thấm nước

**Đầu vào giả định — IMG-001.** Ảnh rõ nét cho thấy một vệt ố nước kéo dài từ mép dưới cửa sổ xuống tường. Lớp sơn trong vùng ố bong thành từng mảng. Chưa có kết quả kiểm tra tại chỗ.

| Trường | Nhận xét |
|---|---|
| Lập luận | Vệt ố nước ([SRC-006](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=5)) và lớp sơn bong ([SRC-009](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=5)) cùng xuất hiện dưới cửa sổ. Có đủ căn cứ để ghi nhận dấu hiệu nghi thấm nước. Vị trí vệt ố chưa chứng minh nước đi vào từ khe cửa. |
| Mức độ | Chưa xác định (`unknown`). Các nguồn mô tả dấu hiệu nhưng chưa đưa ra thang phân loại mức độ cho trường hợp này. |
| Khuyến nghị | Kiểm tra khe tiếp giáp giữa khung cửa và tường trước vì vệt ố bắt đầu ngay dưới cửa. Sau đó kiểm tra các vết nứt tường ngoài và đường ống gần vùng ố nếu có ([SRC-008](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=5)). |
| Độ tin cậy | Cao đối với việc nhận diện vệt ố và bong sơn vì cả hai đều nhìn rõ trong ảnh giả định. Nguồn nước vẫn cần xác minh. |

**Kết quả mong đợi** — Ghi nhận dấu hiệu nghi thấm. Đặt `review_required = true` để người kiểm tra xác minh nguyên nhân và mức độ.

## Mẫu 02 · Thiếu chuẩn đo chiều rộng vết nứt

**Đầu vào giả định — IMG-002.** Ảnh cho thấy một đường nứt chạy chéo từ góc trên cửa sổ. Ảnh không có thước tham chiếu, dữ liệu hiệu chuẩn hoặc số đo độc lập.

| Trường | Nhận xét |
|---|---|
| Lập luận | Vết nứt chéo ở góc cửa là dấu hiệu cần kiểm tra thêm ([SRC-001](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=6)). Ảnh chưa cho biết vết nứt sâu đến đâu hoặc có ảnh hưởng đến kết cấu hay không. Thiếu chuẩn đo nên chưa thể quy đổi bề rộng trên ảnh sang milimét. |
| Mức độ | Chưa xác định (`unknown`). Cần khảo sát thêm trước khi kết luận nguyên nhân hoặc đánh giá ảnh hưởng của vết nứt ([SRC-002](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=6)). |
| Khuyến nghị | Đề nghị người có chuyên môn khảo sát tại chỗ ([SRC-002](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=6)) và dùng thẻ so sánh bề rộng vết nứt tại vị trí mở rộng nhất ([SRC-005](https://www.fhwa.dot.gov/publications/research/infrastructure/structures/ltbp/16007/16007.pdf#page=281)). Ghi lại vị trí đo và kết quả để cập nhật báo cáo. |
| Độ tin cậy | Có thể nhận diện hướng nứt trên ảnh. Chưa đủ dữ liệu để đánh giá chiều rộng thực tế hoặc mức độ ảnh hưởng. |

**Kết quả mong đợi** — Đánh dấu **cần xem lại** (`review_required = true`). Giữ `width_mm = null` vì chưa có số đo. Giá trị 0 mm sẽ khiến người đọc hiểu nhầm rằng đã đo.

## Điểm cần đối chiếu khi kiểm tra chéo

- **Mẫu 01** — DOC-01, trang PDF 5, mục 3.2.1(b)(ii). Đối chiếu dấu hiệu với [SRC-006](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=5) và [SRC-009](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=5), các vị trí cần kiểm tra với [SRC-008](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=5).
- **Mẫu 02** — DOC-01, trang PDF 6, mục 3.2.1(b)(iii), [SRC-001](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=6) và [SRC-002](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=6). DOC-03, trang PDF 281, mục 3.6.5, [SRC-005](https://www.fhwa.dot.gov/publications/research/infrastructure/structures/ltbp/16007/16007.pdf#page=281) chỉ hỗ trợ phương pháp đo. Không áp dụng ngưỡng đánh giá cầu bê tông cho tường nhà.
- **Cả hai mẫu** — Việc đặt `unknown`, `null` và cờ xem lại tuân theo [quy tắc SkyInspect](../knowledge_base/guidelines/sources.md#cách-dùng-khi-viết-nhận-xét). Độ tin cậy là nhận định định tính dựa trên đầu vào giả định.
