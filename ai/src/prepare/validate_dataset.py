"""Build ONLY approved S02 source pairs; validate and report readiness."""
import argparse
import json
import shutil
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

try:
    from .normalize import image_hash, read_labels
    from .split import SPLITS, load_manifest
except ImportError:
    from normalize import image_hash, read_labels
    from split import SPLITS, load_manifest

ROOT = Path(__file__).resolve().parents[3]
CLASSES = ["crack", "damp_seepage", "paint_peeling"]


def inspect(root: Path):
    classes = (root / "data/classes.txt").read_text(encoding="utf-8").splitlines()
    config = yaml.safe_load((root / "ai/configs/data.yaml").read_text(encoding="utf-8"))
    if classes != CLASSES or config["nc"] != len(classes) or config["names"] != dict(enumerate(classes)):
        raise ValueError("classes.txt/data.yaml mapping mismatch")
    rows = load_manifest(root / "data/s02/sources.csv")
    approved = [r for r in rows if r["status"] == "approved"]
    counts = {s: {"images": 0, "background": 0,
                   "images_per_class": dict.fromkeys(classes, 0),
                   "boxes_per_class": dict.fromkeys(classes, 0)} for s in SPLITS}
    hashes = {}
    for p in (root / "anh_mau").glob("*.jpg"):
        hashes[image_hash(p)] = f"demo/{p.name}"
    pairs = []
    for row in approved:
        img = root / "ai/data/raw" / row["group_id"] / (row["image_id"] + ".jpg")
        label = root / "ai/data/annotations" / row["group_id"] / (row["image_id"] + ".txt")
        if not img.is_file() or not label.is_file():
            raise ValueError(f"Missing approved image/label: {row['image_id']}")
        digest = image_hash(img)
        if digest in hashes:
            raise ValueError(f"Duplicate decoded pixels: {img.name} vs {hashes[digest]}")
        hashes[digest] = row["image_id"]
        ids = read_labels(label)
        pairs.append((row, img, label))
        stats = counts[row["split"]]
        stats["images"] += 1
        stats["background"] += not ids
        for i, num in Counter(ids).items():
            stats["images_per_class"][classes[i]] += 1
            stats["boxes_per_class"][classes[i]] += num
    warnings = []
    for s in SPLITS:
        if not counts[s]["images"]:
            warnings.append(f"{s}: no approved images")
        for cls in classes:
            if not counts[s]["boxes_per_class"][cls]:
                warnings.append(f"{s}: missing {cls}")
    if len(pairs) < 100:
        warnings.append("Below proposed S02 pilot target (100 images); collect more before training.")
    report = {
        "approved_images": len(pairs),
        "pending_candidates": sum(r["status"] == "pending" for r in rows),
        "excluded_candidates": sum(r["status"] == "excluded" for r in rows),
        "group_and_pair_validation": "PASS" if pairs else "NO_DATA",
        "train_val_nonempty": all(counts[s]["images"] > 0 for s in ("train", "val")),
        "splits": counts, "warnings": warnings,
        "training_ready": False,  # S02 never certifies training sufficiency.
    }
    return pairs, config, report


def build(root: Path, pairs, config):
    out = root / "ai/data/processed/s02"
    if not pairs:
        raise ValueError("No approved data; refusing to publish an empty dataset")
    if out.exists():
        raise ValueError(f"{out} already exists; archive/remove it after checking before rebuilding")
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="s02-build-", dir=out.parent) as tmp:
        stage = Path(tmp) / "s02"
        for split in SPLITS:
            for folder in ("images", "labels"):
                (stage / folder / split).mkdir(parents=True, exist_ok=True)
        for row, img, label in pairs:
            s = row["split"]
            shutil.copy2(img, stage / "images" / s / img.name)
            shutil.copy2(label, stage / "labels" / s / label.name)
        config["path"] = str(out.resolve())
        (stage / "data.yaml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
        stage.rename(out)
    for s in SPLITS:
        ids = sorted(r["image_id"] for r, _, _ in pairs if r["split"] == s)
        (root / "ai/data/splits" / (s + ".txt")).write_text(
            "".join(i + "\n" for i in ids), encoding="utf-8")
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true", help="publish approved image/label pairs")
    parser.add_argument("--report", type=Path, help="save JSON report")
    args = parser.parse_args()
    try:
        pairs, config, report = inspect(ROOT)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        if args.report:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        if args.build:
            if not report["train_val_nonempty"]:
                raise ValueError("Train and val must both contain approved images")
            print(f"Built: {build(ROOT, pairs, config)}")
        return 0 if report["train_val_nonempty"] else 2
    except (ValueError, OSError, KeyError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
