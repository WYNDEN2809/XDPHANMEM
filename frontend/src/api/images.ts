import { json, request, Session } from "./client";
import type { Profile } from "./inspections";

export type Metadata = Profile & {
  file_name: string;
  image_source: string;
  image_author: string;
  image_license: string;
};
export type ImageRecord = Metadata & {
  image_id: string;
  status: string;
  created_at: string;
  uploaded_by: string;
  sha256: string;
  image_width_px: number;
  image_height_px: number;
  file_size_kb: number;
  captured_at?: string | null;
  gps_lat?: number | null;
  gps_lon?: number | null;
  altitude_m?: number | null;
  distance_to_wall_m?: number | null;
  source_video?: string | null;
  frame_time_s?: number | null;
  class_name?: string | null;
  confidence?: number | null;
  severity?: string | null;
  ai_comment?: string | null;
  reviewed_by?: string | null;
  approved_by?: string | null;
};
export type Saved = { record: ImageRecord; file: Blob };

export async function checkImage(file: File) {
  if (file.size > 20 * 1024 * 1024) throw new Error("FILE_TOO_LARGE · Ảnh vượt quá 20 MiB.");
  const [a, b, c] = new Uint8Array(await file.slice(0, 3).arrayBuffer());
  if (!/^.+\.jpe?g$/i.test(file.name) || a !== 255 || b !== 216 || c !== 255)
    throw new Error("NOT_JPEG · Chọn ảnh JPEG hợp lệ (.jpg hoặc .jpeg).");
  const bitmap = await createImageBitmap(file).catch(() => {
    throw new Error("CORRUPT_FILE · Không đọc được ảnh JPEG.");
  });
  const size = { image_width_px: bitmap.width, image_height_px: bitmap.height };
  bitmap.close();
  return size;
}

export async function upload(session: Session, file: File, metadata: Metadata) {
  if (import.meta.env.DEV && session.demo)
    return (await import("./localDemo")).saveLocal(file, metadata);
  const body = new FormData();
  body.append("file", file);
  body.append("metadata", new Blob([JSON.stringify(metadata)], { type: "application/json" }));
  const result = await json<ImageRecord>("/images", session.token, { method: "POST", body });
  if (!result.image_id) throw new Error("Thiếu mã ảnh trong phản hồi.");
  return result.image_id;
}

export async function loadImage(session: Session, id: string): Promise<Saved> {
  if (import.meta.env.DEV && session.demo) return (await import("./localDemo")).readLocal(id);
  const path = "/images/" + encodeURIComponent(id);
  const record = await json<ImageRecord>(path, session.token);
  if (record.image_id !== id) throw new Error("Máy chủ trả sai mã ảnh.");
  const file = await (await request(path + "/file", session.token)).blob();
  if (!file.type.startsWith("image/")) throw new Error("API chưa trả về nội dung ảnh.");
  return { record, file };
}
