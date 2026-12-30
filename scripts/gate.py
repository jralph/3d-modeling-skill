"""Check a project's review evidence. A file check cannot judge likeness."""
import argparse
import hashlib
import json
from pathlib import Path

STAGES = ('reference', 'grey', 'textured', 'lod')
FOLDERS = dict(reference='reference', grey='grey', textured='engine')
VIEWS = [region + '-' + view for region in ('full', 'shins-feet', 'legs', 'torso', 'head')
         for view in (['front', 'left54', 'right54', 'left', 'right', 'back']
                      + (['top', 'down54', 'up54'] if region == 'full' else []))]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    require(path.is_file() and path.stat().st_size, f'Missing evidence: {path}')
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def check(root, stage, plan, previous):
    report = root / (stage + '.json')
    review = json.loads(report.read_text('utf8'))
    require(review['parent'] == previous, f'{stage}: stale parent revision')
    require(set(review['subjects']) == set(plan['subjects']), f'{stage}: incomplete scope')
    hashes = [previous, digest(report)]
    for subject, views in plan['subjects'].items():
        row = review['subjects'][subject]
        label = f'{stage}/{subject}'
        require(row['verdict'] == 'PASS' and row['blockers'] == [], label + ': unresolved')
        for field in ('revision', 'reviewer', 'comparison', 'retest'):
            require(isinstance(row[field], str) and row[field].strip(), label + ': missing ' + field)
        evidence = row['evidence']
        require(isinstance(evidence, list) and evidence, label + ': no evidence')
        hashes.extend(digest(root / file) for file in evidence)
        if stage == 'lod':
            views = plan['lod_views'][subject]
        elif views == 'sheet':
            views = {key: f'{subject}/{FOLDERS[stage]}/{key}.png' for key in VIEWS}
        else:
            require(isinstance(views, list), label + ': expected view IDs or sheet')
        if stage == 'lod':
            require(isinstance(views, list), label + ': expected LOD view IDs')
        if isinstance(views, list):
            require(views and set(row['views']) == set(views), label + ': incomplete views')
            views = row['views']
        require(isinstance(views, dict) and views, label + ': missing view list')
        for key, file in sorted(views.items()):
            if plan['subjects'][subject] == 'sheet' and stage != 'lod':
                from PIL import Image
                with Image.open(root / file) as image:
                    require(image.format == 'PNG', label + ': expected PNG')
                    image.load()
            hashes.extend([key, digest(root / file)])
    return hashlib.sha256(json.dumps(hashes).encode()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('project', type=Path)
    p.add_argument('stage', choices=STAGES)
    p.add_argument('--pass-review', action='store_true',
                   help='Validate the current stage too and print its fingerprint')
    args = p.parse_args()
    try:
        source = args.project / 'scope.json'
        plan = json.loads(source.read_text('utf8'))
        require(isinstance(plan['subjects'], dict) and plan['subjects'], 'Empty scope')
        previous = digest(source)
        for stage in STAGES[:STAGES.index(args.stage) + int(args.pass_review)]:
            previous = check(args.project, stage, plan, previous)
        print(previous)
    except (KeyError, OSError, TypeError, ValueError) as exc:
        p.error(f'BLOCKED: {exc}')


if __name__ == '__main__':
    main()
