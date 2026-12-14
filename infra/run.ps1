# infra/run.ps1 — Kịch bản dựng môi trường SkyInspect cho máy Windows (GPU VRAM >= 4 GB)
# Owner: P2 · Gate: Tuần 2 · Trạng thái: skeleton

$ErrorActionPreference = "Stop"
$EnvFile = Join-Path $PSScriptRoot ".env"

if (-not (Test-Path $EnvFile)) {
    Write-Host "[SkyInspect] Chưa có infra/.env. Hãy sao chép infra/.env.example thành infra/.env và điền cấu hình."
    exit 1
}

Write-Host "[SkyInspect] Skeleton script — TODO (P2, Tuần 2): kiểm tra GPU VRAM, khởi chạy docker compose và pre-pull qwen2.5:3b."
# docker compose -f (Join-Path $PSScriptRoot "docker-compose.yml") up -d
