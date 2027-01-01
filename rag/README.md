# Local RAG Reporting Pipeline — SkyInspect (`rag/`)

Mô-đun nghiên cứu và lập báo cáo khuyết tật cục bộ bằng **bge-m3 + ChromaDB + Ollama (`qwen2.5:3b` Q4_K_M)** kèm kiểm soát đầu ra chặt chẽ.

## Chạy thử hai truy vấn

Chạy từ thư mục gốc `XDPHANMEM` với Python 3.11 trở lên và Ollama đang hoạt động. Trên Windows, nếu đã có môi trường `rag/.venv` và kho 11 đoạn, chỉ cần chạy lệnh sau trong PowerShell.

```powershell
.\rag\.venv\Scripts\python.exe -m rag.src.cli --output rag/examples/query_results.json
```

Bỏ `--output rag/examples/query_results.json` để chỉ xem kết quả trên màn hình. CLI ghi tệp khi cả hai báo cáo đều hợp lệ. Nếu chạy lần đầu trên máy mới, chuẩn bị môi trường và nạp kho trước.

```powershell
python -m venv rag/.venv
.\rag\.venv\Scripts\python.exe -m pip install "./rag[dev]"
ollama pull bge-m3
ollama pull qwen2.5:3b-instruct-q4_K_M
.\rag\.venv\Scripts\python.exe -m rag.src.store.chroma_client ingest
.\rag\.venv\Scripts\python.exe -m rag.src.store.chroma_client stats
```

CLI dùng mô tả giả định trong [hai mẫu nhận xét](examples/sample_reports.md) kèm câu hỏi cho từng ảnh. Mỗi truy vấn được nhúng bằng `bge-m3`. ChromaDB xếp tối đa năm đoạn theo cosine giảm dần. Ollama nhận cả năm đoạn qua `/api/chat`. Chương trình giới hạn trích dẫn theo nhóm khuyết tật và mục tài liệu, rồi kiểm tra từng báo cáo theo [lược đồ](schemas/report_schema.json).

### Kết quả ngày 01/01/2027

| Mẫu | Độ trễ Qwen | Kết quả tóm tắt | Nguồn được trích |
| --- | ---: | --- | --- |
| IMG-001 | `6869.9 ms` *(nạp lạnh)* | Vệt ố và bong sơn gợi ý thấm nước. Cần kiểm tra quanh cửa sổ để xác minh nguyên nhân. | SRC-006, SRC-008, SRC-009 |
| IMG-002 | `2605.9 ms` *(đã nạp sẵn)* | Nứt chéo ở góc cửa. Thiếu chuẩn đo nên giữ `width_mm = null`. Cần đo trực tiếp ở vị trí rộng nhất. | SRC-001, SRC-002, SRC-005 |

[Kết quả JSON](examples/query_results.json) lưu câu truy vấn, thứ hạng, điểm cosine, phiên bản mô hình và prompt, thời gian gọi Qwen tính bằng mili giây và từng báo cáo (từ lượt chạy khi bật Airplane Mode). Chi tiết số đo bộ nhớ, log chạy ngoại tuyến và đối chiếu tiêu chí đóng thẻ xem tại [báo cáo kết quả thử T03-P4](../docs/test/reports/t03_p4_rag_offline_results.md). Câu chữ và thời gian có thể thay đổi giữa các lần chạy.

Hai mẫu dùng mô tả văn bản, chưa xử lý ảnh thật. Qwen viết lập luận, khuyến nghị và độ tin cậy định tính. Chương trình đặt `severity = "unknown"` và `review_required = true` vì tài liệu chưa có thang phân mức. Ngưỡng điểm số trong thiết kế tổng thể chưa áp dụng cho hai mẫu này.

Chạy kiểm thử tự động ngoại tuyến bằng `.\rag\.venv\Scripts\python.exe -m pytest rag/tests -q`.

### Đo bộ nhớ và độ trễ

Đo ngày `01/01/2027` trên Windows (PowerShell), GPU **NVIDIA GeForce RTX 4060 Laptop GPU** (`8188 MiB` VRAM), sử dụng `nvidia-smi`, `ollama ps`, `Get-Process *ollama*` và `Measure-Command`. Dung lượng lưu trữ trên đĩa (`ollama list`): `bge-m3:latest` là `1.2 GB`, `qwen2.5:3b-instruct-q4_K_M` là `1.9 GB`.

