#!/usr/bin/env bash
# infra/run.sh — Kịch bản dựng môi trường SkyInspect cho máy Linux (GPU VRAM >= 4 GB)
# Owner: P2 · Gate: Tuần 2 · Trạng thái: skeleton

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ ! -f "${SCRIPT_DIR}/.env" ]]; then
  echo "[SkyInspect] Chưa có infra/.env. Hãy chạy: cp infra/.env.example infra/.env và điền cấu hình."
  exit 1
fi

echo "[SkyInspect] Skeleton script — TODO (P2, Tuần 2): kiểm tra GPU VRAM, khởi chạy docker compose và pre-pull qwen2.5:3b."
# docker compose -f "${SCRIPT_DIR}/docker-compose.yml" up -d
