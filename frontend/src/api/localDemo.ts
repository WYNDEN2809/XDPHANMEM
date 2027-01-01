import { checkImage, type Metadata, type Saved } from "./images";

// Demo data never shares the authenticated API path.
function storage(id: string, value?: Saved) {
  return new Promise<Saved>((resolve, reject) => {
    const db = indexedDB.open("skyinspect-demo", 1);
    db.onupgradeneeded = () => db.result.createObjectStore("images");
    db.onerror = () => reject(new Error("Trình duyệt không cho phép lưu ảnh."));
    db.onsuccess = () => {
      const tx = db.result.transaction("images", value ? "readwrite" : "readonly");
      const store = tx.objectStore("images");
      const action = value ? store.add(value, id) : store.get(id);
      tx.oncomplete = () => {
        db.result.close();
        const saved = value || action.result;
        if (saved) resolve(saved);
        else reject(new Error("Không tìm thấy ảnh thử trên trình duyệt này."));
      };
      tx.onabort = () => {
        db.result.close();
        reject(
          new Error(
            tx.error?.name === "ConstraintError"
              ? "DUPLICATE_IMAGE · Ảnh đã tồn tại trong đợt kiểm tra."
              : "Không thể lưu ảnh trên trình duyệt.",
          ),
        );
      };
    };
  });
}
export const readLocal = (id: string) => storage(id);

export async function saveLocal(file: File, metadata: Metadata) {
  const digest = await crypto.subtle.digest("SHA-256", await file.arrayBuffer());
  const sha256 = Array.from(new Uint8Array(digest), (x) => x.toString(16).padStart(2, "0")).join(
    "",
  );
  const image_id = metadata.inspection_code + "-" + sha256;
  const record = {
    ...metadata,
    ...(await checkImage(file)),
    image_id,
    sha256,
    file_size_kb: Math.ceil(file.size / 1024),
    uploaded_by: "operator01",
    created_at: new Date().toISOString(),
    status: "VALIDATED",
  };
  await storage(image_id, { record, file });
  return image_id;
}
