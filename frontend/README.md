# Web Dashboard — SkyInspect (`frontend/`)

Ứng dụng web viết bằng **React + TypeScript + Vite + Tailwind CSS + shadcn/ui + React Query**, phục vụ 3 vai trò **Operator**, **Inspector** và **Admin**.

## Phụ trách

- **P5:** Giao diện người dùng, trình xem ảnh có chú thích bounding box/mask, quy trình rà soát & phê duyệt, trang quản trị và kiểm thử khả năng sử dụng.

## Bắt đầu từ đâu (từ Tuần 1–2)

1. Đọc luồng màn hình tại [../docs/design/ui_flow.md](../docs/design/ui_flow.md) và hợp đồng API tại [../docs/design/api_contract.md](../docs/design/api_contract.md).
2. Sao chép `.env.example` thành `.env` và cấu hình `VITE_API_BASE_URL` (không commit `.env`).
3. Cài đặt phụ thuộc (`npm install` — thực hiện cục bộ khi bắt đầu code, không commit `node_modules/`).
4. Chạy dev server bằng `npm run dev`, kiểm tra kiểu bằng `npm run typecheck` và lint bằng `npm run lint`.

## Quy ước đặt tên

- Component React: `PascalCase.tsx` (ví dụ `UploadPage.tsx`, `ReviewDetail.tsx`).
- Hooks, API client, tiện ích: `camelCase.ts` (ví dụ `useAuth.ts`, `client.ts`).
- Thành phần shadcn/ui đặt trong `src/components/ui/`.
