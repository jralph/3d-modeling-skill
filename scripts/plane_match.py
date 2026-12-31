"""Check that a game model shows the same designed planes as its approved master. Python 3.9+.

Render both plane-ID images from one camera at play resolution, one flat colour per plane,
black outside the subject, with no anti-aliasing, lighting or texture filtering.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from assembly_index import local
from decisions import note as text
from detail import need, sha

# Working values from the Soulbound art style study. They still need testing.
MIN_PX, SHIFT_PX = 8, 2


def ids(path):
    with Image.open(path) as im:
        need(im.format == 'PNG', 'Use lossless PNG plane IDs')
        rgb = np.asarray(im.convert('RGB')).astype(np.int64)
    flat = rgb[..., 0]*65536+rgb[..., 1]*256+rgb[..., 2]
    need(flat.any() and (flat == 0).any(), 'Show the whole subject on black')
    return flat


def edges(image):
    """Pixels touching a different plane, including the outline."""
    mark = np.zeros(image.shape, bool)
    across, down = image[:, 1:] != image[:, :-1], image[1:] != image[:-1]
    mark[:, 1:] |= across
    mark[:, :-1] |= across
    mark[1:] |= down
    mark[:-1] |= down
    return mark


def split(image):
    """Give separate visible islands of one colour their own label."""
    from scipy.ndimage import find_objects, label
    colours, index = np.unique(image, return_inverse=True)
    index = index.reshape(image.shape)+1
    result, total = np.zeros(image.shape, np.int64), 0
    for i, box in enumerate(find_objects(index)):
        if colours[i] == 0:
            continue
        marked, count = label(index[box] == i+1)
        result[box] = np.where(marked > 0, marked+total, result[box])
        total += count
    return result, np.bincount(result.ravel())


def compare(master, game, minimum=MIN_PX, shift=SHIFT_PX):
    from scipy.ndimage import distance_transform_edt
    need(np.isfinite([minimum, shift]).all() and minimum > 0 and shift >= 0, 'Invalid pixel limits')
    a, b = ids(master), ids(game)
    need(a.shape == b.shape, 'Render both models at the same size')
    (planes, area), (other, other_area) = split(a), split(b)
    for labels, sizes, name in ((planes, area, 'master'), (other, other_area, 'game')):
        tiny = sizes[1:][sizes[1:] < 4]
        need(tiny.sum() <= .02*(labels > 0).sum(), name + ' IDs look anti-aliased or unplanned')
    large = np.flatnonzero(area >= minimum**2)
    large = large[large > 0]
    need(len(large), 'No master plane is large enough to check')
    found, count = np.unique(planes*len(other_area)+other, return_counts=True)
    best = {}
    for pair, over in zip(found.tolist(), count.tolist()):
        plane, seen = divmod(pair, len(other_area))
        if plane and seen:
            best[plane] = max(best.get(plane, 0), over/(area[plane]+other_area[seen]-over))
    missing = []
    for plane in large.tolist():
        if best.get(plane, 0) < .5:
            y, x = np.argwhere(planes == plane).mean(0)
            missing.append(dict(x=round(float(x)), y=round(float(y)), pixels=int(area[plane])))
    # Every game border must follow a master border. Borders around small master planes may merge.
    keep = np.where(np.isin(planes, large), planes, -1)
    keep[planes == 0] = 0
    wanted = edges(keep)
    small = distance_transform_edt(keep != -1) <= 1.5 if (keep == -1).any() else np.zeros(keep.shape, bool)
    wanted &= ~small
    from_master = distance_transform_edt(~edges(b))[wanted]
    from_game = distance_transform_edt(~edges(a))[edges(b)]
    worst = max(from_master.max(initial=0), from_game.max(initial=0))
    return dict(version=1, master=sha(master), game=sha(game), min_px=minimum, shift_px=shift,
                checked=len(large), missing=missing, border_shift_px=round(float(worst), 3),
                verdict='PASS' if not missing and worst <= shift else 'REPAIR')


def check_plan(plan):
    chosen = plan.get('plane_views', {})
    need(isinstance(chosen, dict) and set(chosen) <= set(plan['subjects']), 'Unknown plane subject')
    from levels import scaled
    if plan.get('style') == 'high-res-low-poly':
        required = {k for k, v in scaled(plan).items() if v != 'clip'}
        need(required <= set(chosen), 'List plane_views for ' + ', '.join(sorted(required-set(chosen))))
    for name, keys in chosen.items():
        need(isinstance(keys, list) and keys and set(keys) <= set(plan['lod_views'][name]),
             name + ': choose plane_views from its LOD views')


def check(root, plan, subject, row, hashes):
    expected = plan.get('plane_views', {}).get(subject, [])
    records = row.get('plane_match', {})
    need(set(records) == set(expected), f'lod/{subject}: compare planes in ' + ', '.join(expected))
    for key, item in sorted(records.items()):
        saved = local(root, item['report'])
        report = json.loads(saved.read_text('utf8'))
        need((report['min_px'], report['shift_px']) == (MIN_PX, SHIFT_PX) or text(item.get('limits_reason')),
             f'lod/{subject}/{key}: explain changed plane limits')
        need(report == compare(local(root, item['master']), local(root, item['game']),
                               report['min_px'], report['shift_px']),
             f'lod/{subject}/{key}: stale plane report')
        need(report['verdict'] == 'PASS', f'lod/{subject}/{key}: planes are missing or moved')
        hashes.extend([key, sha(saved)])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ('master', 'game', 'output'):
        cli.add_argument(name, type=Path)
    cli.add_argument('--min-px', type=float, default=MIN_PX)
    cli.add_argument('--shift-px', type=float, default=SHIFT_PX)
    args = cli.parse_args()
    try:
        result = compare(args.master, args.game, args.min_px, args.shift_px)
        with args.output.open('x', encoding='utf8') as out:
            json.dump(result, out, indent=2)
    except (ValueError, OSError) as exc:
        cli.error(f'BLOCKED: {exc}')
    print(json.dumps(result, indent=2))
    if result['verdict'] != 'PASS':
        cli.exit(1, 'REPAIR: planes are missing or moved\n')


if __name__ == '__main__':
    main()
