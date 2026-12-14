# infra/docker/ai.Dockerfile — Image khung cho dịch vụ suy luận YOLO (AI Detection)
# Owner: P2, P3 · Gate: Tuần 4 · Trạng thái: skeleton

FROM python:3.11-slim

WORKDIR /app

# TODO (P2/P3, Tuần 4): Chốt base image CUDA phù hợp máy GPU VRAM >= 4 GB và cấu hình uvicorn cho inference_service.py.
COPY ai /app/ai

EXPOSE 8001
CMD ["python", "-m", "http.server", "8001"]
