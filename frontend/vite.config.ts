// frontend/vite.config.ts — Cấu hình bundler Vite và alias `@/`
// Owner: P5 · Gate: Tuần 1–2 · Trạng thái: skeleton

import path from "path";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
});