| Trạng thái | VRAM (`nvidia-smi`) | `ollama ps` | RAM tiến trình `ollama*` | Độ trễ đo được |
| --- | ---: | --- | ---: | --- |
| Rảnh *(sau `ollama stop`)* | `200 MiB` | Trống | `50.4 MB` (`37.8 + 12.6`) | — |
| Nạp `bge-m3` (`ingest` 11 đoạn) | `955 MiB` *(+755 MiB)* | `bge-m3:latest` · `664 MB` (`100% GPU`, ctx `4096`) | `44.6 MB` (`32.5 + 12.1`) | Tổng lệnh lần đầu: `9547.4 ms`; trong Python: `6204.1–6606.9 ms` *(nạp lạnh)*, `704.3–859.7 ms` *(đã nạp sẵn)* |
| Gọi `qwen2.5:3b` *(cùng `bge-m3`)* | `3125 MiB` *(+2170 MiB)* | `qwen2.5:3b-instruct-q4_K_M` · `2.2 GB` + `bge-m3:latest` · `664 MB` (`100% GPU`, ctx `4096`) | `53.5 MB` (`41.3 + 12.2`) | IMG-001 *(nạp lạnh Qwen)*: `6602.9–6961.3 ms`; IMG-002 *(đã nạp sẵn)*: `2578.7–2617.1 ms` |

- Cả hai mô hình đều chạy `100% GPU`, nên RAM của tiến trình `ollama*` ở mức thấp (`~45–54 MB`) và phần lớn bộ nhớ nằm trên VRAM.
- Tổng VRAM tăng thêm khi giữ đồng thời `bge-m3` và `qwen2.5:3b-instruct-q4_K_M` là **`+2925 MiB`** (máy dùng tổng `3125 MiB`). Riêng pipeline RAG chạy vừa trong GPU `4 GB`, nhưng khi chạy chung với YOLO trên máy `4 GB` VRAM sẽ sát ngưỡng và cần xếp hàng đợi tuần tự hoặc xả mô hình sau mỗi bước.

### Kiểm thử khi ngắt Internet hoàn toàn

Đã bật **Airplane Mode** trên Windows, tắt và khởi động lại Ollama cục bộ (`ollama serve`), sau đó chạy lần lượt các lệnh sau tại thư mục gốc `XDPHANMEM`:

```powershell
ollama list
.\rag\.venv\Scripts\python.exe -m rag.src.store.chroma_client ingest --repeat 2
.\rag\.venv\Scripts\python.exe -m rag.src.store.chroma_client show SRC-006
.\rag\.venv\Scripts\python.exe -m rag.src.cli --output rag/examples/query_results.json
```

- `ingest --repeat 2`: cả `[Lan 1]` (`6204.1 ms`) và `[Lan 2]` (`859.7 ms`) đều giữ `truoc=11 -> sau=11`, `dim=1024` (không tạo bản trùng).
- `show SRC-006`: mở đúng đoạn `[SRC-006] DOC-01 · tr. 5 · 3.2.1(b)(ii)` (`damp_seepage`, `rag/knowledge_base/guidelines/sources.md:29`).
- `rag.src.cli`: cả hai báo cáo `IMG-001` (`6869.9 ms`) và `IMG-002` (`2605.9 ms`) đều vượt qua kiểm tra `report_schema.json`; `ollama serve` xử lý cục bộ tại `127.0.0.1` (`POST /api/chat -> 200`).

### Cách khởi động lại sau khi đã cài

Sau khi đã cài xong `rag/.venv` và tải hai mô hình về máy, những lần mở máy tiếp theo **không cần Internet** và **không cần đăng nhập tài khoản Ollama**:

1. **Khởi động Ollama cục bộ:** mở ứng dụng Ollama (chạy nền ở khay hệ thống) hoặc chạy `ollama serve` trong một cửa sổ PowerShell riêng. Kiểm tra mô hình sẵn có bằng:
   ```powershell
   ollama list
   ```
2. **Kiểm tra kho ChromaDB:** mở PowerShell tại thư mục gốc `XDPHANMEM` và kiểm tra kho còn đủ 11 đoạn:
   ```powershell
   .\rag\.venv\Scripts\python.exe -m rag.src.store.chroma_client stats
   ```
   Nếu thư mục `rag/chroma_data` chưa có (hoặc vừa bị xóa vì không lưu trong Git), nạp lại kho bằng:
   ```powershell
   .\rag\.venv\Scripts\python.exe -m rag.src.store.chroma_client ingest
   ```
3. **Chạy lại truy vấn mẫu hoặc tra cứu nguồn:**
   ```powershell
   .\rag\.venv\Scripts\python.exe -m rag.src.store.chroma_client show SRC-006
   .\rag\.venv\Scripts\python.exe -m rag.src.cli --output rag/examples/query_results.json
   ```
