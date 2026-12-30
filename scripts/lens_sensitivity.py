"""Measure perspective sensitivity of fixed posture anchors without fitting the art."""
import argparse
import json
from pathlib import Path
import numpy as np

from cameras import HORIZONTAL
from detail import need, sha
from reference_views import camera, project


def study(source, fovs):
    rig = json.loads(source.read_text())
    size,height = rig['dimensions']
    need(rig['projection']=='ORTHO' and size==height and size>0 and
         set(HORIZONTAL)<=set(rig['shots']), 'Expected square orthographic posture guide')
    p = rig['posture']
    anchors = p['points_mm']
    labels = list(anchors)
    scale = p['mm_per_unit']
    need(scale>0 and all(k in anchors for k in ('eye_l','eye_r','crown','chin')),
         'Supply labelled millimetre anchors')
    xyz = np.array(list(anchors.values()),float)/scale-rig['pivot']
    span = rig['scale']
    results = {}
    for key,yaw in HORIZONTAL.items():
        R = camera(yaw,span,0)
        stored = np.array(rig['shots'][key]['matrix'])
        need(stored.shape==(4,4) and np.allclose(R[:3,:3],stored[:3,:3],atol=2e-6,rtol=0)
             and np.allclose(stored[:3,3]-rig['pivot'],R[:3,2]*rig['distance'],
                             atol=2e-6,rtol=0),'Camera differs from level guide')
        base = project(xyz,R,span,0,size)[:,:2]
        results[key] = []
        for angle in [0]+list(fovs):
            loc = project(xyz,camera(yaw,span,angle),span,angle,size)[:,:2]
            def gap(a,b,k):
                return float(abs(loc[labels.index(a),k]-loc[labels.index(b),k]))
            drifts = dict(zip(labels,np.linalg.norm(loc-base,axis=1).tolist()))
            results[key].append(dict(fov_deg=angle,eye_span_px=gap('eye_l','eye_r',0),
                        height_px=gap('chin','crown',1),shift_px=drifts))
    return dict(decision='REVIEW',guide_sha256=sha(source),size=size,span=span,views=results)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('guide',type=Path)
    p.add_argument('report',type=Path)
    p.add_argument('--fov',nargs='+',type=float,default=[5,20])
    a = p.parse_args()
    result = study(a.guide,a.fov)
    with a.report.open('x') as f:
        json.dump(result,f,indent=2,allow_nan=False)
