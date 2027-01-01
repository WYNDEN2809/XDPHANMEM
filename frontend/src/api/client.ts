export const base = (import.meta.env.VITE_API_BASE_URL || "/api/v1").replace(/\/$/, "");
export const sessionKey = "skyinspect:" + base;
export type Session = { user: string; token?: string; demo?: boolean };

export async function request(path: string, token?: string, init?: RequestInit) {
  const headers = new Headers(init?.headers);
  if (token) headers.set("Authorization", "Bearer " + token);
  let res: Response;
  try {
    res = await fetch(base + path, { ...init, headers, cache: "no-store" });
  } catch {
    throw new Error("Không kết nối được máy chủ. Kiểm tra mạng và địa chỉ API.");
  }
  if (res.status === 401 && token) {
    sessionStorage.removeItem(sessionKey);
    window.location.replace("/login");
    throw new Error("Phiên đăng nhập đã hết hạn.");
  }
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    const fallback: Record<number, string> = {
      401: "Sai tài khoản hoặc mật khẩu.",
      403: "Bạn không có quyền thực hiện thao tác này.",
      404: "Không tìm thấy dữ liệu hoặc đường dẫn API.",
      409: "Ảnh đã tồn tại trong đợt kiểm tra.",
      413: "Ảnh vượt quá 20 MiB.",
      415: "Chỉ nhận ảnh JPEG.",
      422: "Ảnh hỏng hoặc thông tin không hợp lệ.",
    };
    const reason =
      body?.message ||
      (typeof body?.detail === "string" && body.detail) ||
      fallback[res.status] ||
      "Máy chủ không xử lý được yêu cầu.";
    throw new Error((body?.code || res.status) + " · " + reason);
  }
  return res;
}

export async function json<T>(path: string, token?: string, init?: RequestInit): Promise<T> {
  const res = await request(path, token, init);
  if (!res.headers.get("Content-Type")?.includes("application/json"))
    throw new Error("API chưa sẵn sàng. Kiểm tra cấu hình VITE_API_BASE_URL.");
  return res.json();
}
