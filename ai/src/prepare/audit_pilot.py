"""Offline integrity audit of the unapproved S02 pilot; no model or training."""
import argparse
import json
from itertools import combinations
from pathlib import Path

import yaml
from PIL import Image

try:
    from .normalize import read_labels
    from .review_drafts import CLASSES, ROOT, SPLITS, inspect_drafts
except ImportError:
    from normalize import read_labels
    from review_drafts import CLASSES, ROOT, SPLITS, inspect_drafts


def dhash(path):
    with Image.open(path) as im:
        small = im.convert('L').resize((9, 8), Image.Resampling.LANCZOS)
        pixels = list(small.tobytes())
    bits = 0
    for y in range(8):
        for x in range(8):
            bits = (bits << 1) | (pixels[y*9+x] > pixels[y*9+x+1])
    return bits


def audit(root=ROOT):
    drafts = inspect_drafts(root)
    pilot = root / 'ai/data/processed/s02_pilot'
    cfg = yaml.safe_load((pilot/'data.yaml').read_text(encoding='utf8'))
    if 'path' in cfg or cfg.get('names') != dict(enumerate(CLASSES)) or cfg.get('nc') != len(CLASSES):
        raise ValueError('Pilot config not portable or class mapping mismatch')
    pairs = [r for r in drafts['details'] if r['status'] != 'excluded']
    stats, hashes = {}, []
    for split in SPLITS:
        if cfg.get(split) != 'images/'+split:
            raise ValueError(f'{split}: unexpected config path')
        rows = [r for r in pairs if r['split'] == split]
        ids = {r['image_id'] for r in rows}
        listed = (pilot/(split+'.txt')).read_text().splitlines()
        if len(listed) != len(ids) or set(listed) != ids:
            raise ValueError(f'{split}: stale ID list')
        for kind, ext in [('images','.jpg'),('labels','.txt')]:
            actual = {p.name for p in (pilot/kind/split).iterdir() if p.is_file()}
            expected = {i+ext for i in ids}
            if actual != expected:
                raise ValueError(f'{split}/{kind}: unexpected or missing files')
        counts = dict.fromkeys(CLASSES, 0)
        backgrounds = 0
        for r in rows:
            i, g = r['image_id'], r['group_id']
            for src, dst, ext in [('raw','images','.jpg'),('annotations','labels','.txt')]:
                original = root/'ai/data'/src/g/(i+ext)
                copied = pilot/dst/split/(i+ext)
                if original.read_bytes() != copied.read_bytes():
                    raise ValueError(f'{i}: stale {dst} copy')
            labels = read_labels(pilot/'labels'/split/(i+'.txt'))
            for cls in labels:
                counts[CLASSES[cls]] += 1
            backgrounds += not labels
            hashes.append((i, split, dhash(pilot/'images'/split/(i+'.jpg'))))
        stats[split] = {'images':len(rows), 'boxes':counts, 'background':backgrounds,
                        'missing_classes':[k for k,v in counts.items() if not v]}
    near = [{'a':a[0], 'b':b[0], 'distance':(a[2]^b[2]).bit_count()}
            for a,b in combinations(hashes,2) if a[1]!=b[1] and (a[2]^b[2]).bit_count() <= 6]
    return {'snapshot_integrity':'PASS','splits':stats,'approved_pairs':drafts['approved_pairs'],
            'cross_split_dhash_flags':near,'cross_split_pairs_checked':sum(a[1]!=b[1] for a,b in combinations(hashes,2)),
            'note':'dHash flags are heuristic only; no flag does not prove independence. Pilot is unapproved, no training.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',type=Path,default=ROOT/'data/s02/pilot_integrity_report.json')
    args = parser.parse_args()
    result = audit()
    args.report.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(json.dumps(result,indent=2))
