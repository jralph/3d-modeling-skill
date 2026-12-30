"""Fit a disposable head guide with axis-specific landmarks and rigid orbital regions.

Pass millimetre positions, indices of triangles and the controls described in
references/calibrated-guides.md. The solver never reads the production mesh.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist

from detail import need, sha


def ease(x):
    t = np.clip(x, 0, 1)
    return t*t*(3-2*t)


def fit(vertices, triangles, controls):
    x = np.asarray(vertices, dtype=float)
    tri = np.asarray(triangles)
    need(x.ndim == 2 and x.shape[1] == 3 and np.isfinite(x).all(), 'Check vertices')
    need(tri.ndim == 2 and tri.shape[1] == 3 and len(tri) and tri.dtype.kind in 'iu'
         and tri.min() >= 0 and tri.max() < len(x), 'Invalid triangle indices')
    need(controls['units'] == 'millimetres', 'Use one millimetre coordinate frame')
    anchors = controls['anchors']
    n = len(anchors)
    centres = np.asarray([a['source'] for a in anchors], dtype=float)
    target = np.asarray([a['target'] for a in anchors], dtype=float)
    radii = np.asarray([a['radius'] for a in anchors], dtype=float)
    need(n and centres.shape == target.shape == (n, 3) and np.isfinite(centres).all()
         and np.isfinite(target).any(axis=1).all() and not np.isinf(target).any()
         and radii.shape == (n,) and np.isfinite(radii).all() and radii.min() > 0,
         'Each control needs a position, supported target axes and positive radius')
    fade, full = controls['neck_fade_z']
    inner, outer = controls['orbit_radii']
    ridge = controls['regularisation']
    need(np.isfinite([fade, full, inner, outer, ridge]).all()
         and fade < full and 0 < inner < outer and ridge > 0, 'Check falloff and regularisation')
    eyes = []
    for eye in controls['eyes'].values():
        c, d = (np.asarray(eye[k], dtype=float) for k in ('centre', 'translation'))
        need(c.shape == d.shape == (3,) and np.isfinite([c,d]).all() and c[2]-inner >= full,
             'Rigid orbit must be above the neck falloff')
        need(all(np.linalg.norm(c-prev) >= inner+outer for prev,_ in eyes),
             'Overlapping rigid eye constraints')
        eyes.append((c,d))

    def kernel(points):
        return np.exp(-.5*cdist(points, centres, 'sqeuclidean') / radii[None,:]**2)

    weights = np.zeros_like(centres)
    K = kernel(centres)
    for j in range(3):
        active = np.isfinite(target[:,j])
        if active.any():
            mat = K[active][:,active]
            weights[active,j] = np.linalg.solve(mat+ridge*np.eye(len(mat)),
                                                (target-centres)[active,j])

    def displacement(points):
        delta = kernel(points) @ weights
        for centre, motion in eyes:
            distance = np.linalg.norm(points-centre, axis=1)
            t = ease((distance-inner)/(outer-inner))[:,None]
            delta = delta*t + motion*(1-t)
        return delta*ease((points[:,2]-fade)/(full-fade))[:,None]

    chunks = max(1, int(np.ceil(len(x)*n/600000)))
    delta = np.vstack([displacement(part) for part in np.array_split(x, chunks)])
    y = x+delta
    need(np.isfinite(y).all(), 'Non-finite guide')

    def normals(points):
        a,b,c = points[tri].transpose(1,0,2)
        vec = np.cross(b-a,c-a)
        area = np.linalg.norm(vec,axis=1)
        need(area.min() > 1e-9, 'Degenerate triangle')
        return vec/area[:,None], area

    u, before = normals(x)
    v, after = normals(y)
    dots = (u*v).sum(1)
    ratio = after/before
    need(dots.min() > 0, 'A triangle normal turned through at least 90 degrees')
    lo, hi = controls['area_limits']
    need(np.isfinite([lo,hi]).all() and 0 < lo <= ratio.min() <= ratio.max() <= hi,
         'Local area change outside declared limits')
    errors = np.abs(centres+displacement(centres)-target)
    return y, dict(triangles=len(tri), normal_dot_min=float(dots.min()),
                   area_ratio_min=float(ratio.min()), area_ratio_max=float(ratio.max()),
                   max_delta_mm=float(np.linalg.norm(delta,axis=1).max()),
                   anchor_error_mm=np.nanmax(errors, axis=1).tolist())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mesh', type=Path)
    parser.add_argument('controls', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with np.load(args.mesh, allow_pickle=False) as mesh:
        positions, stats = fit(mesh['x'], mesh['t'], json.loads(args.controls.read_text()))
    stats.update(mesh=sha(args.mesh), controls=sha(args.controls))
    args.output.mkdir()
    np.save(args.output/'guide.npy', positions)
    (args.output/'fit.json').write_text(json.dumps(stats, indent=2, allow_nan=False)+'\n')
