"""Build a separate, explicitly unapproved loader fixture from real S02 photos."""
import shutil

import yaml
from review_drafts import CLASSES, ROOT, SPLITS, inspect_drafts


def build_pilot(root=ROOT):
    result = inspect_drafts(root)
    cfg = yaml.safe_load((root/'ai/configs/data.yaml').read_text(encoding='utf8'))
    assert_names = (root/'data/classes.txt').read_text(encoding='utf8').splitlines()
    if assert_names != CLASSES or cfg['names'] != dict(enumerate(CLASSES)) or cfg['nc'] != 3:
        raise ValueError('Class mapping mismatch')
    cfg.pop('path', None)
    out = root/'ai/data/processed/s02_pilot'
    rows = [r for r in result['details'] if r['status'] != 'excluded']
    if not all(result['groups_by_split_with_pairs'][s] for s in ('train','val')):
        raise ValueError('Empty train or val')
    for r in rows:
        if not r['label_exists'] or not r['image_exists']:
            raise ValueError('Missing pair '+r['image_id'])
    out.mkdir(parents=True,exist_ok=False)
    for s in SPLITS:
        for kind in ('images','labels'):
            (out/kind/s).mkdir(parents=True)
        (out/(s+'.txt')).write_text(''.join(r['image_id']+'\n' for r in rows if r['split']==s))
    for r in rows:
        for src,dst,ext in [('raw','images','.jpg'),('annotations','labels','.txt')]:
            path=root/'ai/data'/src/r['group_id']/(r['image_id']+ext)
            shutil.copy2(path,out/dst/r['split']/path.name)
    (out/'data.yaml').write_text('# S02 PILOT ONLY - pending review, no training\n'+yaml.safe_dump(cfg,sort_keys=False))
    return out

if __name__ == '__main__':
    print(build_pilot())
