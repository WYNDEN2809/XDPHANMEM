"""Decode real YOLO data, an isolated pilot, or a review batch without training."""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def decode(dataset_class, data, title, images, labels):
    dataset = dataset_class(img_path=str(images), data=data, task="detect",
                            imgsz=640, augment=False, cache=False)
    expected = {p.stem for p in images.glob("*.jpg")}
    if not expected or len(dataset) != len(expected) or {Path(p).stem for p in dataset.im_files} != expected:
        raise ValueError(f"{title}: unexpected or missing images in loader")
    boxes = 0
    for index, filename in enumerate(dataset.im_files):
        sample = dataset[index]
        label = labels / (Path(filename).stem + ".txt")
        ids = [int(line.split()[0]) for line in label.read_text().splitlines() if line.strip()]
        if sorted(sample["cls"].flatten().tolist()) != sorted(ids) or len(sample["bboxes"]) != len(ids):
            raise ValueError(f"{label.name}: unexpected class IDs or missing boxes")
        boxes += len(ids)
    print(f"PASS {title}: decoded {len(dataset)} samples, {boxes} boxes")


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pilot", action="store_true", help="Check pending samples in isolated pilot folder")
    mode.add_argument("--batch-02b", action="store_true", help="Read P2's six photos for review only")
    args = parser.parse_args()
    config = ROOT / "ai/data/processed" / ("s02_pilot" if args.pilot else "s02") / "data.yaml"
    if not args.batch_02b and not config.is_file():
        print("BLOCKED: build the requested dataset first.", file=sys.stderr)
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
        if args.batch_02b:
            from check_batch_02b import CLASSES, REVIEW, run

            run(ROOT)
            folder = ROOT / REVIEW
            data = {"names": dict(enumerate(CLASSES)), "nc": len(CLASSES)}
            decode(YOLODataset, data, "02-B (review only)", folder / "images", folder / "labels")
        else:
            print("PILOT (unapproved)" if args.pilot else "Approved dataset")
            data = check_det_dataset(str(config), autodownload=False)
            for split in (("train", "val", "test") if args.pilot else ("train", "val")):
                decode(YOLODataset, data, split, Path(data[split]), config.parent / "labels" / split)
    except (ValueError, OSError, KeyError, RuntimeError, AssertionError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
