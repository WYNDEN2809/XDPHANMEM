# AI Detection Service — SkyInspect (`ai/`)

Mô-đun chuẩn bị dữ liệu, kiểm tra chất lượng ảnh, huấn luyện, đóng gói dịch vụ suy luận và đánh giá mô hình phát hiện khuyết tật tường công trình (họ YOLO).

## Phụ trách

- **P3:** Toàn bộ pipeline AI Detection (`crack`, `damp_seepage`, `paint_peeling`), quy tắc chia tập không rò rỉ và báo cáo đánh giá theo lớp.

## Bắt đầu từ đâu (từ Tuần 1–3)

1. Đọc hướng dẫn gán nhãn tại [../docs/ops/labeling_guideline.md](../docs/ops/labeling_guideline.md) và thiết kế huấn luyện tại [../docs/design/ai_training_design.md](../docs/design/ai_training_design.md).
2. Kiểm tra nguồn dataset & quy tắc tránh rò rỉ tại [../data/README.md](../data/README.md).
3. Đặt dữ liệu cục bộ vào `ai/data/{raw,processed,annotations}/` (đã loại trừ khỏi Git) và chỉ commit danh sách ID tại `ai/data/splits/`.
4. Không commit tệp trọng số (`*.pt`, `*.onnx`) vào `ai/weights/`.

## Cấu trúc thư mục

- `configs/`: cấu hình dataset (`data.yaml`) và cấu hình train các mốc (`train_w0.yaml`, `train_w1.yaml`).
- `data/`: thư mục dữ liệu cục bộ (`.gitignore` ảnh) và `splits/` (danh sách ID `train.txt`, `val.txt`, `test.txt`).
- `src/prepare/`: chuẩn hóa ảnh/nhãn (`normalize.py`) và chia tập theo công trình/tường (`split.py`).
- `src/train/`: kịch bản huấn luyện tái lập có seed cố định (`train.py`).
- `src/infer/`: dịch vụ FastAPI suy luận độc lập (`inference_service.py`) và hậu xử lý NMS/gộp trùng (`postprocess.py`).
- `src/quality/`: sàng lọc ảnh mờ và độ phơi sáng (`blur_light_check.py`).
- `src/evaluate/`: tính `mAP@0.5`, Precision, Recall, F1 theo từng lớp (`metrics.py`, `report.py`).
- `weights/`: lưu cục bộ checkpoint mô hình (không commit `*.pt`).
- `notebooks/`: notebook khảo sát dữ liệu (EDA).

## Sprint S02 – dataset pilot

Dùng [hồ sơ S02](../data/s02/README.md) để tải nguồn công khai, gán nhãn, kiểm tra và build.
`configs/data.yaml` là template; file sử dụng trên máy sau build là
`data/processed/s02/data.yaml`. Không train bộ dữ liệu chưa đủ, không dùng ảnh demo.
