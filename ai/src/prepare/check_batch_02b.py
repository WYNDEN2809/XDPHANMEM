"""Verify P2's fixed 02-B receipt and stage a private review copy outside the splits."""
import argparse
import base64
import hashlib
import io
import json
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

import yaml
from PIL import Image, ImageOps

try:
    from .audit_pilot import dhash
    from .normalize import image_hash, read_labels
    from .split import SPLITS, load_manifest
    from .validate_dataset import CLASSES, ROOT
except ImportError:
    from audit_pilot import dhash
    from normalize import image_hash, read_labels
    from split import SPLITS, load_manifest
    from validate_dataset import CLASSES, ROOT

REVIEW = Path("ai/data/processed/s02_02b")
META = Path("data/s02/batch_02b.json")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def receipt(root):
    spec = json.loads((root / META).read_text(encoding="utf-8"))
    names = [r["name"] for r in spec["rows"]]
    if [n[:2] for n in names] != [f"{i:02}" for i in range(4, 10)] or any(
        not n.replace("_", "").isalnum() for n in names
    ):
        raise ValueError("Invalid 02-B identifiers")
    if any(r["split"] is not None for r in spec["rows"]):
        raise ValueError("02-B receipt cannot assign splits")
    return spec


def unpack(archive, stage, spec):
    """Read only allowlisted members of the exact handoff. Never extract arbitrary paths."""
    if archive.stat().st_size > 20_000_000 or digest(archive) != spec["archive_sha256"]:
        raise ValueError("Wrong 02-B archive (SHA-256). Use the original P2 ZIP.")
    extras = {"classes.txt", "ket_qua_kiem_tra.txt"}
    expected = extras | {f"{group}/{r['name']}.{ext}" for r in spec["rows"]
                         for group, ext in (("images", "jpg"), ("labels", "txt"))}
    (stage / "images").mkdir()
    (stage / "labels").mkdir()
    processed = {}
    with ZipFile(archive) as z:
        actual = [f.filename for f in z.infolist() if not f.is_dir()]
        if len(actual) != len(expected) or set(actual) != expected:
            raise ValueError("Missing, duplicate or unexpected archive entries")
        for filename in extras:
            (stage / filename).write_bytes(z.read(filename))
        for row in spec["rows"]:
            name = row["name"]
            original = z.read(f"images/{name}.jpg")
            if hashlib.sha256(original).hexdigest() != row["image_sha256"]:
                raise ValueError(f"{name}: wrong source JPEG")
            photo = stage / "images" / f"{name}.jpg"
            with Image.open(io.BytesIO(original)) as im:
                if im.format != "JPEG" or im.getexif().get(274, 1) != row["exif_orientation"]:
                    raise ValueError(f"{name}: unexpected format or orientation")
                # makesense.ai coordinates refer to the displayed, upright photograph.
                upright = ImageOps.exif_transpose(im).convert("RGB")
                upright.save(photo, quality=95, exif=b"")
            processed[name] = digest(photo)
            label = f"labels/{name}.txt"
            (stage / label).write_bytes(z.read(label))
    (stage / "normalized_sha256.json").write_text(json.dumps(processed, indent=2) + "\n", encoding="utf-8")


def check_pairs(root, stage, spec):
    config = yaml.safe_load((root / "ai/configs/data.yaml").read_text(encoding="utf-8"))
    for file in (root / "data/classes.txt", stage / "classes.txt"):
        if file.read_text(encoding="utf-8-sig").splitlines() != CLASSES:
            raise ValueError(f"{file}: class order mismatch")
    if config["nc"] != 3 or config["names"] != dict(enumerate(CLASSES)):
        raise ValueError("YOLO mapping mismatch")
    names = {r["name"] for r in spec["rows"]}
    for group, ext in (("images", ".jpg"), ("labels", ".txt")):
        if {p.name for p in (stage / group).iterdir()} != {n + ext for n in names}:
            raise ValueError(f"{group}: missing or unexpected files")
    processed = json.loads((stage / "normalized_sha256.json").read_text(encoding="utf-8"))
    counts, pixels = Counter(), set()
    for row in spec["rows"]:
        name = row["name"]
        photo = stage / "images" / f"{name}.jpg"
        label = stage / "labels" / f"{name}.txt"
        if digest(photo) != processed[name] or digest(label) != row["label_sha256"]:
            raise ValueError(f"{name}: changed image or annotation")
        with Image.open(photo) as im:
            if list(im.size) != row["display_size"]:
                raise ValueError(f"{name}: bad upright dimensions")
        key = image_hash(photo)
        if key in pixels:
            raise ValueError(f"{name}: duplicate image in 02-B")
        pixels.add(key)
        ids = read_labels(label)
        lines = label.read_text(encoding="utf-8").splitlines()
        boxes = {tuple(map(float, line.split())) for line in lines if line.strip()}
        if len(ids) != row["boxes"] or len(boxes) != len(ids):
            raise ValueError(f"{name}: missing or duplicate boxes")
        counts.update(ids)
    if counts != {0: 7, 1: 6, 2: 6}:
        raise ValueError("Unexpected 02-B class distribution")
    return {CLASSES[i]: counts[i] for i in range(3)}


