"""S02: verify JPEG pixels and YOLO detection labels without training."""
from hashlib import sha256
from math import isfinite
from pathlib import Path

from PIL import Image


def image_hash(path: Path) -> str:
    """Decode pixels; reject rotated EXIF to avoid mismatched box coordinates."""
    with Image.open(path) as im:
        if im.format != "JPEG":
            raise ValueError(f"{path}: expected JPEG")
        if im.getexif().get(274, 1) != 1:
            raise ValueError(f"{path}: normalize EXIF orientation before labeling")
        rgb = im.convert("RGB")
        return sha256(f"{rgb.size}".encode() + rgb.tobytes()).hexdigest()


def read_labels(path: Path, nc: int = 3) -> list[int]:
    """Empty file means reviewed background; each other line is one bbox."""
    classes = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        fields = line.split()
        if len(fields) != 5:
            raise ValueError(f"{path}:{line_no}: expected class x y w h")
        try:
            cls = int(fields[0])
            x, y, w, h = map(float, fields[1:])
        except ValueError as exc:
            raise ValueError(f"{path}:{line_no}: invalid number") from exc
        if not 0 <= cls < nc or not all(isfinite(v) for v in (x, y, w, h)):
            raise ValueError(f"{path}:{line_no}: invalid class or coordinate")
        if not (0 < w <= 1 and 0 < h <= 1 and
                0 <= x <= 1 and 0 <= y <= 1 and
                x - w / 2 >= -1e-6 and x + w / 2 <= 1 + 1e-6 and
                y - h / 2 >= -1e-6 and y + h / 2 <= 1 + 1e-6):
            raise ValueError(f"{path}:{line_no}: bbox outside image or empty")
        classes.append(cls)
    return classes
