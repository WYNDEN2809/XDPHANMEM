"""Synthetic test fixtures only; never included in the project dataset."""
import csv
import sys
import tempfile
import unittest
from pathlib import Path
import yaml
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src/prepare"))
from split import FIELDS, load_manifest
from normalize import read_labels
from pilot import build_pilot
from audit_pilot import audit
from validate_dataset import inspect, build, CLASSES

REPO = Path(__file__).resolve().parents[2]


class DatasetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="SkyInspect S02 ")
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for d in ("data/s02", "ai/configs", "ai/data/splits", "anh_mau"):
            (self.root / d).mkdir(parents=True)
        (self.root / "data/classes.txt").write_text("\n".join(CLASSES)+"\n")
        (self.root / "ai/configs/data.yaml").write_bytes((REPO/"ai/configs/data.yaml").read_bytes())
        self.rows = []
        for i, split in enumerate(("train", "val", "test")):
            group = f"group{i}"
            for d in ("raw", "annotations"):
                (self.root / "ai/data" / d / group).mkdir(parents=True)
            Image.new("RGB", (32, 32), (i*50, 180, 20)).save(self.root / "ai/data/raw" / group / f"image{i}.jpg")
            (self.root / "ai/data/annotations" / group / f"image{i}.txt").write_text(
                f"{i} 0.5 0.5 0.4 0.4\n" if i < 2 else "")
            self.rows.append([f"image{i}", group, split, f"https://example.invalid/{i}", "fixture",
                "CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/", str(i), "P3",
                "approved", "fixture", "synthetic only"])
        self.write_manifest()

    def write_manifest(self):
        with (self.root/"data/s02/sources.csv").open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(FIELDS)
            writer.writerows(self.rows)

    def test_valid_build_and_background(self):
        pairs, cfg, report = inspect(self.root)
        self.assertTrue(report["train_val_nonempty"])
        self.assertEqual(report["approved_images"], 3)
        self.assertEqual(report["splits"]["test"]["background"], 1)
        self.assertFalse(report["training_ready"])
        output = build(self.root, pairs, cfg)
        self.assertTrue((output/"images/train/image0.jpg").is_file())
        self.assertTrue((output/"labels/test/image2.txt").is_file())
        # Compare parsed paths, including Windows 8.3 aliases, spaces and YAML quoting.
        stored = yaml.safe_load((output / "data.yaml").read_text(encoding="utf-8"))["path"]
        self.assertTrue(Path(stored).is_absolute())
        self.assertEqual(Path(stored).resolve(), output.resolve())

    def test_pilot_snapshot_integrity(self):
        build_pilot(self.root)
        report = audit(self.root)
        self.assertEqual(report['snapshot_integrity'], 'PASS')
        self.assertEqual(report['splits']['test']['background'], 1)
        self.assertEqual(report['cross_split_pairs_checked'], 3)

    def test_pilot_stale_label(self):
        output = build_pilot(self.root)
        (output/'labels/train/image0.txt').write_text('0 .5 .5 .3 .3\n')
        with self.assertRaisesRegex(ValueError, 'stale labels copy'):
            audit(self.root)

    def test_pilot_extra_file(self):
        output = build_pilot(self.root)
        (output/'labels/test/unlisted.txt').write_text('')
        with self.assertRaisesRegex(ValueError, 'unexpected or missing files'):
            audit(self.root)

    def test_group_leakage(self):
        self.rows[1][1] = self.rows[0][1]
        self.write_manifest()
        with self.assertRaisesRegex(ValueError, "group leakage"):
            load_manifest(self.root/"data/s02/sources.csv")

    def test_missing_label(self):
        (self.root/"ai/data/annotations/group1/image1.txt").unlink()
        with self.assertRaisesRegex(ValueError, "Missing approved"):
            inspect(self.root)

    def test_duplicate_pixels(self):
        (self.root/"ai/data/raw/group1/image1.jpg").write_bytes(
            (self.root/"ai/data/raw/group0/image0.jpg").read_bytes())
        with self.assertRaisesRegex(ValueError, "Duplicate decoded"):
            inspect(self.root)

    def test_invalid_bbox(self):
        file = self.root/"bad.txt"
        for line in ("3 .5 .5 .2 .2", "0 .99 .5 .5 .5", "1 nan .5 .2 .2", "0 .5 .5 0 .2"):
            file.write_text(line)
            with self.assertRaises(ValueError):
                read_labels(file)

    def test_unreviewed_excluded(self):
        for row in self.rows:
            row[9], row[10] = "pending", ""
        self.write_manifest()
        _, _, report = inspect(self.root)
        self.assertEqual(report["approved_images"], 0)
        self.assertFalse(report["train_val_nonempty"])


if __name__ == "__main__":
    unittest.main()
