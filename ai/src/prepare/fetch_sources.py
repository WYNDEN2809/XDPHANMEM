"""Download listed Commons candidates to local raw directories; never approve labels."""
import argparse
import io
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit, quote
from urllib.request import Request, urlopen

from PIL import Image, ImageOps

try:
    from .split import load_manifest
except ImportError:
    from split import load_manifest

ROOT = Path(__file__).resolve().parents[3]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contact", required=True, help="Your contact email for Wikimedia User-Agent")
    parser.add_argument("--assignee", choices=["P1", "P2", "P3", "P4", "P5"])
    args = parser.parse_args()
    failures = 0
    for row in load_manifest(ROOT / "data/s02/sources.csv"):
        if row["status"] == "excluded" or (args.assignee and row["assignee"] != args.assignee):
            continue
        dst = ROOT / "ai/data/raw" / row["group_id"] / (row["image_id"] + ".jpg")
        if dst.exists():
            print(f"SKIP existing {dst.name}")
            continue
        src = urlsplit(row["source_url"])
        if src.netloc != "commons.wikimedia.org" or not src.path.startswith("/wiki/File:"):
            print(f"MANUAL DOWNLOAD {row['source_url']}")
            failures += 1
            continue
        title = unquote(src.path[len("/wiki/File:"):])
        url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + quote(title, safe="")
        request = Request(url, headers={"User-Agent": f"SkyInspect-S02/1.0 ({args.contact})"})
        try:
            with urlopen(request, timeout=30) as response:
                if urlsplit(response.url).netloc not in {"commons.wikimedia.org", "upload.wikimedia.org"}:
                    raise ValueError("Unexpected redirect destination")
                data = response.read(30_000_001)
            if len(data) > 30_000_000:
                raise ValueError("Image too large; download manually")
            with Image.open(io.BytesIO(data)) as original:
                img = ImageOps.exif_transpose(original).convert("RGB")
            dst.parent.mkdir(parents=True, exist_ok=True)
            tmp = dst.with_suffix(".part")
            img.save(tmp, format="JPEG", quality=95)
            tmp.replace(dst)
            print(f"OK {dst.name} (orientation normalized, RGB JPEG re-encoded)")
        except (OSError, ValueError) as exc:
            failures += 1
            print(f"FAIL {row['image_id']}: {exc}; open source page manually")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
