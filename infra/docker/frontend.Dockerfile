# infra/docker/frontend.Dockerfile — Image khung build React + Vite và phục vụ qua Nginx
# Owner: P2, P5 · Gate: Tuần 2–8 · Trạng thái: skeleton

FROM node:20-alpine AS builder
WORKDIR /app
# TODO (P2/P5, Tuần 2): Sao chép frontend/package*.json, chạy npm ci && npm run build.

FROM nginx:1.27-alpine
# TODO (P2/P5, Tuần 2): Sao chép infra/nginx/nginx.conf và thư mục dist/ từ stage builder.
EXPOSE 80
