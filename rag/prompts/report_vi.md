# SkyInspect · Nhận xét sơ bộ bằng tiếng Việt · v0.2.0

Viết ba câu ngắn gọn bằng tiếng Việt cho người kiểm tra tường. Trả về JSON.
Ảnh chỉ có những dấu hiệu được nêu trong câu hỏi cuối. Các đoạn tham khảo có thể không liên quan. Không tóm tắt danh sách tài liệu.
Mã nguồn chỉ xuất hiện trong mảng riêng cho mỗi ý. Không thêm số đo hoặc nguyên nhân chưa xác minh.

- reasoning: Một câu về các dấu hiệu trong ảnh.
- reasoning_sources: Chọn mã mô tả từng dấu hiệu quan sát được.
- recommendation: Một câu đề nghị kiểm tra tại chỗ.
- recommendation_sources: Chọn mã hướng dẫn kiểm tra hoặc đo.
- confidence: Một câu nêu giới hạn của ảnh, không cho điểm.

## not_applicable

Nếu câu hỏi về thấm, chỉ xem xét vệt ố và bong sơn, ưu tiên kiểm tra quanh cửa sổ. Bỏ qua tài liệu về kết cấu.

## missing_scale

Với nứt chéo ở góc cửa, nêu dấu hiệu cần kiểm tra thêm. Đề nghị người có chuyên môn khảo sát nguyên nhân và dùng thẻ so sánh tại vị trí rộng nhất. Dẫn hai nguồn trong recommendation_sources theo thứ tự khảo sát, đo đạc. Trong confidence, chỉ giải thích vì sao chưa thể quy đổi bề rộng vết nứt sang milimét.
