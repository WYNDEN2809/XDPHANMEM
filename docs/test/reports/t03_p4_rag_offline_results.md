# SkyInspect · Kết quả thử Local RAG, đo bộ nhớ và chạy ngoại tuyến

**T03-P4 · 01/01/2027 · Đạt toàn bộ điều kiện đóng thẻ**

Pipeline Local RAG (`bge-m3` + ChromaDB + Ollama `qwen2.5:3b-instruct-q4_K_M`) đã được đo tài nguyên bộ nhớ, đo độ trễ nạp/sinh và kiểm thử chạy hoàn toàn khi bật **Airplane Mode** sau khi khởi động lại Ollama. Tất cả điều kiện đóng thẻ của **T03-P4** đều đạt.

**Phạm vi & môi trường thực nghiệm**
- **Hệ điều hành / Shell:** Windows, Windows PowerShell tại thư mục gốc `XDPHANMEM`, môi trường Python `rag/.venv`.
- **GPU:** NVIDIA GeForce RTX 4060 Laptop GPU (`8188 MiB` VRAM).
- **Kho vector:** ChromaDB cục bộ (`rag/chroma_data`), collection `skyinspect_kb`, độ đo `cosine`, `11` đoạn (`SRC-001`–`SRC-011`) trích từ [sources.md](../../../rag/knowledge_base/guidelines/sources.md).
- **Mô hình Ollama cục bộ (`127.0.0.1:11434`):**
  - `bge-m3:latest` (`790764642607`, `1.2 GB` trên đĩa, vector `1024` chiều).
  - `qwen2.5:3b-instruct-q4_K_M` (`357c53fb659c`, `1.9 GB` trên đĩa, lượng tử hóa `Q4_K_M`, `temperature = 0.1`, `prompt_version = v0.2.0`).

---

## 1. Đo RAM / VRAM và độ trễ

Trước khi đo, giải phóng toàn bộ mô hình đang nạp trong Ollama bằng `ollama stop bge-m3` và `ollama stop qwen2.5:3b-instruct-q4_K_M`. Ở mỗi bước, đo lần lượt bằng `nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv`, `ollama ps` và `Get-Process *ollama*, python`.

| Trạng thái | VRAM (`nvidia-smi`) | Chênh lệch VRAM | `ollama ps` | RAM tiến trình `ollama*` | Độ trễ đo được |
| --- | ---: | ---: | --- | ---: | --- |
| Rảnh *(baseline)* | `200 MiB / 8188 MiB` | `0 MiB` | Trống | `50.4 MB` (`ollama`: `37.8`, `ollama app`: `12.6`) | — |
| Sau khi nạp `bge-m3` (`ingest` 11 đoạn) | `955 MiB / 8188 MiB` | `+755 MiB` | `bge-m3:latest` · `664 MB` · `100% GPU` · ctx `4096` (`llamacpp`) | `44.6 MB` (`ollama`: `32.5`, `ollama app`: `12.1`) | Tổng `Measure-Command`: `9547.4 ms`; trong Python (`ingest --repeat 2`): `6204.1–6606.9 ms` *(nạp lạnh)*, `704.3–859.7 ms` *(đã nạp sẵn)* |
| Sau khi gọi `qwen2.5:3b` *(cùng `bge-m3`)* | `3125 MiB / 8188 MiB` | `+2925 MiB` *(+2170 MiB so với chỉ có `bge-m3`)* | `qwen2.5:3b-instruct-q4_K_M` · `2.2 GB` + `bge-m3:latest` · `664 MB` · `100% GPU` · ctx `4096` (`llamacpp`) | `53.5 MB` (`ollama`: `41.3`, `ollama app`: `12.2`) | IMG-001 *(nạp lạnh Qwen)*: `6602.9–6961.3 ms`; IMG-002 *(đã nạp sẵn)*: `2578.7–2617.1 ms` |

**Thông số sinh văn bản ghi nhận từ log `ollama serve` (IMG-002, lượt chạy offline lúc `23:15:44`):**
- `POST "/api/chat"` từ `127.0.0.1` → HTTP `200`, thời gian phản hồi `2.6s`.
- `prompt eval time`: `258.31 ms / 389 tokens` (`1505.93 tokens/s`).
- `eval time`: `2311.35 ms / 155 tokens` (`66.63 tokens/s`).
- `total time`: `2569.67 ms / 544 tokens`.

