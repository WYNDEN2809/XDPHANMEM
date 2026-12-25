"""S02: split by source/wall group, never random individual images."""
import csv
import re
from pathlib import Path

SPLITS = ("train", "val", "test")
FIELDS = ("image_id", "group_id", "split", "source_url", "author", "license",
          "license_url", "suggested_class", "assignee", "status", "reviewer", "notes")
ID_PATTERN = re.compile(r"[a-zA-Z0-9_-]+")
LICENSES = {"CC BY 2.0", "CC BY 4.0", "CC BY-SA 2.0", "CC BY-SA 4.0", "CC0 1.0"}


def load_manifest(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not set(FIELDS).issubset(reader.fieldnames):
            raise ValueError("Manifest missing required columns")
        rows = list(reader)
    groups, ids, urls = {}, set(), set()
    for row in rows:
        image_id, group, split = (row[k] for k in ("image_id", "group_id", "split"))
        if not ID_PATTERN.fullmatch(image_id) or not ID_PATTERN.fullmatch(group):
            raise ValueError("Invalid image_id/group_id")
        if image_id in ids or split not in SPLITS:
            raise ValueError(f"{image_id}: duplicate ID or invalid split")
        ids.add(image_id)
        if groups.setdefault(group, split) != split:
            raise ValueError(f"Source group leakage: {group}")
        if row["source_url"] in urls:
            raise ValueError(f"Duplicate source page: {row['source_url']}")
        urls.add(row["source_url"])
        if row["status"] not in {"pending", "approved", "excluded"}:
            raise ValueError(f"{image_id}: invalid status")
        if row["status"] == "approved":
            if (not row["source_url"].startswith("https://") or
                    not row["license_url"].startswith("https://") or
                    row["license"] not in LICENSES or not row["author"].strip() or
                    not row["reviewer"].strip()):
                raise ValueError(f"{image_id}: missing reviewed attribution/license")
    return rows
