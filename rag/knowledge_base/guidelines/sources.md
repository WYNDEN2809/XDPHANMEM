# SkyInspect · Bảng nguồn RAG cho khuyết tật tường

**T02-P4 · P4 phụ trách · P5 kiểm tra chéo · Chờ nhóm duyệt nguồn**

Mỗi mã SRC trỏ đến một đoạn hoặc nhóm ý trong tài liệu gốc. Nội dung tiếng Việt là bản diễn giải. Bấm vào số trang để mở PDF. Nếu trình duyệt mở trang đầu, nhập số trang PDF rồi tìm tiêu đề tiếng Anh trong bảng.

## Danh mục tài liệu

| Mã | Tài liệu gốc | Cơ quan | Phạm vi sử dụng |
|---|---|---|---|
| DOC-01 | [Building Maintenance Guidebook – Chapter 3](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf) | Buildings Department, Hong Kong | Dấu hiệu và nguyên nhân có thể gặp. Số trang tính từ tệp chương 3 riêng. |
| DOC-02 | [Conservation Technical Handbook – Volume 3, Facades](https://www.ura.gov.sg/-/media/Corporate/Guidelines/Conservation/Best-Practices/Volume-3-Facades.pdf) | Urban Redevelopment Authority, Singapore | Bảo trì lớp sơn trên mặt tường trát trong bối cảnh bảo tồn công trình. |
| DOC-03 | [Long-Term Bridge Performance Program Protocols](https://www.fhwa.dot.gov/publications/research/infrastructure/structures/ltbp/16007/16007.pdf) | Federal Highway Administration, Hoa Kỳ | Tham khảo cách đo vết nứt bê tông dự ứng lực trên cầu. Không áp dụng ngưỡng của cầu cho tường nhà. |

## 1. Nứt tường (Crack)

| Mã nguồn | Tài liệu và trang PDF | Vị trí đoạn hướng dẫn | Nội dung dùng cho RAG |
|---|---|---|---|
| SRC-001 | [DOC-01 · tr. 6](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=6) | 3.2.1(b)(iii) · Symptoms/Phenomenon · ý 2–4 | Vết nứt dài liên tục ngang tường, nứt chéo ở góc cửa hoặc nứt kèm vệt gỉ là những dấu hiệu cần kiểm tra thêm về kết cấu. |
| SRC-002 | [DOC-01 · tr. 6](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=6) | 3.2.1(b)(iii) · Possible Causes · toàn đoạn, đặc biệt câu cuối | Lún nền, chuyển vị, quá tải hoặc vật liệu xuống cấp đều có thể gây nứt. Cần khảo sát chi tiết để xác định nguyên nhân trước khi sửa chữa. |
| SRC-003 | [DOC-01 · tr. 7](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=7) | 3.2.1(b)(v) · Symptoms/Phenomenon · ý 1–3 | Các dạng nứt có thể gặp ở lớp hoàn thiện gồm nứt mảnh như sợi tóc, nứt đa hướng và nứt ở chỗ tường tiếp giáp dầm hoặc cột. |
| SRC-004 | [DOC-01 · tr. 7](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=7) | 3.2.1(b)(v) · Possible Causes · câu 1–2 | Vết nứt do co ngót có thể giới hạn trong lớp hoàn thiện. Chỉ dựa vào hình dạng trên ảnh thì chưa thể xác nhận độ sâu. |
| SRC-005 | [DOC-03 · tr. 281](https://www.fhwa.dot.gov/publications/research/infrastructure/structures/ltbp/16007/16007.pdf#page=281) | Mục 3.6 → 3.6.5 · câu hướng dẫn đo độ mở | Dùng thẻ so sánh bề rộng vết nứt để đo tại chỗ có độ mở lớn nhất. |

## 2. Thấm nước và ẩm mốc (Damp/Seepage)

| Mã nguồn | Tài liệu và trang PDF | Vị trí đoạn hướng dẫn | Nội dung dùng cho RAG |
|---|---|---|---|
| SRC-006 | [DOC-01 · tr. 5](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=5) | 3.2.1(b)(ii) · Symptoms/Phenomenon · ý 1 và 3 | Vệt ố nước và nước nhỏ giọt là hai dấu hiệu có thể gặp khi nước thấm vào công trình. |
| SRC-007 | [DOC-01 · tr. 5](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=5) | 3.2.1(b)(ii) · Symptoms/Phenomenon · ý 4–6 | Các biểu hiện đi kèm có thể gồm nấm mốc, hư hỏng bê tông, lớp trát hoặc gạch ốp và vệt gỉ. |
| SRC-008 | [DOC-01 · tr. 5](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=5) | 3.2.1(b)(ii) · Possible Causes · đoạn ngay dưới danh sách dấu hiệu | Các vị trí cần xem xét gồm vết nứt tường ngoài, bê tông rỗ tổ ong, khe cửa sổ bị hở, màng chống thấm mái và đường ống bị hỏng. |

## 3. Bong tróc sơn (Paint peeling)

| Mã nguồn | Tài liệu và trang PDF | Vị trí đoạn hướng dẫn | Nội dung dùng cho RAG |
|---|---|---|---|
| SRC-009 | [DOC-01 · tr. 5](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=5) | 3.2.1(b)(ii) · Symptoms/Phenomenon · ý 2 | Bong sơn có thể đi kèm thấm nước. Riêng dấu hiệu này chưa đủ để xác định nguyên nhân. |
| SRC-010 | [DOC-02 · tr. 33](https://www.ura.gov.sg/-/media/Corporate/Guidelines/Conservation/Best-Practices/Volume-3-Facades.pdf#page=33) | Chapter 2 – Plasterwork → Maintenance · đoạn đầu, câu 1–2 | Sơn tạo màng không tương thích có thể giữ ẩm, che khuất tình trạng lớp trát và khiến hư hỏng tiến triển. |
| SRC-011 | [DOC-02 · tr. 33](https://www.ura.gov.sg/-/media/Corporate/Guidelines/Conservation/Best-Practices/Volume-3-Facades.pdf#page=33) | Chapter 2 – Plasterwork → Maintenance · chú thích “Far right” cạnh ảnh minh họa | Sơn phủ lên lớp sơn đang bong hoặc trên nền đã hư hỏng có thể làm bề mặt tường sần sùi hoặc rỗ. |

## Cách dùng khi viết nhận xét

- Ghi mã SRC cạnh nhận xét để P5 đối chiếu. Ví dụ, khi ảnh cho thấy cả vệt ố và bong sơn, dẫn SRC-006 và SRC-009. Chỉ ghi nghi ngờ thấm nước nếu chưa xác minh nguyên nhân.
- Khi ảnh thiếu chuẩn đo và không có số đo độc lập, đặt `width_mm = null` và `review_required = true`. Đây là quy tắc xử lý của SkyInspect. SRC-005 chỉ mô tả cách đo trực tiếp.
- Các đoạn trên chưa cung cấp thang phân loại nhẹ, trung bình và nặng áp dụng chung cho tường. Khi thiếu căn cứ phân loại, đặt `severity = "unknown"` và đánh dấu cần xem lại.

