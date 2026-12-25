"""Check exact receipt of batch 02-A and prevent demo leakage."""
from pathlib import Path
import hashlib
import json
from collections import Counter
from normalize import read_labels, image_hash

root = Path(__file__).resolve().parents[3]
folder = root / "data/s02"
rows = json.loads((folder / "demo_02A.json").read_text(encoding="utf8"))
counts = Counter()
hashes = set()
if (root / "data/classes.txt").read_text().splitlines() != ["crack", "damp_seepage", "paint_peeling"]:
    raise ValueError("Class order mismatch")
for row in rows:
    name = row["name"]
    photo = root / "anh_mau" / (name + ".jpg")
    if hashlib.sha256(photo.read_bytes()).hexdigest() != row["sha256"]:
        raise ValueError(name + ": wrong image")
    hashes.add(image_hash(photo))
    label = folder / "demo_labels" / (name + ".txt")
    ids = read_labels(label)
    lines = label.read_text().splitlines()
    if lines != row["received"] or len(set(tuple(map(float, line.split())) for line in lines)) != len(lines):
        raise ValueError(name + ": modified or duplicate annotations")
    counts.update(ids)
if len(hashes) != 3 or counts != {0: 1, 1: 1, 2: 15}:
    raise ValueError("Unexpected batch totals")
for split in ("train", "val", "test"):
    for p in (root / "ai/data/processed/s02_pilot/images" / split).glob("*.jpg"):
        if image_hash(p) in hashes:
            raise ValueError("Demo leaked into pilot: " + p.name)
print("PASS 02-A: 3 images, 17 boxes", dict(counts))
