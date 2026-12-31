"""S02: review real returns separately from the two decisions on each pilot pair."""

import argparse
import csv
import hashlib
import io
import json
import math
import os
from datetime import date
from pathlib import Path

from normalize import read_labels
from split import load_manifest
from validate_dataset import ROOT, inspect

S02 = ROOT / "data/s02"
SOURCES = S02 / "sources.csv"
LOG = S02 / "review_log.csv"
BATCHES = {
    "02-C": ("P5", {"s02_011", "s02_013", "s02_016"}),
    "02-D": ("P4", {"s02_004", "s02_015"}),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def get_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def pair(row):
    name = row["image_id"]
    base = ROOT / "ai/data"
    return (
        base / "raw" / row["group_id"] / (name + ".jpg"),
        base / "annotations" / row["group_id"] / (name + ".txt"),
    )


def identity(row):
    image, label = pair(row)
    fields = [
        "image_id",
        "group_id",
        "split",
        "source_url",
        "author",
        "license",
        "license_url",
    ]
    read_labels(label)
    content = [row[k] for k in fields] + [sha(image), sha(label)]
    return hashlib.sha256(
        json.dumps(content, ensure_ascii=False).encode("utf8")
    ).hexdigest()


def decisions(doc, role, expected):
    if (
        doc.get("role") != role
        or doc.get("batch") != "S02"
        or doc.get("confirmed") is not True
    ):
        raise ValueError("Wrong role or missing individual confirmation: " + role)
    day = date.fromisoformat(doc["date"])
    if day < date(2026, 12, 23) or day > date.today():
        raise ValueError("Check date of review")
    result = {}
    for item in doc["items"]:
        k = item["id"]
        if k in result or k not in expected or item["fingerprint"] != expected[k]:
            raise ValueError("Duplicate, unknown or stale decision: " + k)
        if item["decision"] not in ("accept", "revise", "hold") or not isinstance(
            item["note"], str
        ):
            raise ValueError("Invalid decision: " + k)
        if item["decision"] != "accept" and not item["note"].strip():
            raise ValueError("Explain revision or hold: " + k)
        result[k] = item
    if set(result) != set(expected):
        raise ValueError("Missing individual reviews")
    return result


def xyxy(b):
    _, x, y, w, h = b
    return x - w / 2, y - h / 2, x + w / 2, y + h / 2


def match(ref, proposal):
    distances = []
    for i, a in enumerate(ref):
        for j, b in enumerate(proposal):
            if a[0] != b[0]:
                continue
            x, y, u, v = xyxy(a)
            l, t, r, d = xyxy(b)
            inter = max(0, min(u, r) - max(x, l)) * max(0, min(v, d) - max(y, t))
            score = inter / (a[3] * a[4] + b[3] * b[4] - inter)
            if score >= 0.5:
                distances.append((score, i, j))
    left, right = set(range(len(ref))), set(range(len(proposal)))
    pairs = []
    for score, i, j in sorted(distances, reverse=True):
        if i in left and j in right:
            left.remove(i)
            right.remove(j)
            pairs.append([i, j, round(score, 3)])
    return {"matches": pairs, "draft_only": sorted(left), "return_only": sorted(right)}


def check_return(doc, rows):
    key = doc["id"]
    batch = doc["batch"]
    member, allowed = BATCHES[batch]
    demos = {p.stem: p for p in (ROOT / "anh_mau").glob("*.jpg")}
    if doc["assignee"] != member or key not in allowed | demos.keys():
        raise ValueError("Assignment mismatch")
    if key in demos:
        image, label = demos[key], S02 / "demo_labels" / (key + ".txt")
    else:
        image, label = pair(rows[key])
    if (
        doc["sha256"] != sha(image)
        or type(doc["seconds"]) is not int
        or doc["seconds"] < 1
    ):
        raise ValueError("Incorrect image or duration")
    boxes = doc["boxes"]
    if (
        not isinstance(boxes, list)
        or len(boxes) > 300
        or type(doc["hard"]) is not bool
        or doc["decision"] not in ("positive", "background", "unclear")
        or bool(boxes) != (doc["decision"] == "positive")
        or not isinstance(doc["note"], str)
        or (doc["decision"] == "unclear" and not doc["note"].strip())
    ):
        raise ValueError("Invalid decision or missing explanation")
    for b in boxes:
        if (
            not isinstance(b, list)
            or len(b) != 5
            or type(b[0]) is not int
            or b[0] not in (0, 1, 2)
            or not all(
                type(n) in (int, float) and math.isfinite(n) and 0 <= n <= 1
                for n in b[1:]
            )
            or min(b[3:]) <= 0
            or min(xyxy(b)) < -1e-6
            or max(xyxy(b)) > 1.000001
        ):
            raise ValueError("Invalid YOLO coordinates")
    if len(set(map(tuple, boxes))) != len(boxes):
        raise ValueError("Duplicate box")
    read_labels(label)
    ref = [
        list(map(float, s.split())) for s in label.read_text().splitlines() if s.strip()
    ]
    return {**doc, "demo": key in demos, "comparison": match(ref, boxes)}


def text_csv(rows, encoding):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode(encoding)


def safe(s):
    s = " ".join(s.split())
    return "'" + s if s.startswith(("=", "+", "-", "@")) else s


def update(rows, events):
    old = {p: p.read_bytes() for p in (LOG, SOURCES)}
    history = list(csv.DictReader(io.StringIO(old[LOG].decode("utf-8-sig"))))
    for e in events:
        if e not in history:
            history.append(e)
    files = {LOG: text_csv(history, "utf-8"), SOURCES: text_csv(rows, "utf-8-sig")}
    changed = []
    try:
        for path, payload in files.items():
            if payload == old[path]:
                continue
            if path.read_bytes() != old[path]:
                raise ValueError("File changed during review")
            tmp = path.with_suffix(".csv.tmp")
            with tmp.open("xb") as f:
                f.write(payload)
            os.replace(tmp, path)
            changed.append(path)
        inspect(ROOT)
    except Exception:
        for path in changed:
            path.write_bytes(old[path])
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--p3", type=Path)
    parser.add_argument("--p4", type=Path)
    parser.add_argument("--returns", type=Path)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="P3 confirms the checked decisions and writes CSV",
    )
    args = parser.parse_args()
    if bool(args.p3) != bool(args.p4) or not (args.p3 or args.returns):
        parser.error("Supply both review files and/or --returns FOLDER")
    rows = load_manifest(SOURCES)
    index = {r["image_id"]: r for r in rows}
    report = {"accepted": [], "pending": [], "received": []}
    events = []

    def event(key, who, role, day, status, issue, feedback, resolution):
        events.append(
            {
                "image_id": key,
                "annotator": who,
                "reviewer": role,
                "date": day,
                "status": status,
                "issue": issue,
                "feedback": safe(feedback),
                "resolution": resolution,
            }
        )

    if args.returns:
        if not args.returns.is_dir():
            raise ValueError("Returns folder missing")
        seen = set()
        for path in sorted(args.returns.glob("*.json")):
            d = check_return(get_json(path), index)
            k = d["id"]
            batch = d["batch"]
            if (batch, k) in seen:
                raise ValueError("Duplicate handoff")
            seen.add((batch, k))
            report["received"].append(d)
            c = d["comparison"]
            note = f"{batch} / {d['decision']} / {len(d['boxes'])} boxes / {d['seconds']}s / hard={d['hard']}"
            event(
                k,
                d["assignee"],
                "automatic comparison",
                date.today().isoformat(),
                "review_required",
                note,
                f"Draft only {c['draft_only']}, return only {c['return_only']}. "
                + d["note"],
                "pending P3",
            )
        report["outstanding"] = {
            b: sorted(k for k in ids if (b, k) not in seen)
            for b, (_, ids) in BATCHES.items()
        }
    if args.p3:
        expected = {
            k: identity(r) for k, r in index.items() if r["status"] != "excluded"
        }
        docs = {
            role: get_json(file) for role, file in (("P3", args.p3), ("P4", args.p4))
        }
        votes = {role: decisions(doc, role, expected) for role, doc in docs.items()}
        for key, fingerprint in expected.items():
            agree = all(v[key]["decision"] == "accept" for v in votes.values())
            row = index[key]
            if row["status"] == "approved" and not agree:
                raise ValueError(
                    "Review of approved item changed. Resolve before publishing."
                )
            if agree:
                row.update(status="approved", reviewer="P3")
                report["accepted"].append(key)
            else:
                report["pending"].append(key)
            for role, v in votes.items():
                event(
                    key,
                    "AI-assisted draft",
                    role,
                    docs[role]["date"],
                    row["status"],
                    "S02 " + v[key]["decision"],
                    v[key]["note"],
                    "review " + fingerprint,
                )
    report["written"] = bool(args.apply and events)
    if report["written"]:
        update(rows, events)
    out = ROOT / "ai/data/processed/s02_receipts"
    out.mkdir(exist_ok=True, parents=True)
    (out / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    print("Accepted by both:", report["accepted"])
    print("Pending:", report["pending"])
    print("Returns:", len(report["received"]), "CSV updated:", report["written"])
    print(out / "report.json")


if __name__ == "__main__":
    main()