**Nhận xét cho cấu hình mục tiêu 4 GB VRAM (bàn giao P2/P3):**
- Cả `bge-m3` và `qwen2.5:3b-instruct-q4_K_M` chạy `100% GPU` chiếm tổng cộng **`+2925 MiB`** VRAM (`3125 MiB` toàn hệ thống), nên chạy ổn định trên GPU `8 GB` và bản thân pipeline RAG vẫn nằm gọn trong `4 GB` VRAM.
- Khi tích hợp thêm mô hình phát hiện YOLO trên máy `4 GB` VRAM ở các tuần sau, bộ nhớ sẽ sát hoặc vượt ngưỡng `4 GB`; hàng đợi xử lý nên chạy tuần tự từng giai đoạn và xả mô hình sau mỗi bước.

---

## 2. Kiểm thử chạy khi ngắt Internet hoàn toàn

**Quy trình thực hiện:**
1. Bật **Airplane Mode** trên Windows (ngắt toàn bộ Wi-Fi / Internet).
2. Thoát hẳn Ollama và khởi động lại bằng `ollama serve` trong lúc máy đang ngắt mạng.
3. Chạy lần lượt `ollama list`, `ingest --repeat 2`, `show SRC-006` và `rag.src.cli --output rag/examples/query_results.json`.

### Đối chiếu điều kiện đóng thẻ T03-P4

| Tiêu chí kiểm tra | Lệnh thực thi | Kết quả thực tế | Đánh giá |
| --- | --- | --- | --- |
| Mô hình sẵn có cục bộ sau khi khởi động lại không cần mạng | `ollama list` | Hiện đủ `qwen2.5:3b-instruct-q4_K_M` (`1.9 GB`) và `bge-m3:latest` (`1.2 GB`) | Đạt |
| Nạp lại kho không tạo bản trùng | `.\rag\.venv\Scripts\python.exe -m rag.src.store.chroma_client ingest --repeat 2` | `[Lan 1]` `truoc=11 -> sau=11` (`6204.1 ms`); `[Lan 2]` `truoc=11 -> sau=11` (`859.7 ms`), `dim=1024`, `metric=cosine` | Đạt |
| Mã nguồn mở đúng đoạn tài liệu | `.\rag\.venv\Scripts\python.exe -m rag.src.store.chroma_client show SRC-006` | Mở đúng `[SRC-006] DOC-01 · tr. 5 · 3.2.1(b)(ii) · Symptoms/Phenomenon · ý 1 và 3` (`damp_seepage`, `sources.md:29`) | Đạt |
| Chạy 2 truy vấn mẫu hợp lệ schema khi ngắt Internet | `.\rag\.venv\Scripts\python.exe -m rag.src.cli --output rag/examples/query_results.json` | Trả về đủ `IMG-001` (`6869.9 ms`) và `IMG-002` (`2605.9 ms`), hợp lệ theo `report_schema.json`, `ollama serve` xử lý tại `127.0.0.1` (`200`) | Đạt |

### Trích lục log chạy ngoại tuyến

```text
PS D:\GiThub\XDPM\XDPhanMem\XDPHANMEM> ollama list
NAME                          ID              SIZE      MODIFIED
qwen2.5:3b-instruct-q4_K_M    357c53fb659c    1.9 GB    About an hour ago
bge-m3:latest                 790764642607    1.2 GB    2 hours ago

PS D:\GiThub\XDPM\XDPhanMem\XDPHANMEM> .\rag\.venv\Scripts\python.exe -m rag.src.store.chroma_client ingest --repeat 2
[Lan 1] collection=skyinspect_kb metric=cosine dim=1024 truoc=11 -> sau=11 (da xu ly 11 doan trong 6204.1 ms)
[Lan 2] collection=skyinspect_kb metric=cosine dim=1024 truoc=11 -> sau=11 (da xu ly 11 doan trong 859.7 ms)

PS D:\GiThub\XDPM\XDPhanMem\XDPHANMEM> .\rag\.venv\Scripts\python.exe -m rag.src.store.chroma_client show SRC-006
[SRC-006] DOC-01 · tr. 5 · 3.2.1(b)(ii) · Symptoms/Phenomenon · ý 1 và 3
  Nhom loi : damp_seepage
  Tep      : rag/knowledge_base/guidelines/sources.md:29
  PDF      : https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/bmg/ch3-1.pdf#page=5
  Noi dung : Vệt ố nước và nước nhỏ giọt là hai dấu hiệu có thể gặp khi nước thấm vào công trình.
```

