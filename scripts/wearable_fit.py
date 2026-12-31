"""Separate pose registration, visible attachment offsets and section clearance.

Run with a JSON record and optional triangle archive. Coordinates in the archive
are evaluated triangle corners in millimetres, both parts in the same frame.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def require(test, reason):
    if not test:
        raise ValueError(reason)


def vector(raw, shape):
    a = np.asarray(raw, float)
    require(a.shape == shape and np.isfinite(a).all(), 'Invalid or nonfinite vector')
    return a


def offsets(points, anchor, attachment):
    """Report how much apparent error is shared with the host landmark."""
    require(anchor != attachment, 'Attachment cannot be its own anchor')
    a, b = (vector(points[k], (2, 2)) for k in (anchor, attachment))
    residual = (b[1]-a[1]) - (b[0]-a[0])
    return dict(anchor=anchor, attachment=attachment,
                host_px=(a[1]-a[0]).tolist(),
                absolute_px=(b[1]-b[0]).tolist(),
                relative_px=residual.tolist(),
                distance_px=float(np.linalg.norm(residual)))


def edges(mesh, centre, axis, zero):
    """Intersect triangles with the section plane. Reject coplanar faces."""
    a = np.asarray(mesh, float)
    require(a.ndim == 3 and a.shape[1:] == (3, 3) and len(a) and np.isfinite(a).all(),
            'Expected finite N x 3 x 3 triangle corners')
    p = a-centre
    h = p @ axis
    require(not np.any(np.max(abs(h), axis=1) < 1e-8),
            'Section coincides with a face. Move the plane and record the offset.')
    take = (h.max(axis=1) >= 0) & (h.min(axis=1) < 0)
    h, p = h[take], p[take]
    idx, j = np.nonzero((h >= 0) != (np.roll(h, -1, axis=1) >= 0))
    k = (j+1) % 3
    t = h[idx, j]/(h[idx, j]-h[idx, k])
    pts = p[idx, j]*(1-t[:, None]) + p[idx, k]*t[:, None]
    return (pts @ np.column_stack((zero, np.cross(axis, zero)))).reshape(-1, 2, 2)


def radii(lines, direction):
    """Merge shared-edge hits. Multiple distinct radii require inspection."""
    normal = np.array([-direction[1], direction[0]])
    h = lines @ normal
    sel = (h.min(axis=1) <= 1e-8) & (h.max(axis=1) >= -1e-8)
    h, lines = h[sel], lines[sel]
    delta = h[:, 0]-h[:, 1]
    keep = abs(delta) > 1e-10
    t = h[keep, 0]/delta[keep]
    q = lines[keep] @ direction
    r = q[:, 0]*(1-t)+q[:, 1]*t
    r = np.sort(r[r > 1e-7])
    if not len(r):
        return []
    return r[np.r_[True, np.diff(r) > 1e-5]].tolist()


def section(inner, outer, centre, axis, zero, count=72):
    """Outermost body versus nearest garment along rays from inside the body.

    Supply only the intended two surfaces. Folded shells may have several
    crossings. Missing and multiple hits are retained and excluded from stats.
    """
    c, n, u = (vector(v, (3,)) for v in (centre, axis, zero))
    require(np.linalg.norm(n) > 1e-9, 'Missing section axis')
    n = n/np.linalg.norm(n)
    u = u-n*(u@n)
    require(np.linalg.norm(u) > 1e-9, 'Choose a zero direction across the section')
    u /= np.linalg.norm(u)
    require(type(count) is int and 4 <= count <= 4096, 'Invalid ray count')
    inside, outside = [edges(mesh, c, n, u) for mesh in (inner, outer)]
    samples, gaps = [], []
    missing = multiple = 0
    for i in range(count):
        t = i*2*np.pi/count
        ray = np.array([np.cos(t), np.sin(t)])
        a, b = radii(inside, ray), radii(outside, ray)
        gap = None
        if not a or not b:
            missing += 1
        elif len(a) != 1 or len(b) != 1:
            multiple += 1
        else:
            gap = b[0]-a[0]
            gaps.append(gap)
        samples.append(dict(degrees=360*i/count, inner_mm=a, outer_mm=b, clearance_mm=gap))
    return dict(samples=samples, missing=missing, multiple=multiple, valid=len(gaps),
                negative=sum(g < 0 for g in gaps), minimum_mm=min(gaps, default=None),
                median_mm=float(np.median(gaps)) if gaps else None)


def evaluate(record, meshes=None):
    keys = ('body', 'pose', 'camera', 'equipment', 'revision')
    require(all(isinstance(record.get(k), str) and record[k].strip() for k in keys),
            'Identify the pose, camera and both subjects with a revision')
    report = dict(decision='REVIEW', context={k: record[k] for k in keys})
    report['offsets'] = [offsets(record['points'], a, b) for a, b in record.get('pairs', [])]
    report['sections'] = {}
    for name, spec in record.get('sections', {}).items():
        require(meshes is not None, 'Supply the mesh archive')
        report['sections'][name] = section(meshes[spec['inner']], meshes[spec['outer']],
                                           spec['centre'], spec['axis'], spec['zero'],
                                           spec.get('count', 72))
    require(report['sections'] or report['offsets'], 'No evidence supplied')
    return report


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--meshes', type=Path)
    args = parser.parse_args()
    data = json.loads(args.record.read_text(encoding='utf-8'))
    if args.meshes:
        with np.load(args.meshes, allow_pickle=False) as arrays:
            result = evaluate(data, arrays)
        result['mesh_sha256'] = digest(args.meshes)
    else:
        result = evaluate(data)
    result['record_sha256'] = digest(args.record)
    with args.output.open('x', encoding='utf-8') as f:
        json.dump(result, f, indent=2, allow_nan=False)

