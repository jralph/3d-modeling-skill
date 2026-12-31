"""Test a requested per-side empty border on an exported unit-tile atlas."""
from pathlib import Path
import argparse
import json

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from detail import need, sha


def charts(xyz, uv):
    """Join faces that share a complete world and UV edge, including split normals."""
    key = np.concatenate((xyz, uv), axis=2).reshape(-1, xyz.shape[2]+uv.shape[2])
    _, ref = np.unique(key, axis=0, return_inverse=True)
    ref = ref.reshape(-1, 3)
    e = np.stack((ref, np.roll(ref, -1, axis=1)), axis=2).reshape(-1, 2)
    e.sort(axis=1)
    order = np.lexsort(e.T)
    same = np.all(e[order[1:]] == e[order[:-1]], axis=1)
    i = order[:-1][same] // 3
    j = order[1:][same] // 3
    graph = coo_matrix((np.ones(len(i)), (i, j)), shape=(len(uv), len(uv)))
    count, labels = connected_components(graph, directed=False)
    return count, labels


def distance(p, a, b):
    v = b-a
    vv = (v*v).sum(axis=1)
    t = ((p-a)*v).sum(axis=1)/np.maximum(vv, 1.e-30)
    return np.linalg.norm(p-a-v*np.clip(t, 0, 1)[:, None], axis=1)


def measure(xyz, uv, size, pad):
    """Compute close chart pairs. Run the area/overlap test independently first."""
    xyz, uv = np.asarray(xyz, float), np.asarray(uv, float)
    need(uv.ndim == 3 and uv.shape[1:] == (3, 2) and len(uv) and xyz.shape == (len(uv), 3, 3),
         'Expected triangle corner arrays')
    need(len(size) == 2 and all(type(i) is int and i > 0 for i in size), 'Bad resolution')
    need(np.isfinite(xyz).all() and np.isfinite(uv).all(), 'Non-finite data')
    need(np.isfinite(pad) and pad > 0, 'Per-side border must be positive')
    count, labels = charts(xyz, uv)
    q = uv*size
    lo = np.full((count, 2), np.inf)
    hi = -lo.copy()
    np.minimum.at(lo, labels, q.min(axis=1))
    np.maximum.at(hi, labels, q.max(axis=1))
    edge = np.minimum(lo, np.asarray(size)-hi).min(axis=1)
    small = np.where(edge < pad-1.e-6)[0]
    limit = 2*pad-1.e-6
    bad = []
    n = 0
    # On a non-overlapping atlas the minimum occurs between a vertex and an edge.
    # Narrow phase only examines rectangles within the requested margin.
    by_id = np.split(np.argsort(labels), np.cumsum(np.bincount(labels))[:-1])
    for i in range(count):
        near = (lo[:i] < hi[i]+limit).all(1) & (hi[:i] > lo[i]-limit).all(1)
        for j in np.flatnonzero(near):
            gap = float('inf')
            for a,b in ((i,j),(j,i)):
                v = q[by_id[a]].reshape(-1,2)
                w = q[by_id[b]]
                for f in range(0, len(v), 128):
                    pts = v[f:f+128]
                    for g in range(0, len(w), 128):
                        t = w[g:g+128]
                        x = t.reshape(-1,2)
                        y = np.roll(t, -1, axis=1).reshape(-1,2)
                        dist = distance(np.repeat(pts,len(x),axis=0),
                                        np.tile(x,(len(pts),1)), np.tile(y,(len(pts),1)))
                        gap = min(gap, float(dist.min()))
            if gap < limit:
                n += 1
                if len(bad) < 20:
                    bad.append(dict(faces=[int(by_id[i][0]),int(by_id[j][0])], gap_px=gap))
    return dict(decision='REVIEW', islands=int(count), per_side_px=pad, size=list(size),
                tile_min_px=float(edge.min()), short_boundary_islands=len(small),
                close_island_pairs=n, examples=bad)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mesh', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--size', nargs=2, type=int, required=True)
    p.add_argument('--pad', type=float, required=True)
    a = p.parse_args()
    with np.load(a.mesh, allow_pickle=False) as f:
        result = measure(f['xyz'], f['uv'], a.size, a.pad)
    result['mesh_sha256'] = sha(a.mesh)
    with a.output.open('x', encoding='utf8') as out:
        json.dump(result, out, indent=2, allow_nan=False)
    print('REVIEW', result['islands'], 'islands,', result['close_island_pairs'], 'close pairs')
