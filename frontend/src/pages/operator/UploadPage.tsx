import { useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { Building2, CloudUpload, FileImage, LogOut, Plus, ImagePlus, Info } from "lucide-react";
import { Brand } from "../../components/layout/AppLayout";
import ImageViewer, { Preview } from "../../components/image-viewer/ImageViewer";
import type { Session } from "../../api/client";
import { catalog } from "../../api/inspections";
import { checkImage, loadImage, upload } from "../../api/images";

export default function UploadPage({ session, logout }: { session: Session; logout: () => void }) {
  const { id } = useParams();
  const navigate = useNavigate();
  const saved = useQuery({
    queryKey: ["image", id],
    queryFn: () => loadImage(session, id!),
    enabled: !!id,
  });
  const r = saved.data?.record;
  return (
    <>
      <header>
        <div className="wrap">
          <Brand />
          <div className="account">
            {session.demo && <span className="badge">Dùng thử</span>}
            <span>{session.user}</span>
            <button aria-label="Đăng xuất" title="Đăng xuất" onClick={logout}>
              <LogOut />
            </button>
          </div>
        </div>
      </header>
      <main className="wrap work">
        <div className="heading">
          <div>
            <h1>{id ? "Chi tiết ảnh" : "Tiếp nhận ảnh"}</h1>
            <p>
              {r
                ? [r.building_code, r.wall_code, r.inspection_code].join("  /  ")
                : id
                  ? "Đọc lại hồ sơ ảnh"
                  : "Chọn hồ sơ kiểm tra và tải lên một ảnh JPEG."}
            </p>
          </div>
          {id && (
            <button className="secondary" onClick={() => navigate("/")}>
              <Plus />
              Ảnh mới
            </button>
          )}
        </div>
        {session.demo && (
          <div className="notice">
            <Info />
            Ảnh dùng thử chỉ lưu trên trình duyệt này.
          </div>
        )}
        {!id ? (
          <Upload session={session} />
        ) : saved.error ? (
          <div className="card" role="alert">
            {saved.error.message}
            <button className="secondary" onClick={() => saved.refetch()}>
              Thử lại
            </button>
          </div>
        ) : saved.data ? (
          <ImageViewer key={id} r={saved.data.record} file={saved.data.file} />
        ) : (
          <p>Đang mở ảnh…</p>
        )}
      </main>
    </>
  );
}

function Upload({ session }: { session: Session }) {
  const navigate = useNavigate();
  const list = useQuery({ queryKey: ["catalog"], queryFn: () => catalog(session) });
  const [building, setBuilding] = useState("");
  const [wall, setWall] = useState("");
  const [inspection, setInspection] = useState("");
  const [file, setFile] = useState<File>();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [drag, setDrag] = useState(false);
  const picker = useRef<HTMLInputElement>(null);
  const walls = list.data?.walls.filter((w) => w.building_code === building) ?? [];
  const rounds = list.data?.inspections.filter((i) => i.wall_code === wall) ?? [];
  const [credit, setCredit] = useState(["", "", ""]);
  async function choose(files: FileList | null, sample = false) {
    if (busy) return;
    setError("");
    setFile(undefined);
    setBusy(true);
    try {
      let selected: File;
      if (import.meta.env.DEV && sample && session.demo) {
        const url = (await import("../../../../anh_mau/01_crack_in_the_wall.jpg?url")).default;
        selected = new File([await (await fetch(url)).blob()], "01_crack_in_the_wall.jpg", {
          type: "image/jpeg",
        });
      } else {
        if (files?.length !== 1) throw new Error("Chỉ chọn một ảnh mỗi lần.");
        selected = files[0];
      }
      await checkImage(selected);
      setCredit(
        sample ? ["Wikimedia Commons", "Kate Jewell (Geograph)", "CC BY-SA 2.0"] : ["", "", ""],
      );
      setFile(selected);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function submit() {
    if (
      !file ||
      !walls.some((w) => w.wall_code === wall) ||
      !rounds.some((i) => i.inspection_code === inspection)
    ) {
      setError("Chọn đúng hồ sơ và ảnh trước khi lưu.");
      return;
    }
    setBusy(true);
    setError("");
    try {
      const [image_source, image_author, image_license] = credit.map((v) => v.trim());
      const id = await upload(session, file, {
        building_code: building,
        wall_code: wall,
        inspection_code: inspection,
        file_name: file.name,
        image_source,
        image_author,
        image_license,
      });
      navigate("/images/" + encodeURIComponent(id));
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form
      className="layout"
      onSubmit={(e) => {
        e.preventDefault();
        void submit();
      }}
    >
      <section className="card">
        <h2>
          <FileImage />
          Ảnh công trình
        </h2>
        <input
          type="file"
          ref={picker}
          hidden
          accept="image/jpeg,.jpg,.jpeg"
          onChange={(e) => {
            if (e.target.files?.length) void choose(e.target.files);
            e.target.value = "";
          }}
        />
        {file ? (
          <>
            <Preview file={file} name={file.name} />
            <button
              type="button"
              className="secondary"
              disabled={busy}
              onClick={() => picker.current?.click()}
            >
              Đổi ảnh
            </button>
          </>
        ) : (
          <div
            className={"drop" + (drag ? " drag" : "")}
            onDragOver={(e) => {
              e.preventDefault();
              setDrag(true);
            }}
            onDragLeave={() => setDrag(false)}
            onDrop={(e) => {
              e.preventDefault();
              setDrag(false);
              void choose(e.dataTransfer.files);
            }}
          >
            <span className="tile">
              <ImagePlus size={35} />
            </span>
            <strong>Kéo và thả ảnh vào đây</strong>
            <p>JPEG (.jpg, .jpeg) · Tối đa 20 MiB</p>
            <button
              type="button"
              className="primary"
              disabled={busy}
              onClick={() => picker.current?.click()}
            >
              Chọn ảnh
            </button>
            {session.demo && (
              <button
                type="button"
                className="link"
                disabled={busy}
                onClick={() => choose(null, true)}
              >
                Dùng ảnh mẫu
              </button>
            )}
          </div>
        )}
        {error && (
          <p role="alert" className="error">
            Tải ảnh thất bại · {error}
          </p>
        )}
      </section>
      <section className="card">
        <h2>
          <Building2 />
          Hồ sơ kiểm tra
        </h2>
        {list.error && (
          <div role="alert" className="error">
            {list.error.message}
            <button type="button" className="link" onClick={() => list.refetch()}>
              Thử lại
            </button>
          </div>
        )}
        <fieldset disabled={busy}>
          <label>
            Công trình
            <select
              required
              value={building}
              onChange={(e) => {
                setBuilding(e.target.value);
                setWall("");
                setInspection("");
                setError("");
              }}
            >
              <option value="">
                {list.isLoading
                  ? "Đang tải…"
                  : list.data?.buildings.length === 0
                    ? "Chưa có công trình"
                    : "Chọn công trình"}
              </option>
              {list.data?.buildings.map((b) => (
                <option key={b.building_code} value={b.building_code}>
                  {b.building_name} · {b.building_code}
                </option>
              ))}
            </select>
          </label>
          <label>
            Tường
            <select
              required
              disabled={!building}
              value={wall}
              onChange={(e) => {
                setWall(e.target.value);
                setInspection("");
                setError("");
              }}
            >
              <option value="">{building && !walls.length ? "Chưa có tường" : "Chọn tường"}</option>
              {walls.map((w) => (
                <option key={w.wall_code} value={w.wall_code}>
                  {w.wall_name} · {w.wall_code}
                </option>
              ))}
            </select>
          </label>
          <label>
            Đợt kiểm tra
            <select
              required
              disabled={!wall}
              value={inspection}
              onChange={(e) => {
                setInspection(e.target.value);
                setError("");
              }}
            >
              <option value="">
                {wall && !rounds.length ? "Chưa có đợt kiểm tra" : "Chọn đợt kiểm tra"}
              </option>
              {rounds.map((i) => (
                <option key={i.inspection_code} value={i.inspection_code}>
                  {i.inspection_code}
                </option>
              ))}
            </select>
          </label>
          {file &&
            ["Nguồn ảnh", "Tác giả", "Giấy phép"].map((label, i) => (
              <label key={label}>
                {label}
                <input
                  value={credit[i]}
                  required
                  pattern=".*\S.*"
                  maxLength={[undefined, 255, 100][i]}
                  onChange={(e) => setCredit(credit.map((v, k) => (k === i ? e.target.value : v)))}
                />
              </label>
            ))}
        </fieldset>
        <button disabled={!file || !inspection || busy} className="primary">
          <CloudUpload />
          {busy ? "Đang xử lý…" : session.demo ? "Lưu ảnh trên máy" : "Tải ảnh lên"}
        </button>
      </section>
    </form>
  );
}
