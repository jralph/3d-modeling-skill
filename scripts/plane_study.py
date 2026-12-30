"""Compare shading and normal changes at fixed points across matched profile renders."""
import argparse
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image

from assembly_index import local
from cranial import fixed
from decisions import note
from detail import need, sha
from lower_face import finite
from posture import capture


def probes(points, site_list, offset, radius, side, size):
    """Fractions behind the nose and below the crown, scaled by projected height."""
    need(side in ('left', 'right') and finite(offset) and finite(radius)
         and 0 < radius < offset < 1, 'Check side and sample dimensions')
    top = points['crown'][1]
    height = points['chin'][1] - top
    need(height >= 100, 'Insufficient projected head height')
    r = max(1, round(radius*height))
    need(isinstance(site_list, list) and len(site_list) >= 3, 'Specify at least three sites')
    pairs = []
    for site in site_list:
        need(isinstance(site, list) and len(site)==2 and
             all(finite(x) and 0 < x < 1 for x in site), 'Invalid sampling site')
        u, v = site
        x = round(points['nose'][0] + (1 if side=='left' else -1)*height*u)
        y0, y1 = [round(top+height*(v+d)) for d in (-offset,offset)]
        need(r <= x < size[0]-r and r <= y0 < y1 < size[1]-r and y1-y0 > 2*r,
             'Clipped or overlapping patches')
        pairs.append([x,y0,y1])
    need(len({p[0] for p in pairs}) == len(pairs), 'Repeated sample column')
    return dict(radius_px=r, columns=pairs)


def measure(rgb, sampling, normals):
    """Each pair compares the upper and lower patch in native image coordinates."""
    r = sampling['radius_px']
    values = []
    for x,y0,y1 in sampling['columns']:
        a,b = [np.median(rgb[y-r:y+r+1,x-r:x+r+1],axis=(0,1)) for y in (y0,y1)]
        if normals:
            a,b = a/127.5-1, b/127.5-1
            u,v = np.linalg.norm(a),np.linalg.norm(b)
            need(.90 < u < 1.10 and .90 < v < 1.10,
                 'Expected raw unit normals on the surface')
            value = np.degrees(np.arccos(np.clip((a@b)/(u*v),-1,1)))
        else:
            value = (a-b) @ [.2126,.7152,.0722]
        values.append(float(value))
    return dict(samples=values,median=float(np.median(values)),
                unit='degrees' if normals else 'display code levels')


def check_lock(lock, rig, previous):
    key = lock['surface_sha256']
    need(lock['source_sha256']==rig['source_sha256'] and lock['frame']==rig['frame']
         and re.fullmatch('[0-9a-f]{64}', key) and lock['vertices']>0 and lock['triangles']>0,
         'Unbound surface record')
    need(previous is None or key==previous, 'Surface changed between light passes')
    return key


def analyse(config):
    root = config.parent
    d = json.loads(config.read_text())
    guide = d['control']
    groups = d['states']
    tol = d['anchor_tolerance_mm']
    need(note(d['revision']) and finite(tol) and tol>=0 and guide in groups and len(groups)>=2,
         'Specify the revision, tolerance, control and candidate')
    channels = set(groups[guide])
    need('normal' in channels and len(channels)>=3 and all(set(g)==channels for g in groups.values()),
         'Use matched lights and one normal pass per state')
    sites, states, used = {}, {}, set()
    base = None
    for name in [guide]+[n for n in groups if n!=guide]:
        results, surface = {}, None
        for light, spec in groups[name].items():
            current = capture(root,spec)
            rig, _, report = current
            if base is None:
                base = current
                for side in ('left','right'):
                    sites[side] = probes(report['projected_px'][side], d['sites'],
                                         d['offset'],d['radius'],side,rig['dimensions'])
            need(base[2]['mapping_sha256']==report['mapping_sha256'], 'Mapping changed')
            drift = fixed(base,current,0,tol)
            path = local(root,spec['lock'])
            surface = check_lock(json.loads(path.read_text()),rig,surface)
            result = dict(rig_sha256=report['rig_sha256'], lock_sha256=sha(path),
                          max_anchor_error_mm=drift)
            for side, samples in sites.items():
                shot = rig['shots'][side]
                need(shot['sha256'] not in used, 'Repeated profile across trials')
                used.add(shot['sha256'])
                with Image.open(local(root,spec['folder'])/shot['image']) as im:
                    result[side] = measure(np.asarray(im.convert('RGB')),samples,light=='normal')
            results[light] = result
        need(surface not in {x['surface_sha256'] for x in states.values()}, 'Repeated surface')
        states[name] = dict(surface_sha256=surface,passes=results)
    return dict(revision=d['revision'],config_sha256=sha(config),control=guide,
                probes=sites,states=states,decision='REVIEW')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    result = analyse(args.config)
    with args.output.open('x') as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
        stream.write('\n')
    print('REVIEW',len(result['states']),'states')
