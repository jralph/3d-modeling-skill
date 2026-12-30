"""Audit the neutral camera rig and the evidence used to select illustrated targets."""
import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image

from assembly_index import local
from cameras import ANGLES, HORIZONTAL, VIEWS
from decisions import note
from detail import need, sha


def pixels(path, dimensions=None):
    with Image.open(path) as image:
        if dimensions is not None:
            need(image.format == 'PNG' and list(image.size) == dimensions, 'Guide size or format changed')
        rgb = image.convert('RGB')
        need(any(lo != hi for lo, hi in rgb.getextrema()), 'Empty image')
        return (rgb.size, hashlib.sha256(rgb.tobytes()).hexdigest())


def matrix(yaw, elevation, pivot, radius):
    az, el = np.radians([-yaw, elevation])
    c, s = np.cos(az), np.sin(az)
    u, v = np.cos(el), np.sin(el)
    m = np.eye(4)
    m[:3,:3] = [[c, -s*v, s*u], [s, c*v, -c*u], [0, u, v]]
    m[:3,3] = pivot + radius*m[:3,2]
    return m


def inspect_rig(folder, source=None, excluded=()):
    path = local(folder, 'guides.json')
    rig = json.loads(path.read_text())
    fingerprint = rig['source_sha256']
    need(note(rig['source']) and re.fullmatch('[a-f0-9]{64}', fingerprint)
         and fingerprint not in excluded, 'Identify an independent spatial source')
    if source is not None:
        need(sha(source) == fingerprint, 'Changed neutral asset')
    pivot = np.asarray(rig['pivot'], dtype=float)
    need(rig['projection'] == 'ORTHO' and note(rig['engine']) and type(rig['frame']) is int
         and pivot.shape == (3,) and np.isfinite(pivot).all()
         and np.isfinite([rig['scale'], rig['distance']]).all()
         and min(rig['scale'], rig['distance']) > 0, 'Invalid fixed guide rig')
    need(set(rig['shots']) in (set(HORIZONTAL), set(ANGLES)), 'Missing or unexpected guide angle')
    seen = set()
    for key, shot in rig['shots'].items():
        need((shot['yaw'], shot['elevation']) == ANGLES[key] and shot['image'] == key+'.png',
             'Incorrect guide angle or path for '+key)
        actual = np.asarray(shot['matrix'], dtype=float)
        expected = matrix(*ANGLES[key], pivot, rig['distance'])
        need(actual.shape == (4,4) and np.allclose(actual, expected, atol=2e-5, rtol=2e-5),
             'Moved camera or pivot at '+key)
        image = local(folder, shot['image'])
        need(shot['sha256'] == sha(image), 'Changed spatial guide '+key)
        sig = pixels(image, rig['dimensions'])
        need(sig not in seen, 'Repeated spatial guide')
        seen.add(sig)
    return rig, sha(path), seen


