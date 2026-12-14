# infra/docker/ollama.Dockerfile — Image khung Ollama kèm bước tải trước qwen2.5:3b (Q4_K_M)
# Owner: P2, P4 · Gate: Tuần 2 · Trạng thái: skeleton

FROM ollama/ollama:latest

# TODO (P2/P4, Tuần 2): Bổ sung entrypoint/script tự kiểm tra và pull model qwen2.5:3b (Q4_K_M)
# hoặc tạo model tùy chỉnh từ infra/ollama/Modelfile phục vụ chạy ngoại tuyến.
EXPOSE 11434