4. **Giải phóng VRAM sau khi dùng (tùy chọn):**
   ```powershell
   ollama stop bge-m3
   ollama stop qwen2.5:3b-instruct-q4_K_M
   ```
   *(Nếu lần gọi đầu ngay sau khi khởi động lại Ollama bị quá thời gian chờ trên máy chậm/CPU, chạy lại lệnh một lần nữa hoặc tăng `generation.timeout_seconds` trong `configs/rag.yaml`.)*

## Phụ trách

- **P4:** Kho tri thức, nhúng văn bản, truy xuất top-k (`k = 5`), câu lệnh có cấu trúc theo phiên bản, kiểm tra lược đồ, confidence gate (`τ = 0.70`), quy tắc mức độ nghiêm trọng độc lập và thực nghiệm đối chứng.

## Nguyên tắc an toàn bắt buộc

1. Kiểm tra bản ghi đầu vào trước khi nhúng và trước khi gọi LLM (không tự tạo số đo hoặc tọa độ bị thiếu).
2. Đầu ra LLM bắt buộc tuân thủ schema `REASONING / SEVERITY / RECOMMENDATION / CONFIDENCE`.
3. Nếu sai schema hoặc `CONFIDENCE < τ (0.70)` → kích hoạt `fallback.py` và gắn cờ `needs_review`.
4. Quy tắc mức độ nghiêm trọng (`src/rules/severity_rules.py`) chạy độc lập ngoài LLM.
5. Tuần 1–8 chỉ nạp tài liệu hướng dẫn (`knowledge_base/guidelines/`); từ Tuần 9 chỉ upsert hồ sơ đã được kỹ sư xác minh (`upsert_verified_only.py`).
6. Mọi thay đổi prompt phải tăng phiên bản trong `prompts/CHANGELOG.md` để phục vụ audit trail.

## Bắt đầu từ đâu (từ Tuần 1–2)

1. Đọc thiết kế pipeline tại [../docs/design/rag_pipeline_design.md](../docs/design/rag_pipeline_design.md).
2. Kiểm tra cấu hình cơ sở trong `configs/rag.yaml` và mẫu prompt tại `prompts/report_vi.md`.
3. Dữ liệu vector lưu cục bộ tại `chroma_data/` (đã loại trừ trong `.gitignore`).

## Sản phẩm S02 (T02-P4) — Bảng nguồn, lược đồ và hai mẫu nhận xét có nguồn

- [knowledge_base/guidelines/sources.md](knowledge_base/guidelines/sources.md) — bảng nguồn RAG cho 3 nhóm khuyết tật tường (`DOC-01`–`DOC-03`, `SRC-001`–`SRC-011`) và quy tắc sử dụng khi viết nhận xét.
- [examples/sample_reports.md](examples/sample_reports.md) — hai mẫu nhận xét giả định (Mẫu 01 đủ căn cứ dấu hiệu thấm nước, Mẫu 02 thiếu chuẩn đo chiều rộng vết nứt) và điểm đối chiếu cho P5.
- [schemas/report_schema.json](schemas/report_schema.json) — JSON Schema (Draft 2020-12) kiểm tra cấu trúc nhận xét 4 trường kèm thông tin truy nguồn và cờ `review_required`.
- [../docs/test/reports/test_results.md](../docs/test/reports/test_results.md) — báo cáo kiểm thử lược đồ `report_schema.json` (12/12 ca đạt).

## Sản phẩm S03 (T03-P4) — Chạy Qwen cục bộ, đo bộ nhớ và kiểm thử ngoại tuyến

- [src/store/chroma_client.py](src/store/chroma_client.py) — nạp bảng nguồn bằng `bge-m3` vào ChromaDB (`cosine`, upsert không trùng) và tra cứu đúng đoạn theo mã `SRC-xxx`.
- [src/cli.py](src/cli.py) — lệnh chạy hai truy vấn thử cục bộ với `qwen2.5:3b-instruct-q4_K_M` và kiểm tra đầu ra theo lược đồ.
- [examples/query_results.json](examples/query_results.json) — kết quả JSON đầy đủ của hai truy vấn thử (`IMG-001`, `IMG-002`) từ lần chạy khi ngắt Internet.
- [../docs/test/reports/t03_p4_rag_offline_results.md](../docs/test/reports/t03_p4_rag_offline_results.md) — báo cáo đo RAM/VRAM, độ trễ, log kiểm thử khi bật Airplane Mode và đối chiếu điều kiện đóng thẻ T03-P4.
