"""Optional integration smoke test: decode train and val using Ultralytics, no training."""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true", help="Check pending samples in isolated pilot folder")
    args = parser.parse_args()
    config = ROOT / "ai/data/processed" / ("s02_pilot" if args.pilot else "s02") / "data.yaml"
    print("PILOT (unapproved)" if args.pilot else "Approved dataset")
    if not config.is_file():
        print("BLOCKED: build S02 with approved train/val data first.", file=sys.stderr)
        return 2
    try:
        import ultralytics
        from ultralytics.data.dataset import YOLODataset
        from ultralytics.data.utils import check_det_dataset
    except ImportError:
        print("BLOCKED: install the group's agreed Ultralytics/PyTorch environment.", file=sys.stderr)
        return 2
    try:
        print(f"Ultralytics {ultralytics.__version__}")
        data = check_det_dataset(str(config), autodownload=False)
        for split in (("train", "val", "test") if args.pilot else ("train", "val")):
            dataset = YOLODataset(img_path=data[split], data=data, task="detect",
                                  imgsz=640, augment=False, cache=False)
            expected = len(list((config.parent / "images" / split).glob("*.jpg")))
            if not expected or len(dataset) != expected:
                raise ValueError(f"{split}: loader count {len(dataset)} != expected {expected}")
            boxes = 0
            for index in range(len(dataset)):
                sample = dataset[index]
                label = config.parent / "labels" / split / (Path(dataset.im_files[index]).stem + ".txt")
                ids = [int(line.split()[0]) for line in label.read_text().splitlines() if line.strip()]
                if sorted(sample["cls"].flatten().tolist()) != sorted(ids):
                    raise ValueError(f"{label.name}: unexpected class IDs or missing boxes")
                boxes += len(ids)
            print(f"PASS {split}: decoded {len(dataset)} samples, {boxes} boxes")
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
