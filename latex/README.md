# Báo cáo đồ án SkyInspect (LaTeX)

Thư mục `latex/` chứa mã nguồn **một báo cáo đồ án tổng hợp duy nhất** cho toàn nhóm (`P1`–`P5`). Cấu trúc nội dung các chương được tách biệt hoàn toàn khỏi định dạng mẫu (`.cls`/`.sty`) để dễ thay template chính thức của trường khi được cung cấp.

## 1. Yêu cầu biên dịch

- **Trình biên dịch bắt buộc:** `XeLaTeX` (hỗ trợ Unicode tiếng Việt và `fontspec`).
- **Gợi ý cài đặt:**
  - Windows: [MiKTeX](https://miktex.org/) (bật chế độ tự cài gói khi cần) hoặc TeX Live + Perl (nếu dùng `latexmk`).
  - Linux / CI: TeX Live (`texlive-xetex`, `texlive-lang-other`, `texlive-fonts-recommended`, `latexmk`).
- **Phông chữ:** tự động ưu tiên `Times New Roman` (Windows), dự phòng `TeX Gyre Termes` / `DejaVu Serif` (Linux/CI).

## 2. Cách biên dịch

Chạy trong thư mục `latex/`:

```bash
# Cách 1: dùng latexmk (khuyên dùng)
latexmk -xelatex -outdir=build main.tex

# Cách 2: dùng Makefile
make
make clean

# Cách 3: gọi xelatex trực tiếp (nếu máy chưa có Perl cho latexmk)
mkdir -p build
xelatex -output-directory=build main.tex
bibtex build/main
xelatex -output-directory=build main.tex
xelatex -output-directory=build main.tex
```

Tệp kết quả nằm ở `latex/build/main.pdf` (mặc định bị loại trừ trong `.gitignore`).

## 3. Quy ước chèn hình ảnh

- Hình ảnh dùng chung giữa `docs/` và báo cáo đặt tại `docs/figures/`.
- Hình ảnh riêng của báo cáo đặt tại `latex/figures/`.
- `preamble.tex` đã cấu hình `\graphicspath{{figures/}{../docs/figures/}}`, nên chỉ cần gọi `\includegraphics[width=0.85\textwidth]{ten_anh.png}`.

## 4. Thay thế template của trường sau này

Xem hướng dẫn chi tiết tại [template/README.md](template/README.md). Khi có `.cls`/`.sty` của trường, chỉ chỉnh `main.tex` (dòng `\documentclass`), `preamble.tex` và `metadata.tex`; **không sửa cấu trúc các tệp trong `chapters/`**.
