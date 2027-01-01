import { useState } from "react";
import { ArrowRight, Eye, EyeOff, LockKeyhole, UserRound, MonitorPlay } from "lucide-react";
import { login } from "../../api/auth";
import type { Session } from "../../api/client";
import { Brand } from "../../components/layout/AppLayout";
import Facade from "./Facade";

export default function Login({ enter }: { enter: (s: Session) => void }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [show, setShow] = useState(false);
  return (
    <main className="login">
      <section className="signin">
        <Brand />
        <form
          onSubmit={async (e) => {
            e.preventDefault();
            const data = new FormData(e.currentTarget);
            setBusy(true);
            setError("");
            try {
              enter(await login(String(data.get("user")).trim(), String(data.get("password"))));
            } catch (e) {
              setError((e as Error).message);
            } finally {
              setBusy(false);
            }
          }}
        >
          <h1>Đăng nhập</h1>
          <p>Truy cập hồ sơ kiểm tra công trình của bạn.</p>
          <label htmlFor="user">Tên đăng nhập</label>
          <div className="field">
            <UserRound />
            <input
              id="user"
              name="user"
              autoComplete="username"
              placeholder="Nhập tên đăng nhập"
              required
              pattern=".*\S.*"
            />
          </div>
          <label htmlFor="password">Mật khẩu</label>
          <div className="field">
            <LockKeyhole />
            <input
              id="password"
              name="password"
              type={show ? "text" : "password"}
              autoComplete="current-password"
              required
              placeholder="Nhập mật khẩu"
            />
            <button
              type="button"
              aria-label={show ? "Ẩn mật khẩu" : "Hiện mật khẩu"}
              onClick={() => setShow(!show)}
            >
              {show ? <EyeOff /> : <Eye />}
            </button>
          </div>
          {error && (
            <p className="error" role="alert">
              {error}
            </p>
          )}
          <button className="primary" disabled={busy}>
            {busy ? "Đang đăng nhập…" : "Đăng nhập"}
            <ArrowRight />
          </button>
          {import.meta.env.DEV && (
            <>
              <div className="divider">hoặc</div>
              <button
                className="secondary"
                type="button"
                disabled={busy}
                onClick={() => enter({ user: "operator01", demo: true })}
              >
                <MonitorPlay />
                Dùng thử trên máy
              </button>
            </>
          )}
        </form>
        <small>© 2027 SkyInspect</small>
      </section>
      <section className="blueprint" aria-label="Minh họa kiểm tra mặt đứng công trình">
        <Facade />
        <div className="caption">
          <span>SKYINSPECT &nbsp; / &nbsp; 01</span>
          <h2>
            Kiểm tra bề mặt
            <br />
            công trình
          </h2>
        </div>
      </section>
    </main>
  );
}
