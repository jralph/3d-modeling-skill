"""Validate the geometry of a camera orbit and bind two independent visual reviews."""
import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image

from assembly_index import local
from decisions import note
from detail import need, sha

ANGLES = tuple(range(0, 360, 5))


def scopes(plan, subject, facial, character):
    """Full characters need both the silhouette and a close view of the head."""
    if character:
        return {'head', 'assembly'}
    parts = ' '.join(plan['components'][subject]).lower()
    result = {'head'} if facial else set()
    if (subject in plan.get('creatures', []) or subject in plan.get('turntables', [])
            or re.search(r'\b(humanoid|anatomy|creature|human|torso|pelvis)\b', parts.replace('_',' '))
            or 'body' in [c.lower() for c in plan['components'][subject]]):
        result.add('assembly')
    return result


def inspect_orbit(folder, revision, source):
    path = local(folder, 'orbit.json')
    record = json.loads(path.read_text())
    need(record['revision'] == revision and record['source_sha256'] == sha(source),
         'Stale orbit source or revision')
    need([f['yaw'] for f in record['frames']] == list(ANGLES), 'Expected 72 ordered five-degree samples')
    base = np.asarray(record['front'], float)
    pivot = np.asarray(record['pivot'], float)
    need(base.shape == (4,4) and pivot.shape == (3,) and np.isfinite(base).all() and np.isfinite(pivot).all(),
         'Invalid orbit transforms')
    radius = np.linalg.norm(base[:3,3]-pivot)
    need(radius > 1e-6 and np.allclose(base[3], [0,0,0,1]) and
         np.allclose(base[:3,2], (base[:3,3]-pivot)/radius, atol=1e-4) and
         np.allclose(base[:3,1], [0,0,1], atol=1e-4) and
         np.allclose(np.linalg.det(base[:3,:3]), 1, atol=1e-4) and
         np.allclose(base[:3,:3].T@base[:3,:3], np.eye(3), atol=1e-4),
         'Use a level, upright, unscaled front camera aimed at the pivot')
    need(record['projection'] in ('PERSP', 'ORTHO') and note(record['engine']) and
         isinstance(record['frame'], int) and
         np.isfinite([record['ortho_scale'],record['lens']]).all() and
         min(record['ortho_scale'],record['lens']) > 0, 'Invalid orbit camera')
    aspect, shift = record['pixel_aspect'], record['shift']
    need(len(aspect) == len(shift) == 2 and min(aspect) > 0 and np.isfinite([aspect,shift]).all(),
         'Invalid pixel aspect or camera shift')
    fingerprints = set()
    for i, shot in enumerate(record['frames']):
        yaw = ANGLES[i]
        need(shot['image'] == f'{yaw:03}.png', 'Wrong frame name or order')
        image = local(folder, shot['image'])
        need(sha(image) == shot['sha256'], f'Changed orbit frame at {yaw}')
        a = np.deg2rad(yaw)
        c, s = np.cos(a), np.sin(a)
        rot = np.array([[c,-s,0],[s,c,0],[0,0,1]])
        expected = base.copy()
        expected[:3,:3] = rot @ base[:3,:3]
        expected[:3,3] = pivot + rot @ (base[:3,3]-pivot)
        m = np.asarray(shot['camera'],float)
        need(m.shape == (4,4) and np.allclose(expected,m,atol=2e-5,rtol=2e-5),
             f'Off-axis, shifted or incorrectly labelled camera at {yaw}')
        with Image.open(image) as im:
            need(im.format == 'PNG' and list(im.size) == record['dimensions'], 'Inconsistent orbit frame')
            rgb = im.convert('RGB')
            need(any(lo != hi for lo,hi in rgb.getextrema()), 'Blank orbit frame')
            digest = hashlib.sha256(rgb.tobytes()).digest()
            need(digest not in fingerprints, 'Repeated orbit pixels')
            fingerprints.add(digest)
    return sha(path)


def authority(root, row, views, hashes):
    item = row['identity']
    need(item['revision'] == row['revision'] and note(item['invariants']), 'Stale identity rules')
    hashes.append(sha(local(root, item['original'])))
    regions = item['regions']
    need(isinstance(regions, dict) and regions, 'Assign authority by anatomical region')
    canonical = json.loads(local(root, row['composition']['config']).read_text())['canonical']
    for key, part in regions.items():
        need(note(key) and part['primary'] in canonical and part['primary'] in views
             and isinstance(part['support'], list) and set(part['support']) <= set(views)
             and part['primary'] not in part['support'] and part['confidence'] in ('high','medium','low')
             and note(part['basis']) and note(part['protected']), 'Incomplete regional authority')
        need(part['mode'] in ('constraint','guide','disputed') and
             not (part['confidence'] == 'low' and part['mode'] == 'constraint'),
             'Low-confidence artwork cannot force geometry')
        if part['mode'] == 'disputed':
            need(note(part['resolution']) and part['support'], 'Resolve or quarantine conflicting views')
    hashes.append(sha(local(root, item['camera_review'])))


def check(root, stage, subject, row, views, required, hashes, used=None):
    used = set() if used is None else used
    if not required or stage == 'lod':
        return
    if stage == 'reference':
        authority(root, row, views, hashes)
        return
    reference = json.loads((root/'reference.json').read_text())['subjects'][subject]['identity']
    reports = row['turntables']
    need(set(reports) == required, 'Missing or unexpected turntable scope')
    for scope in sorted(required):
        item = reports[scope]
        folder = local(root, item['folder'])
        source = local(root, item['source'])
        digest = inspect_orbit(folder, row['revision'], source)
        need(digest not in used and item['manifest_sha256'] == digest and
             item['stage'] == stage and item['revision'] == row['revision'],
             'Stale or reused turntable review')
        need(item['review_order'] == ['unaided','matched'], 'Review rotation before showing the design')
        for role in item['review_order']:
            verdict = item[role]
            need(verdict['verdict'] == 'PASS' and verdict['blockers'] == [] and
                 verdict['independent'] is True and verdict['fresh_context'] is True and
                 verdict['manifest_sha256'] == digest and note(verdict['reviewer']) and
                 verdict['images_only'] is True and verdict['before_feedback'] is True and
                 verdict['references_visible'] is (role=='matched'), 'Unresolved or biased orbit verdict')
            report = sha(local(root, verdict['report']))
            need(report not in used, 'Use independent turntable reports')
            hashes.append(report)
            used.add(report)
        first, second = item['unaided'], item['matched']
        need(first['reviewer'].strip().casefold() != second['reviewer'].strip().casefold() and first['angles'] == list(ANGLES)
             and all(note(first[k]) for k in ('continuity','anatomy','identity','wraparound')),
             'Incomplete independent rotation review')
        need(set(second['regions']) == set(reference['regions']) and
             all(note(s) for s in second['regions'].values()) and
             all(note(second[k]) for k in ('camera_fit','artistic_preference','reference_conflicts')),
             'Check each protected region against the original artwork')
        hashes.append(digest)
        used.add(digest)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('source', type=Path)
    parser.add_argument('revision')
    args = parser.parse_args()
    print(inspect_orbit(args.folder, args.revision, args.source))
