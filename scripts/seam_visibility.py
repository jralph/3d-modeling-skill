"""Check lines of sight through a closed-looking fold on a static mesh in millimetres."""
import argparse
import json
from pathlib import Path

import numpy as np

from detail import need, sha

EPSILON_MM = 1e-7


def segments(triangles, x, near, far):
    """Intersect straddling triangles with X=x, then clip the resulting segments in Y."""
    if not len(triangles):
        return np.empty((0, 2, 2))
    i = triangles[:, :, 0].argsort(axis=1)
    low, mid, high = triangles[np.arange(len(i))[:, None], i].transpose(1, 0, 2)
    need(np.all(high[:, 0] > low[:, 0]), 'Coplanar face at X=%g. Offset this cut slightly.' % x)

    def point(a, b):
        t = (x - a[:, 0]) / (b[:, 0] - a[:, 0])
        return a[:, 1:] + t[:, None] * (b[:, 1:] - a[:, 1:])

    # At a shared edge use its full extent, even when two X values coincide.
    use_low = ((x < mid[:, 0]) | (mid[:, 0] == high[:, 0]))[:, None]
    a = point(low, high)
    b = point(np.where(use_low, low, mid), np.where(use_low, mid, high))
    inside = (np.minimum(a[:, 0], b[:, 0]) <= far) & (np.maximum(a[:, 0], b[:, 0]) >= near)
    a, b = a[inside], b[inside]
    dy, dz = (b - a).T
    slope = np.divide(dz, dy, out=np.zeros_like(dy), where=dy != 0)
    for p in (a, b):
        depth = p[:, 0].clip(near, far)
        p[:, 1] += (depth - p[:, 0]) * slope
        p[:, 0] = depth
    return np.stack([a, b], axis=1)


def openings(edges, pivot, pitch, band):
    """Project onto Z at the pivot, merge all opaque intervals and return their complement."""
    projected = edges[:, :, 1] - (edges[:, :, 0] - pivot) * np.tan(np.radians(pitch))
    axis = np.sort(projected, axis=1)
    lower, upper = band
    axis = axis[(axis[:, 1] >= lower) & (axis[:, 0] <= upper)]
    if not len(axis):
        return 'UNFRAMED', []
    axis = axis[axis[:, 0].argsort()]
    end = np.maximum.accumulate(axis[:, 1])
    if axis[0, 0] > lower + EPSILON_MM or end[-1] < upper - EPSILON_MM:
        return 'UNFRAMED', []
    gaps = [[float(a), float(b)] for a, b in zip(end[:-1], axis[1:, 0]) if b - a > EPSILON_MM]
    return 'OPEN' if gaps else 'BLOCKED', gaps


def numbers(values, label):
    need(isinstance(values, list) and len(values) > 0 and
         all(type(v) in (int, float) and np.isfinite(float(v)) for v in values),
         'Expected finite numbers for ' + label)
    return list(map(float, values))


def assess(xyz, tri, spec):
    need(xyz.ndim == 2 and xyz.shape[1] == 3 and xyz.dtype.kind in 'fiu'
         and np.isfinite(xyz).all(), 'Supply finite XYZ in millimetres')
    need(tri.ndim == 2 and tri.shape[1] == 3 and len(tri) and tri.dtype.kind in 'iu'
         and tri.min() >= 0 and tri.max() < len(xyz), 'Invalid zero-based triangle indices')
    need(isinstance(spec, dict) and set(spec) == {'x_mm', 'depth_mm', 'pivot_y_mm', 'band_z_mm', 'pitch_deg'},
         'Expected x_mm, depth_mm, pivot_y_mm, band_z_mm and pitch_deg')
    cuts = numbers(spec['x_mm'], 'x_mm')
    angles = numbers(spec['pitch_deg'], 'pitch_deg')
    band = numbers(spec['band_z_mm'], 'band_z_mm')
    depth = numbers(spec['depth_mm'], 'depth_mm')
    pivot = numbers([spec['pivot_y_mm']], 'pivot_y_mm')[0]
    need(len(cuts) == len(set(cuts)) and len(angles) == len(set(angles)), 'Duplicate cut or pitch')
    need(all(abs(a) < 90 for a in angles), 'Pitch must be strictly between -90 and 90 degrees')
    need(len(band) == len(depth) == 2 and band[0] < band[1] and
         depth[0] < depth[1] and depth[0] <= pivot <= depth[1], 'Check band, depth and pivot')
    mesh = xyz.astype(float, copy=False)[tri]
    lo, hi = mesh.min(axis=1), mesh.max(axis=1)
    keep = (lo[:, 1] <= depth[1]) & (hi[:, 1] >= depth[0]) & (hi[:, 0] >= min(cuts)) & (lo[:, 0] <= max(cuts))
    mesh, lo, hi = mesh[keep], lo[keep, 0], hi[keep, 0]
    rows = [dict(pitch_deg=a, blocked=0, open=0, unframed=0, widest_mm=None, cuts=[]) for a in angles]
    for x in cuts:
        edges = segments(mesh[(lo <= x) & (hi >= x)], x, *depth)
        for row in rows:
            status, gaps = openings(edges, pivot, row['pitch_deg'], band)
            row[status.lower()] += 1
            if status != 'UNFRAMED':
                width = max((b-a for a, b in gaps), default=0.0)
                row['widest_mm'] = max(width, row['widest_mm'] or 0.0)
            row['cuts'].append(dict(x_mm=x, status=status, gaps_z_mm=gaps))
    return rows


def study(mesh, config):
    spec = json.loads(config.read_text(encoding='utf-8'))
    with np.load(mesh, allow_pickle=False) as sample:
        rows = assess(sample['xyz'], sample['tri'], spec)
    return dict(schema=1, decision='REVIEW', mesh_sha256=sha(mesh), config_sha256=sha(config),
                probe=spec, epsilon_mm=EPSILON_MM, results=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('mesh', 'config', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    report = study(args.mesh, args.config)
    with args.output.open('x', encoding='utf-8') as stream:
        json.dump(report, stream, allow_nan=False, indent=2)
    for row in report['results']:
        print({k: v for k, v in row.items() if k != 'cuts'})
