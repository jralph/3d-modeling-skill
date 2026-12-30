"""Compare bare head trials at fixed posture. This diagnostic cannot approve a model."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from assembly_index import local
from cameras import HORIZONTAL
from decisions import note
from detail import need, sha
from posture import capture, POINTS

REQUIRED = {'front', 'left', 'right'}
SIDES = set(HORIZONTAL) - {'front', 'back'}


def outline_metrics(mask, crown, chin, reflected=False):
    """Summarise two visible bands, with one global scale and no per-row registration."""
    need(mask.ndim == 2 and 0 <= crown < chin < len(mask) and chin-crown >= 100,
         'Check mask and crown-to-chin interval')
    h = chin-crown
    if reflected:
        mask = mask[:, ::-1]
    strip = mask[int(np.ceil(crown+.10*h)):int(np.ceil(crown+.74*h))+1]
    need(strip.any(axis=1).all() and not strip[:,[0,-1]].any(), 'Clipped or incomplete skull')
    rows = mask[np.rint(crown + np.arange(81)*h/100).astype(int)]
    anterior = rows.argmax(axis=1)*100/h
    posterior = (mask.shape[1]-1-rows[:,::-1].argmax(axis=1))*100/h
    lower = np.median(anterior[35:40])
    upper = np.median(anterior[18:23])
    rear = np.median(posterior[30:42])
    return dict(forehead_deg=float(np.degrees(np.arctan2(upper-lower,17))),
                brow_to_rear_pct=float(rear-lower),
                nose_to_rear_pct=float(rear-anterior[55:73].min()),
                rear_arc_pct=float(rear-np.median(posterior[11:17])))


def foreground(root, item, im, row):
    """Read a native-size silhouette and bind any external mask to the report."""
    method = item.get('method','mask')
    if method == 'mask':
        matte = local(root,item['mask'])
        with Image.open(matte) as m:
            need(im.size == m.size, 'Wrong mask size')
            mask = np.asarray(m.convert('L')) >= 128
        row['mask_sha256'] = sha(matte)
    else:
        need(method in ('red','red_minus_blue') and type(item['threshold']) is int,
             'Document the edge separation')
        pixel = np.asarray(im.convert('RGB'),dtype=np.int16)
        field = pixel[:,:,0]-pixel[:,:,2] if method=='red_minus_blue' else pixel[:,:,0]
        mask = field > item['threshold']
    return mask


def observe(root, item, view, a, b, eye):
    need(all(type(n) in (float,int) and np.isfinite(n) for n in (a,b,eye))
         and 0 <= a < eye < b, 'Invalid crown, eye or chin')
    path = local(root,item['image'])
    with Image.open(path) as im:
        need(b < im.height and b-a >= 100, 'Unusable crown or chin mark')
        row = dict(image_sha256=sha(path),eye_from_crown_pct=100*(eye-a)/(b-a))
        if view == 'front':
            return row
        mask = foreground(root, item, im, row)
    row.update(outline_metrics(mask,a,b,view.startswith('right')))
    return row


def fixed(control, current, down, tolerance):
    """Keep camera and head support fixed. Only the two named eye anchors may translate."""
    need(type(down) in (float,int) and np.isfinite(down),'Declare signed eye movement in mm')
    expected = np.array([[0,0,-down if k.startswith('eye_') else 0] for k in POINTS])
    return fixed_anchors(control,current,expected,tolerance)


def fixed_anchors(control, current, expected, tolerance):
    """Test the declared displacements in posture.POINTS order with one camera rig."""
    a,x,_ = control
    b,y,_ = current
    need(all(a[k] == b[k] for k in ('projection','dimensions','engine','frame'))
         and a['posture']['mm_per_unit']==b['posture']['mm_per_unit']
         and all(np.allclose(a[k],b[k],rtol=0,atol=1e-7) for k in ('pivot','distance','scale'))
         and all(np.allclose(a['shots'][k]['matrix'],b['shots'][k]['matrix'],rtol=0,atol=2e-6)
                 for k in HORIZONTAL), 'Changed cranial camera or units')
    need(expected.shape == x.shape and np.isfinite(expected).all(), 'Missing landmark displacements')
    drift = float(np.linalg.norm((y-x)-expected,axis=1).max())
    need(drift <= tolerance, 'Head, shoulder or eye landmark moved outside the trial')
    return drift


def pitch_sensitivity(points, degrees):
    """Project three fixed sites at hypothetical frontal camera elevations."""
    p = dict(zip(POINTS,points))
    eye = (p['eye_l']+p['eye_r'])/2
    angles = {}
    for value in degrees:
        need(type(value) in (float,int) and np.isfinite(value) and abs(value)<90,
             'Use a valid frontal camera elevation')
        a = np.radians(value)
        up = np.array([0,np.sin(a),np.cos(a)])
        height = (p['crown']-p['chin']) @ up
        top = (p['crown']-eye) @ up
        need(0 < top < height,'Projected landmarks crossed')
        angles[str(value)] = float(100*top/height)
    return angles


def analyse(config):
    data = json.loads(config.read_text())
    root = config.parent
    limit = data['anchor_tolerance_mm']
    need(type(limit) in (int,float) and np.isfinite(limit) and limit>=0 and note(data['revision']),
         'Specify the revision and a finite anchor tolerance')
    need(data['references'] and len(data['trials'])>=2,'Supply art, a control and at least one trial')
    refs = {}
    for name,group in data['references'].items():
        need(REQUIRED <= set(group) <= SIDES|{'front'},'Expected front, profiles and optional turns')
        need(all(v.replace('left','right') in group and v.replace('right','left') in group
                 for v in group), 'Include both sides of each measured turn')
        refs[name] = {k:observe(root,item,k,item['crown'],item['chin'],item['eye'])
                      for k,item in group.items()}
    control = data['control']
    entries = data['trials']
    need(entries[control]['eye_down_mm']==0,'Start from the unshifted eye line')
    base = capture(root,entries[control])
    trials = {}
    for name,item in entries.items():
        current = base if name==control else capture(root,item)
        drift = fixed(base,current,item['eye_down_mm'],limit)
        rig,xyz,report = current
        views = {}
        for view in sorted(SIDES|{'front'}):
            p = report['projected_px'][view]
            trace = dict(item['separation'],image=str(Path(item['folder'])/rig['shots'][view]['image']))
            if 'masks' in item and view!='front':
                trace.update(method='mask',mask=item['masks'][view])
            views[view] = observe(root,trace,view,p['crown'][1],p['chin'][1],
                                  (p['eye_l'][1]+p['eye_r'][1])/2)
        trials[name] = dict(rig_sha256=report['rig_sha256'],max_anchor_error_mm=drift,
                            eye_down_mm=item['eye_down_mm'],views=views,
                            front_pitch_pct=pitch_sensitivity(xyz,data.get('pitch_deg',[0])))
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
