# Quy ước đóng góp — SkyInspect

Tài liệu này quy định quy trình nhánh, commit và review mã nguồn của nhóm 5 thành viên (`P1`–`P5`) theo dự án Jira `SKYIN`.

| Mã | Thành viên | Vai trò chính |
|---|---|---|
| `P1` | Dương Đình Kiên | Backend và nghiệp vụ |
| `P2` | Nguyễn Huy Đức | Tiếp nhận ảnh và hạ tầng |
| `P3` | Hoàng Minh Tâm | Dữ liệu và YOLO |
| `P4` | Nguyễn Hoàng Khang | RAG và báo cáo |
| `P5` | Đinh Trọng Nghĩa | Web và kiểm thử |

## 1. Quy tắc đặt tên nhánh (Branch)

Không commit trực tiếp lên nhánh `main`. Tạo nhánh mới từ `main` (hoặc nhánh tích hợp tuần nếu được thống nhất):

- Tính năng mới: `feat/<SKYIN-key>-<slug>` (ví dụ: `feat/SKYIN-12-jwt-auth`)
- Sửa lỗi: `fix/<SKYIN-key>-<slug>` (ví dụ: `fix/SKYIN-34-exif-null-crash`)
- Tài liệu / LaTeX: `docs/<SKYIN-key>-<slug>` (ví dụ: `docs/SKYIN-05-srs-v1`)
- Bảo trì / cấu hình / CI: `chore/<slug>` (ví dụ: `chore/init-directory-tree`)
- Kiểm thử: `test/<SKYIN-key>-<slug>`

`<slug>` dùng chữ thường, không dấu, nối bằng dấu gạch ngang `-`.

## 2. Quy tắc Commit (Conventional Commits)

Sử dụng chuẩn **Conventional Commits** và **viết tiếng Việt không dấu** (hoặc tiếng Anh ngắn gọn) để tránh lỗi hiển thị encoding trên các thiết bị khác nhau:

```text
<type>(<scope>): <mo ta ngan gon khong dau> [SKYIN-<so>]
```

Các `<type>` hợp lệ:
- `feat`: thêm chức năng mới
- `fix`: sửa lỗi
- `docs`: cập nhật tài liệu, sơ đồ, LaTeX
- `refactor`: tái cấu trúc code không đổi hành vi
- `test`: thêm hoặc sửa kiểm thử
- `chore`: cấu hình build, CI, Docker, cấu trúc thư mục
- `perf`: tối ưu hiệu năng

Ví dụ:
```text
feat(backend): them api upload anh va trich xuat exif [SKYIN-18]
docs(srs): cap nhat bang yeu cau must should could [SKYIN-04]
```

## 3. Quy tắc bảo mật và dữ liệu

- **Tuyệt đối không commit** tệp `.env`, khóa bí mật (API key, JWT secret, mật khẩu DB/MinIO), chứng chỉ cá nhân.
- Luôn cập nhật `.env.example` (để trống giá trị nhạy cảm) khi thêm biến môi trường mới.
- **Không commit** ảnh dataset, tệp trọng số mô hình (`*.pt`, `*.onnx`), dữ liệu vector (`rag/chroma_data/`), `node_modules/`, `.venv/`, hay tệp PDF build tạm.

## 4. Pull Request & Definition of Done

Mỗi Pull Request phải có mô tả rõ ràng, gắn **link Jira issue** tương ứng (`SKYIN-*`) và hoàn thành checklist Definition of Done (theo Mục 8 của [SKYINSPECT_IMPLEMENTATION_PLAN.md](docs/SKYINSPECT_IMPLEMENTATION_PLAN.md)):

```markdown
### Liên kết Jira
- Issue: https://wydennguyen289.atlassian.net/browse/SKYIN-XX

### Tóm tắt thay đổi
- ...

### Checklist Definition of Done
- [ ] Code đã được review bởi ít nhất 1 thành viên (theo vòng kiểm tra chéo tuần).
- [ ] Đáp ứng đầy đủ acceptance criteria đã ghi trong Jira.
- [ ] Có kiểm thử phù hợp (unit/integration/API/manual) và kiểm thử đã chạy đạt.
- [ ] Không commit secret, token, dữ liệu riêng tư, ảnh dataset hoặc model weights.
- [ ] Đã cập nhật API contract / schema / tài liệu liên quan nếu thay đổi giao diện hoặc dữ liệu.
- [ ] Đã kiểm tra tích hợp sạch với nhánh làm việc chung và ghi hướng dẫn kiểm tra/demo.
```

## 5. Nhịp làm việc hằng tuần

- **Thứ Hai – Thứ Sáu:** thực hiện thẻ việc và đẩy PR trước cuối Thứ Sáu.
- **Thứ Bảy:** review chéo giữa các thành viên.
- **Chủ Nhật:** merge PR đã đạt, chạy kiểm thử tích hợp và cập nhật trạng thái trên Jira.
