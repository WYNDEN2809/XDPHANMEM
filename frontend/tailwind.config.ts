// frontend/tailwind.config.ts — Cấu hình Tailwind CSS cho giao diện SkyInspect
// Owner: P5 · Gate: Tuần 1–2 · Trạng thái: skeleton

import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: ["class"],
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {},
  },
  plugins: [],
};

export default config;
