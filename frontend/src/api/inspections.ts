import { json, Session } from "./client";

export type Building = { building_code: string; building_name: string };
export type Wall = { wall_code: string; wall_name: string; building_code: string };
export type Inspection = { inspection_code: string; inspection_date: string; wall_code: string };
export type Profile = Pick<Building, "building_code"> &
  Pick<Wall, "wall_code"> &
  Pick<Inspection, "inspection_code">;

const buildings = ["Khối giảng đường A", "Thư viện trung tâm"].map((building_name, i) => ({
  building_name,
  building_code: "BLD-00" + (i + 1),
}));
const walls = buildings.flatMap(({ building_code }) =>
  ["Tường phía Bắc", "Tường phía Nam"].map((wall_name, i) => ({
    wall_name,
    building_code,
    wall_code: building_code + (i ? "-W-S01" : "-W-N01"),
  })),
);
const inspections = walls.map(({ wall_code }, i) => ({
  wall_code,
  inspection_date: "2026-12-17",
  inspection_code: "INS-20261217-0" + (i + 1),
}));

export async function catalog(session: Session) {
  if (session.demo) return { buildings, walls, inspections };
  const [b, w, i] = await Promise.all([
    json<Building[]>("/buildings", session.token),
    json<Wall[]>("/walls", session.token),
    json<Inspection[]>("/inspections", session.token),
  ]);
  if (![b, w, i].every(Array.isArray)) throw new Error("Danh sách hồ sơ sai định dạng.");
  return { buildings: b, walls: w, inspections: i };
}