def compare(root, stage, spec, require_pilot=False):
    """Screen for resized copies, including the documented 06 / s02_014 match."""
    folder = root / "ai/data/processed"
    pilot = folder / "s02_pilot"
    refs = {}
    for part in SPLITS:
        for path in (pilot / "images" / part).glob("*.jpg"):
            refs[f"pilot/{part}/{path.stem}"] = dhash(path)
        for path in (folder / "s02/images" / part).glob("*.jpg"):
            refs[f"approved/{part}/{path.stem}"] = dhash(path)
    for path in (root / "anh_mau").glob("*.jpg"):
        refs[f"demo/{path.stem}"] = dhash(path)
    sources = load_manifest(root / "data/s02/sources.csv")
    expected = {f"pilot/{r['split']}/{r['image_id']}" for r in sources if r["status"] != "excluded"}
    available = {key for key in refs if key.startswith("pilot/")}
    if (require_pilot or pilot.exists()) and (not expected or expected != available):
        raise ValueError("Missing or inconsistent pilot. Run audit_pilot.py.")
    flags = []
    for row in spec["rows"]:
        name = row["name"]
        fingerprint = dhash(stage / "images" / f"{name}.jpg")
        allowed = set()
        if row["status"] == "duplicate":
            ref, split = row["reference_id"], row["reference_split"]
            if not any(r["image_id"] == ref and r["group_id"] == row["reference_group"]
                       and r["split"] == split for r in sources):
                raise ValueError(f"{ref}: source group or split changed")
            allowed = {f"{kind}/{split}/{ref}" for kind in ("pilot", "approved")}
            labels = pilot / "labels" / split / f"{ref}.txt"
            if available and labels.read_text(encoding="utf-8").splitlines() != row["reference_boxes"]:
                raise ValueError(f"{ref}: review the updated reference labels")
        hits = set()
        for key, value in refs.items():
            distance = (fingerprint ^ value).bit_count()
            if distance <= 6:
                hits.add(key)
                flags.append({"image": name, "match": key, "distance": distance})
        if hits - allowed or (available and allowed and not hits.intersection(available)):
            raise ValueError(f"{name}: check possible leakage or changed reference: {sorted(hits)}")
    return {"pilot_checked": bool(available), "compared_pairs": len(refs) * len(spec["rows"]),
            "dhash_flags": flags}


def audit(root, stage, spec, require_pilot=False):
    counts = check_pairs(root, stage, spec)
    comparison = compare(root, stage, spec, require_pilot)
    return {"batch": spec["batch"], "provided_by": spec["provided_by"], "annotator": spec["annotator"],
            "syntax_and_pairs": "PASS", "images": len(spec["rows"]), "boxes": sum(counts.values()),
            "boxes_per_class": counts, "status": dict(Counter(r["status"] for r in spec["rows"])),
            "added_to_splits": 0, **comparison}


def render(stage, spec):
    """Create an offline HTML viewer, without links to the local filesystem or EXIF."""
    rows = []
    for row in spec["rows"]:
        name = row["name"]
        stream = io.BytesIO()
        with Image.open(stage / "images" / f"{name}.jpg") as im:
            im.thumbnail((1440, 1440))
            im.save(stream, "JPEG", quality=90, exif=b"")
        lines = (stage / "labels" / f"{name}.txt").read_text(encoding="utf-8").splitlines()
        rows.append({**row, "labels": lines, "jpeg": base64.b64encode(stream.getvalue()).decode("ascii")})
    template = Path(__file__).with_name("batch_02b.html").read_text(encoding="utf-8")
    payload = json.dumps(rows, ensure_ascii=False).replace("<", r"\u003c")
    (stage / "So_sanh_02B.html").write_text(template.replace("/*RECEIPT*/", payload), encoding="utf-8")


def run(root, archive=None, require_pilot=False):
    spec = receipt(root)
    out = root / REVIEW
    if archive is None:
        return audit(root, out, spec, require_pilot)
    if out.exists():
        if digest(archive) != spec["archive_sha256"]:
            raise ValueError("Wrong 02-B archive")
        return audit(root, out, spec, require_pilot)
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent, prefix="02b-") as tmp:
        stage = Path(tmp) / "batch"
        stage.mkdir()
        unpack(archive, stage, spec)
        result = audit(root, stage, spec, require_pilot)
        render(stage, spec)
        stage.rename(out)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, help="Import the original P2 ZIP into isolated local storage")
    parser.add_argument("--require-pilot", action="store_true", help="Fail if the local pilot is absent")
    args = parser.parse_args()
    try:
        report = run(ROOT, args.zip, args.require_pilot)
    except (ValueError, OSError, KeyError, BadZipFile, yaml.YAMLError) as exc:
        print(f"FAIL 02-B: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2, ensure_ascii=True))
    if not report["pilot_checked"]:
        print("SKIP: pilot unavailable. Restore local data and rerun with --require-pilot.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
