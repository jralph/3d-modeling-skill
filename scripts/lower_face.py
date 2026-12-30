"""Measure paired jaw profiles at fixed posture. Results always require visual review."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from assembly_index import local
from cranial import fixed_anchors, foreground
from decisions import note
from detail import need, sha
from posture import capture, POINTS

VIEWS = ('left', 'right')


def finite(n):
    return type(n) in (float, int) and np.isfinite(n)


def profile(mask, crown, chin, right=False):
    """Reflect for measurement only. Return sample coordinates in the original image."""
    need(mask.ndim == 2 and mask.dtype == bool and finite(crown) and finite(chin)
         and 0 <= crown < chin < len(mask) and chin - crown >= 100, 'Invalid profile or height')
    h = chin - crown
    width = mask.shape[1]
    if right:
        mask = mask[:, ::-1]
    rows = mask[np.rint(crown + np.arange(30, 96)*h/100).astype(int)]
    need(rows.any(axis=1).all() and not rows[:, [0,-1]].any(), 'Clipped or empty profile rows')
    front = rows.argmax(axis=1)
    rear = np.median(width-1-rows[:12, ::-1].argmax(axis=1))

    def native(x):
        return float(width-1-x if right else x)

    def point(start, stop):
        i = start-30 + int(front[start-30:stop-30].argmin())
        return [native(front[i]), round(crown+(i+30)*h/100)]

    nose, lip, pad = point(55,73), point(72,82), point(88,96)
    x0 = native(nose[0])
    need(x0 < min(native(lip[0]), native(pad[0])), 'Check profile direction and nose band')
    start, stop = round(crown+.86*h), round(crown+1.10*h)
    need(stop <= len(mask), 'Leave room below chin')

    def underside(f):
        x = round(x0+f*h)
        need(2 <= x < width-2, 'Clipped sample')
        strip = mask[start:stop, x-2:x+3]
        need(strip[0].all() and (~strip).any(axis=0).all(), 'Hidden or missing chin boundary')
        first = (~strip).argmax(axis=0)
        need((first+2 < len(strip)).all() and
             all(not strip[y:y+3, i].any() for i,y in enumerate(first)), 'Unstable chin boundary')
        return [native(x), float(start+np.median(first))]

    a, b = underside(.18), underside(.30)
    return dict(height_px=h, nose_px=nose, lip_px=lip, pad_px=pad, underside_px=[a,b],
                rise_pct=100*(a[1]-b[1])/h, nose_to_pad_pct=100*(native(pad[0])-x0)/h,
                lip_to_pad_pct=100*(native(pad[0])-native(lip[0]))/h,
                nose_to_rear_pct=float(100*(rear-x0)/h))


def observe(root, item, view, crown, chin):
    path = local(root,item['image'])
    row = dict(image_sha256=sha(path))
    with Image.open(path) as im:
        mask = foreground(root,item,im,row)
    row.update(profile(mask,crown,chin,view=='right'))
    return row


def check_motion(base, current, movement, limit):
    need(isinstance(movement,list) and len(movement)==2 and all(map(finite,movement)),
         'Declare ear setback and rise in mm')
    need(base[2]['mapping_sha256'] == current[2]['mapping_sha256'], 'Landmark mapping changed')
    expected = np.array([[0,*movement] if k.startswith('ear_') else [0,0,0] for k in POINTS])
    return fixed_anchors(base,current,expected,limit)


def analyse(config):
    data = json.loads(config.read_text())
    root = config.parent
    limit = data['anchor_tolerance_mm']
    need(finite(limit) and limit >= 0 and note(data['revision']), 'Check revision and anchor tolerance')
    refs = {}
    for label, group in data['references'].items():
        need(set(group)==set(VIEWS), 'Supply both profiles for each reference')
        refs[label] = {k:observe(root,v,k,v['crown'],v['chin']) for k,v in group.items()}
    entries, control = data['trials'], data['control']
    need(refs and len(entries)>=2 and control in entries, 'Supply references, control and trial')
    need(entries[control]['ear_back_up_mm']==[0,0], 'Start from unchanged ears')
    base = capture(root,entries[control])
    trials = {}
    for label, item in entries.items():
        current = base if label==control else capture(root,item)
        delta = item['ear_back_up_mm']
        error = check_motion(base,current,delta,limit)
        rig, _, report = current
        views = {}
        for k in VIEWS:
            pts = report['projected_px'][k]
            spec = dict(item['separation'],image=str(Path(item['folder'])/rig['shots'][k]['image']))
            if 'masks' in item:
                spec.update(method='mask',mask=item['masks'][k])
            row = observe(root,spec,k,pts['crown'][1],pts['chin'][1])
            ear = pts['ear_'+k[0]]
            row['ear_anchor_px'] = ear
            row['nose_to_ear_pct'] = (1 if k=='left' else -1)*100*(ear[0]-row['nose_px'][0])/row['height_px']
            row['ear_to_rear_pct'] = row['nose_to_rear_pct']-row['nose_to_ear_pct']
            views[k] = row
        trials[label] = dict(rig_sha256=report['rig_sha256'],max_anchor_error_mm=error,
                             ear_back_up_mm=delta,views=views)
    return dict(revision=data['revision'],config_sha256=sha(config),control=control,
                references=refs,trials=trials,decision='REVIEW')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    result = analyse(args.config)
    with args.output.open('x') as out:
        json.dump(result,out,indent=2,allow_nan=False)
        out.write('\n')
    print('REVIEW',len(result['trials']),'states')
