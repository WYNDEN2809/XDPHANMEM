"""Offline regression tests for P2 intake. No private images required."""
import csv
import hashlib
import io
import json
import random
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src/prepare"))
from check_batch_02b import META, REVIEW, ROOT, digest, receipt, run
from split import FIELDS


class BatchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / REVIEW
        self.archive = self.root / "mock.zip"
        for rel in ("ai/configs/data.yaml", "data/classes.txt"):
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / rel, self.root / rel)
        (self.root / META).parent.mkdir(parents=True)
        self.spec = receipt(ROOT)
        with ZipFile(self.archive, "w") as z:
            z.write(self.root / "data/classes.txt", "classes.txt")
            z.writestr("ket_qua_kiem_tra.txt", "test")
            for idx, row in enumerate(self.spec["rows"]):
                name = row["name"]
                pixels = random.Random(idx).randbytes(80 * 48)
                img = Image.frombytes("L", (80, 48), pixels)
                buffer = io.BytesIO()
                exif = Image.Exif()
                exif[274] = row["exif_orientation"]
                img.save(buffer, format="JPEG", exif=exif)
                photo = buffer.getvalue()
                row["display_size"] = [48, 80] if idx == 3 else [80, 48]
                row["image_sha256"] = hashlib.sha256(photo).hexdigest()
                labels = "".join(f"{idx // 2} 0.{j+1} .4 .1 .2\n" for j in range(row["boxes"])).encode()
                row["label_sha256"] = hashlib.sha256(labels).hexdigest()
                z.writestr(f"images/{name}.jpg", photo)
                z.writestr(f"labels/{name}.txt", labels)
        self.spec["archive_sha256"] = digest(self.archive)
        self.save()
        with (self.root / "data/s02/sources.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(FIELDS)
            w.writerow(["s02_014", "kebabknight_rising_damp", "val", "https://example.invalid",
                        "test", "", "", "1", "P2", "pending", "", "synthetic"])

    def save(self):
        (self.root / META).write_text(json.dumps(self.spec), encoding="utf-8")

    def test_provider_is_p2(self):
        for k in ("provided_by", "annotator"):
            self.assertEqual(self.spec[k], "Nguyễn Huy Đức (P2)")
        self.assertEqual(self.spec["task"], "T02-P2")

    def test_private_rotation_and_idempotence(self):
        report = run(self.root, self.archive)
        self.assertEqual(report["boxes"], 19)
        self.assertEqual(report["status"], {"pending": 4, "duplicate": 1, "excluded": 1})
        self.assertFalse(report["pilot_checked"])
        self.assertEqual(report, run(self.root, self.archive))
        self.assertEqual(report["added_to_splits"], 0)
        self.assertFalse((self.root / "ai/data/processed/s02").exists())
        with Image.open(next((self.out / "images").glob("07*"))) as photo:
            self.assertEqual(photo.size, (48, 80))
            self.assertEqual(photo.getexif().get(274, 1), 1)
        self.assertTrue((self.out / "So_sanh_02B.html").exists())

    def test_changed_archive(self):
        with ZipFile(self.archive, "a") as z:
            z.writestr("../extra.txt", "invalid")
        with self.assertRaisesRegex(ValueError, "archive"):
            run(self.root, self.archive)
        self.assertFalse(self.out.exists())

    def test_unexpected_members(self):
        with ZipFile(self.archive, "a") as z:
            z.writestr("unexpected.txt", "invalid")
        self.spec["archive_sha256"] = digest(self.archive)
        self.save()
        with self.assertRaisesRegex(ValueError, "unexpected"):
            run(self.root, self.archive)
        self.assertFalse(self.out.exists())

    def test_label_change_is_not_overwritten(self):
        run(self.root, self.archive)
        label = next((self.out / "labels").glob("05*"))
        label.write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "changed"):
            run(self.root, self.archive)
        self.assertEqual(label.read_bytes(), b"")

    def test_missing_pair(self):
        run(self.root, self.archive)
        next((self.out / "images").glob("04*")).unlink()
        with self.assertRaisesRegex(ValueError, "missing"):
            run(self.root)

    def test_wrong_class_order(self):
        (self.root / "data/classes.txt").write_text("crack\npaint_peeling\ndamp_seepage\n")
        with self.assertRaisesRegex(ValueError, "class order"):
            run(self.root, self.archive)
        self.assertFalse(self.out.exists())

    def test_require_pilot(self):
        with self.assertRaisesRegex(ValueError, "pilot"):
            run(self.root, self.archive, True)
        self.assertFalse(self.out.exists())

    def test_known_match_and_leakage(self):
        run(self.root, self.archive)
        ref = self.root / "ai/data/processed/s02_pilot"
        for group in ("images", "labels"):
            (ref / group / "val").mkdir(parents=True)
        shutil.copyfile(next((self.out / "images").glob("06*")), ref / "images/val/s02_014.jpg")
        lines = self.spec["rows"][2]["reference_boxes"]
        (ref / "labels/val/s02_014.txt").write_text("\n".join(lines))
        report = run(self.root, require_pilot=True)
        self.assertEqual(len(report["dhash_flags"]), 1)
        approved = self.root / "ai/data/processed/s02/images/train"
        approved.mkdir(parents=True)
        shutil.copyfile(next((self.out / "images").glob("06*")), approved / "renamed.jpg")
        with self.assertRaisesRegex(ValueError, "leakage"):
            run(self.root)
