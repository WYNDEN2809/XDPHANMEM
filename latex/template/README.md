# Thư mục đặt Template LaTeX của trường (`latex/template/`)

Hiện tại trường **chưa cung cấp template chính thức**, nên báo cáo tạm dùng lớp `\documentclass[12pt,a4paper]{report}` kết hợp `XeLaTeX`, `babel` (tiếng Việt) và `fontspec`.

## Hướng dẫn tích hợp khi nhận được template (`.cls` / `.sty`)

1. Sao chép các tệp `.cls`, `.sty`, logo trường vào thư mục `latex/template/` này.
2. Nếu dùng lớp `.cls` mới, cập nhật duy nhất dòng `\documentclass` (dòng 6) trong [`../main.tex`](../main.tex) và khối trang bìa (nếu template có macro `\maketitle` riêng).
3. Chỉnh phần `[KHU VỰC TEMPLATE]` (dòng 10–29) trong [`../preamble.tex`](../preamble.tex) để nạp gói `.sty` hoặc tránh xung đột gói (`geometry`, `hyperref`, `fontspec`).
4. Cập nhật thông số lề và macro hành chính trong [`../metadata.tex`](../metadata.tex).
5. **Không sửa** nội dung và cấu trúc các tệp chương trong `latex/chapters/`.
