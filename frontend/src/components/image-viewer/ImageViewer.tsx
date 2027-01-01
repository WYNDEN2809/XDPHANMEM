import { useEffect, useState } from "react";
import { CheckCircle2, ClipboardList, ScanSearch } from "lucide-react";
import type { ImageRecord } from "../../api/images";

export function Preview({ file, name }: { file: Blob; name: string }) {
  const [url, setUrl] = useState("");
  useEffect(() => {
    const src = URL.createObjectURL(file);
    setUrl(src);
    return () => URL.revokeObjectURL(src);
  }, [file]);
  return (
    <div className="photo">
      {url && <img src={url} alt={name} />}
      <span>{name}</span>
    </div>
  );
}

type Row = [string, string | number | null | undefined];
function Details({ rows }: { rows: Row[] }) {
  return (
    <dl>
      {rows.map(([k, v]) => (
        <div key={k}>
          <dt>{k}</dt>
          <dd>{v ?? "—"}</dd>
        </div>
      ))}
    </dl>
  );
}
const states: Record<string, string> = {
  UPLOADED: "Đã tải lên",
  VALIDATED: "Đã kiểm tra tệp",
  REJECTED: "Bị từ chối",
  NEEDS_REVIEW: "Cần kiểm tra",
  REVIEWED: "Đã rà soát",
  APPROVED: "Đã duyệt",
};
const classes: Record<string, string> = {
  crack: "Vết nứt",
  damp_seepage: "Ẩm, thấm nước",
  paint_peeling: "Bong sơn",
  unknown: "Chưa rõ",
};
const levels: Record<string, string> = {
  low: "Nhẹ",
  medium: "Trung bình",
  high: "Nặng",
  unknown: "Chưa đủ căn cứ",
};
const time = (date?: string | null) => (date ? new Date(date).toLocaleString("vi-VN") : null);

export default function ImageViewer({ r, file }: { r: ImageRecord; file: Blob }) {
  return (
    <div className="layout">
      <div className="stack">
        <section className="card">
          <Preview file={file} name={r.file_name} />
          <h2>Thông tin kỹ thuật ảnh</h2>
          <Details
            rows={[
              ["Kích thước", r.image_width_px + " × " + r.image_height_px + " px"],
              ["Dung lượng", r.file_size_kb + " KB"],
              ["Video nguồn", r.source_video],
              ["Mốc video (s)", r.frame_time_s],
              ["SHA-256", r.sha256],
              ["Nguồn ảnh", r.image_source],
              ["Tác giả", r.image_author],
              ["Giấy phép", r.image_license],
            ]}
          />
        </section>
      </div>
      <div className="stack">
        <section className="card">
          <h2>
            <ScanSearch />
            Kết quả phân loại
          </h2>
          <Details
            rows={[
              [
                "Loại khuyết tật",
                r.class_name ? (classes[r.class_name] ?? r.class_name) : "Chưa phân tích",
              ],
              ["Độ tin cậy", r.confidence],
              ["Mức độ", r.severity ? (levels[r.severity] ?? r.severity) : null],
              ["Nhận xét AI", r.ai_comment ?? "Chưa có nhận xét"],
            ]}
          />
          {r.confidence != null && r.confidence < 0.7 && <p className="error">Cần xem xét</p>}
          <h2>
            <ClipboardList />
            Thông tin chụp
          </h2>
          <Details
            rows={[
              ["Thời gian chụp", time(r.captured_at)],
              [
                "GPS",
                r.gps_lat == null || r.gps_lon == null
                  ? "Chưa có GPS"
                  : r.gps_lat + ", " + r.gps_lon,
              ],
              ["Độ cao (m)", r.altitude_m],
              ["Khoảng cách đến tường (m)", r.distance_to_wall_m],
            ]}
          />
        </section>
        <section className="card">
          <h2>
            <CheckCircle2 />
            Thông tin quy trình
          </h2>
          <Details
            rows={[
              ["Trạng thái", states[r.status] ?? r.status],
              ["Người tải ảnh", r.uploaded_by],
              ["Người rà soát", r.reviewed_by ?? "Chưa rà soát"],
              ["Người duyệt", r.approved_by ?? "Chưa duyệt"],
              ["Thời điểm tạo", time(r.created_at)],
            ]}
          />
        </section>
      </div>
    </div>
  );
}
