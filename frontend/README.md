# Web Dashboard — SkyInspect (`frontend/`)

Ứng dụng web viết bằng **React + TypeScript + Vite + Tailwind CSS + shadcn/ui + React Query**, phục vụ 3 vai trò **Operator**, **Inspector** và **Admin**.

## Phụ trách

- **P5:** Giao diện người dùng, trình xem ảnh có chú thích bounding box/mask, quy trình rà soát & phê duyệt, trang quản trị và kiểm thử khả năng sử dụng.

## Bắt đầu từ đâu (từ Tuần 1–2)

1. Đọc luồng màn hình tại [../docs/design/ui_flow.md](../docs/design/ui_flow.md) và hợp đồng API tại [../docs/design/api_contract.md](../docs/design/api_contract.md).
2. Sao chép `.env.example` thành `.env` và cấu hình `VITE_API_BASE_URL` (không commit `.env`).
3. Cài đặt phụ thuộc (`npm install` — thực hiện cục bộ khi bắt đầu code, không commit `node_modules/`).
4. Chạy dev server bằng `npm run dev`, kiểm tra kiểu bằng `npm run typecheck` và lint bằng `npm run lint`.

## S03 · Tiếp nhận JPEG (SKYIN-17)

Trong PowerShell, chạy `npm.cmd ci` rồi `npm.cmd run dev` tại thư mục `frontend`. Mở địa chỉ Vite in ra.

### Thử trên máy

Chọn **Dùng thử trên máy** ở màn đăng nhập. Nút này chỉ có trên máy chủ phát triển. Hồ sơ là dữ liệu minh họa. Ảnh lưu trong IndexedDB của trình duyệt và vẫn còn sau khi đăng xuất. Chỉ dùng ảnh được phép thử. Xóa dữ liệu trang nếu cần dọn ảnh.

1. Chọn công trình, tường và đợt. Đổi công trình rồi kiểm tra hai lựa chọn sau đã được xóa.
2. Chọn lại hồ sơ, bấm **Dùng ảnh mẫu** hoặc chọn JPEG tối đa 20 MiB và nhập nguồn, tác giả, giấy phép.
3. Lưu ảnh, tải lại trang và đối chiếu tên tệp, SHA-256 và hồ sơ. Bản thử không trích EXIF hoặc chạy AI.
4. Chọn **Ảnh mới** và gửi cùng ảnh trong cùng đợt để thử lỗi trùng. Thử thêm tệp sai định dạng, JPEG hỏng và ảnh vượt dung lượng.

### Kết nối máy chủ

Đặt `VITE_API_BASE_URL` trong `.env.local` (ví dụ `http://localhost:8000/api/v1`) rồi khởi động lại Vite. Mặc định dùng `/api/v1` cùng nguồn với trang web. Khi khác nguồn, backend cần cho phép origin của frontend và header Authorization. Chọn **Đăng nhập** để dùng API. Lỗi API không tự chuyển sang bản thử.

- Theo [OpenAPI S02](../docs/requirements/openapi_sample.yaml), gửi `POST /images` dạng multipart với `file` và `metadata` JSON. Đọc bản ghi qua `GET /images/{image_id}`.
- Chờ P1 xác nhận `POST /auth/login` nhận JSON gồm `username`, `password` và trả `access_token`. Các lệnh GET đến `/buildings`, `/walls`, `/inspections` dự kiến trả mảng hồ sơ theo quyền. Máy chủ phải kiểm tra quyền và quan hệ hồ sơ khi lưu.
- Chờ P2 xác nhận `GET /images/{image_id}/file` trả nội dung ảnh. Điều chỉnh trong `src/api/images.ts` nếu API thực tế dùng đường dẫn khác.

## Quy ước đặt tên

- Component React: `PascalCase.tsx` (ví dụ `UploadPage.tsx`, `ReviewDetail.tsx`).
- Hooks, API client, tiện ích: `camelCase.ts` (ví dụ `useAuth.ts`, `client.ts`).
- Thành phần shadcn/ui đặt trong `src/components/ui/`.
