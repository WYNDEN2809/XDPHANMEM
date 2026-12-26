"""Stage verified original candidate photos outside all dataset splits. No labels or approval."""
import argparse
import hashlib
import io
import json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]


def verify_original(data, row):
    if len(data) != row['bytes'] or hashlib.sha1(data).hexdigest() != row['sha1']:
        raise ValueError('Original size or SHA-1 differs from Commons record')
    with Image.open(io.BytesIO(data)) as image:
        if image.format != 'JPEG' or list(image.size) != row['size']:
            raise ValueError('Unexpected image format or dimensions')
        image.load()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contact', required=True, help='Contact email for Wikimedia User-Agent')
    parser.add_argument('--timeout', type=float, default=20)
    args = parser.parse_args()
    rows = json.loads((ROOT/'data/s02/candidate_downloads.json').read_text(encoding='utf-8'))
    stage = ROOT/'ai/data/candidate_staging'
    stage.mkdir(parents=True, exist_ok=True)
    failed = 0
    for row in rows:
        target = stage/(row['key']+'.jpg')
        try:
            if target.exists():
                verify_original(target.read_bytes(), row)
            else:
                if urlsplit(row['url']).netloc != 'upload.wikimedia.org':
                    raise ValueError('Unexpected URL host')
                request = Request(row['url'], headers={'User-Agent':f'SkyInspect-S02/1.0 ({args.contact})'})
                with urlopen(request, timeout=args.timeout) as response:
                    if urlsplit(response.url).netloc != 'upload.wikimedia.org':
                        raise ValueError('Unexpected redirect host')
                    data = response.read(row['bytes']+1)
                verify_original(data, row)
                temp = target.with_suffix('.part')
                temp.write_bytes(data)
                temp.replace(target)
            print(f'VERIFIED ORIGINAL (not labeled): {target.name}')
        except (OSError, ValueError) as exc:
            failed += 1
            print(f'BLOCKED {row["key"]}: {exc}')
    return int(bool(failed))


if __name__ == '__main__':
    raise SystemExit(main())