def check(root, row, views, hashes, character=False):
    """Bind both pools, their review and the image actually used by the sheet."""
    config = local(root, row['reconciliation'])
    rec = json.loads(config.read_text())
    need(rec['revision'] == row['revision'] and set(rec['views']) == set(views)
         and rec['verdict'] == 'PASS' and rec['blockers'] == [], 'Incomplete or stale reference review')
    design = sha(local(root, rec['original']))
    if 'identity' in row:
        need(design == sha(local(root, row['identity']['original'])), 'Different original artwork')
    hashes.extend([sha(config), design, sha(local(root, rec['discrepancies']))])
    guided = rec['mode'] == 'guided'
    need(guided or (rec['mode'] == 'fixed' and note(rec['reason'])),
         'Use guided or document the fixed source constraint')
    if not guided:
        need(set(rec['first']) == set(views), 'Fixed set must cover every view')
        hashes.append(sha(local(root, rec['authority'])))
    source_pixels, output_pixels, guide_pixels = set(), set(), set()
    first, rigs = {}, {}
    for name, path in rec['first'].items():
        file = local(root, path)
        first[name] = sha(file)
        source_pixels.add(pixels(file))
        hashes.append(first[name])
    need(first and len(first) == len(source_pixels), 'Missing or repeated first pass')
    source_pixels.add(pixels(local(root, rec['original'])))
    if guided:
        excluded = {sha(local(root, p)) for p in rec['withheld']}
        hashes.extend(sorted(excluded))
        need(rec['candidate_hidden'] is True and rec['rigs'], 'Withhold the candidate from generation')
        for name, spec in rec['rigs'].items():
            rig, digest, signatures = inspect_rig(local(root, spec['folder']),
                                                  local(root, spec['source']), excluded)
            need(spec['independent'] is True and note(spec['provenance']), 'Check guide provenance')
            hashes.extend([digest, rig['source_sha256']])
            kind = spec.get('kind', 'neutral')
            need(kind in ('neutral','calibrated') and (kind == 'calibrated') == ('trial' in spec),
                 'A calibrated guide needs its own trial evidence')
            if kind == 'calibrated':
                from guide_trial import check as check_trial
                check_trial(root, spec['trial'], digest, hashes, excluded, first)
            rigs[name] = rig
            guide_pixels.update(signatures)
        need(not source_pixels & guide_pixels, 'A spatial guide cannot double as artwork')
    review_set = {}
    for key, item in rec['views'].items():
        need(note(item['anatomy']) and note(item['camera']) and note(item['decision'])
             and item['verdict'] == 'PASS' and item['blockers'] == [], 'Unresolved view '+key)
        options = {}
        if key in first:
            options['first'] = first[key]
        if guided:
            shot = item['shot']
            expected = key if key in ANGLES else key.rsplit('-',1)[-1] if key in VIEWS else None
            if key in ('full-a-pose','full-t-pose'):
                expected = 'front'
            need((expected is None or shot == expected) and shot in rigs[item['rig']]['shots'],
                 'Wrong camera for '+key)
            frame = rigs[item['rig']]['shots'][shot]
            need(frame['sha256'] == item['guide_sha256'] and design == item['design_sha256']
                 and item['context'] and all(first.get(k) == v and k in first for k,v in item['context'].items())
                 and (key not in first or key in item['context']), 'Stale or incomplete generation context')
            need(note(item['prompt']) and note(item['generator']) and item['resampled'] is False,
                 'Record one native generation per view')
            image = local(root, item['second'])
            sig = pixels(image)
            minimum = 4096 if character and key.startswith('full-') else 2048
            need(max(sig[0]) >= minimum, 'Below native resolution at '+key)
            need(sig not in source_pixels | output_pixels | guide_pixels,
                 'Reused artwork, guide or second pass')
            output_pixels.add(sig)
            options['second'] = sha(image)
            hashes.append(options['second'])
        review_set[key] = options
        need(item['selected'] in options and options[item['selected']] == sha(local(root, views[key])),
             'The selected target differs from the sheet at '+key)
    seen, reports = set(), set()
    for role in ('blind','matched'):
        review = rec[role]
        need(note(review['reviewer']) and review['independent'] is True and review['fresh_context'] is True
             and review['before_feedback'] is True and review['images_only'] is True
             and review['design_visible'] is (role == 'matched') and review['candidate_hidden'] is True
             and review['views'] == review_set and review['verdict'] == 'PASS' and review['blockers'] == [],
             'Incomplete independent reference review')
        seen.add(review['reviewer'].strip().casefold())
        reports.add(sha(local(root, review['report'])))
    need(len(seen) == len(reports) == 2, 'Use separate critics and reports')
    hashes.extend(sorted(reports))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--source', type=Path)
    parser.add_argument('--exclude', type=Path, action='append', default=[])
    args = parser.parse_args()
    rig, digest, _ = inspect_rig(args.folder, args.source, {sha(p) for p in args.exclude})
    print(len(rig['shots']), 'calibrated guides', digest)
