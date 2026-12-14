# infra/docker/backend.Dockerfile — Image khung cho FastAPI Backend và Worker
# Owner: P2 · Gate: Tuần 2 · Trạng thái: skeleton

FROM python:3.11-slim

WORKDIR /app

# TODO (P2, Tuần 2): Sao chép backend/requirements.txt, cài phụ thuộc và cấu hình entrypoint uvicorn/celery.
COPY backend /app/backend

EXPOSE 8000
CMD ["python", "-m", "http.server", "8000"]