Log phía server Ollama khi bật Airplane Mode:

```text
[GIN] 2027/01/01 - 23:15:44 | 200 | 2.6s | 127.0.0.1 | POST "/api/chat"
```

*(Ảnh chụp màn hình PowerShell và `ollama serve` kèm biểu tượng Airplane Mode trên thanh taskbar được đính kèm trực tiếp tại PR và thẻ Jira T03-P4.)*

---

## 3. Kết quả hai truy vấn thử

Chi tiết đầy đủ lưu tại [rag/examples/query_results.json](../../../rag/examples/query_results.json) (`embedding_model = bge-m3`, `collection = skyinspect_kb`, `count = 11`, `quantization = Q4_K_M`, `prompt_version = v0.2.0`).

| Mẫu | Top-5 truy xuất (`source_id` · cosine) | Nguồn được trích | `latency_ms` | Kiểm soát an toàn & nội dung tóm tắt |
| --- | --- | --- | ---: | --- |
| `IMG-001` | `SRC-009` (`0.713219`), `SRC-008` (`0.707633`), `SRC-006` (`0.705240`), `SRC-001` (`0.682808`), `SRC-007` (`0.675898`) | `SRC-006`, `SRC-008`, `SRC-009` | `6869.9` | `severity = "unknown"`, `review_required = true`, `width_mm = null`. Nhận định vệt ố nước và bong sơn là dấu hiệu nghi thấm nước; khuyến nghị kiểm tra quanh cửa sổ, vết nứt, bê tông rỗ tổ ong, khe cửa sổ, màng chống thấm và đường ống. |
| `IMG-002` | `SRC-005` (`0.658842`), `SRC-001` (`0.644510`), `SRC-004` (`0.607536`), `SRC-008` (`0.579000`), `SRC-002` (`0.547727`) | `SRC-001`, `SRC-002`, `SRC-005` | `2605.9` | `severity = "unknown"`, `review_required = true`, `measurement_status = "missing_scale"`, `width_mm = null`. Không tự bịa số đo milimét; khuyến nghị người có chuyên môn khảo sát và dùng thẻ so sánh đo bề rộng tại vị trí rộng nhất. |

---

## 4. Cách khởi động lại và kiểm tra lại sau khi đã cài

Sau khi đã cài `rag/.venv` và kéo hai mô hình về máy, không cần Internet và không cần đăng nhập tài khoản Ollama:

1. Mở ứng dụng Ollama (hoặc chạy `ollama serve` ở một cửa sổ PowerShell riêng) và xác nhận `ollama list` có `bge-m3:latest` và `qwen2.5:3b-instruct-q4_K_M`.
2. Tại thư mục gốc `XDPHANMEM`, chạy `.\rag\.venv\Scripts\python.exe -m rag.src.store.chroma_client stats`. Nếu chưa có `rag/chroma_data`, chạy `.\rag\.venv\Scripts\python.exe -m rag.src.store.chroma_client ingest`.
3. Chạy lại kiểm chứng không trùng (`ingest --repeat 2`), mở nguồn (`show SRC-006`) và hai truy vấn thử (`rag.src.cli`).
4. Chạy bộ unit test ngoại tuyến: `.\rag\.venv\Scripts\python.exe -m pytest rag/tests -q`.

**Giới hạn** — Hai truy vấn sử dụng mô tả văn bản giả định trong [sample_reports.md](../../../rag/examples/sample_reports.md), chưa nối đầu ra phát hiện từ ảnh thật của YOLO. Máy thử có GPU `8 GB` VRAM nên hiệu năng chạy đồng thời với YOLO trên máy mục tiêu `4 GB` VRAM cần tiếp tục kiểm chứng khi ghép worker ở các sprint sau.
