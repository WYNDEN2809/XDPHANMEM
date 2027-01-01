import { json, Session } from "./client";

export async function login(username: string, password: string): Promise<Session> {
  const data = await json<{ access_token: string }>("/auth/login", undefined, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  if (!data.access_token) throw new Error("Máy chủ chưa trả mã đăng nhập.");
  return { user: username, token: data.access_token };
}
