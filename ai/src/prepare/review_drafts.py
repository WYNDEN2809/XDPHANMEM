"""Review local S02 JPEG/TXT drafts without including them in a training dataset."""
import json
from collections import Counter
from pathlib import Path
import argparse

try:
    from .normalize import image_hash, read_labels
    from .split import load_manifest, SPLITS
    from .validate_dataset import CLASSES
except ImportError:
    from normalize import image_hash, read_labels
    from split import load_manifest, SPLITS
    from validate_dataset import CLASSES

ROOT = Path(__file__).resolve().parents[3]


def inspect_drafts(root):
    rows = load_manifest(root / "data/s02/sources.csv")
    groups = {s: set() for s in SPLITS}
    reports = {s: {"images_with_draft_or_approved_label": 0,
                   "images_per_class": dict.fromkeys(CLASSES, 0),
                   "boxes_per_class": dict.fromkeys(CLASSES, 0)} for s in SPLITS}
    details = []
    hashes = {image_hash(p): f"demo/{p.name}" for p in (root/"anh_mau").glob("*.jpg")}
    for row in rows:
        group, image_id, s = (row[k] for k in ("group_id", "image_id", "split"))
        p = root / "ai/data/raw" / group / (image_id + ".jpg")
        q = root / "ai/data/annotations" / group / (image_id + ".txt")
        detail = {"image_id": image_id, "group_id": group, "split": s,
                  "status": row["status"], "image_exists": p.is_file(),
                  "label_exists": q.is_file()}
        if p.is_file():
            digest = image_hash(p)
            if digest in hashes:
                raise ValueError(f"Duplicate decoded image: {p.name} vs {hashes[digest]}")
            hashes[digest] = p.name
        if q.is_file() and not p.is_file():
            raise ValueError(f"Orphan label: {image_id}")
        if p.is_file() and q.is_file():
            classes = Counter(read_labels(q))
            detail["boxes"] = {CLASSES[i]: count for i, count in classes.items()}
            if row["status"] != "excluded":
                stats = reports[s]
                stats["images_with_draft_or_approved_label"] += 1
                groups[s].add(group)
                for i, count in classes.items():
                    stats["images_per_class"][CLASSES[i]] += 1
                    stats["boxes_per_class"][CLASSES[i]] += count
        details.append(detail)
    return {
        "file_syntax_validation": "PASS",
        "downloaded_images": sum(d["image_exists"] for d in details),
        "paired_images": sum(d["image_exists"] and d["label_exists"] for d in details),
        "approved_pairs": sum(d["image_exists"] and d["label_exists"] and d["status"] == "approved"
                              for d in details),
        "missing_images": [d["image_id"] for d in details if not d["image_exists"] and d["status"] != "excluded"],
        "excluded_candidates": [d["image_id"] for d in details if d["status"] == "excluded"],
        "groups_by_split_with_pairs": {s: sorted(groups[s]) for s in SPLITS},
        "draft_statistics": reports, "details": details,
        "note": "Counts include unapproved and possibly incomplete drafts; not training data."
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=ROOT/"data/s02/draft_validation_report.json")
    args = parser.parse_args()
    result = inspect_drafts(ROOT)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
