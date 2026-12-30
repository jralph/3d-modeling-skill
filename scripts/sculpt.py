"""Local sculpt brushes in mesh-space millimetres, also usable in headless Blender."""
import heapq
import hashlib

import numpy as np


def fingerprint(array):
    return hashlib.sha256(np.ascontiguousarray(array).tobytes()).hexdigest()


class Surface:
    """Brushes stay on connected triangles within the painted region."""

    def __init__(self, vertices, triangles):
        self.p = p = np.array(vertices, dtype=float, copy=True)
        raw = np.asarray(triangles)
        if p.ndim != 2 or p.shape[1] != 3 or not np.isfinite(p).all():
            raise ValueError('Expected finite N x 3 positions in mm')
        if (raw.ndim != 2 or raw.shape[1] != 3 or not raw.size
                or raw.dtype.kind not in 'iu' or raw.min() < 0 or raw.max() >= len(p)):
            raise ValueError('Invalid triangle indices')
        self.f = f = raw.astype(np.int64)
        self.links = [set() for _ in p]
        self.incident = [[] for _ in p]
        for i, (a, b, c) in enumerate(f.tolist()):
            for v, x, y in ((a, b, c), (b, a, c), (c, b, a)):
                self.links[v].update((x, y))
                self.incident[v].append(i)
        self.log = []
        self.topology = fingerprint(f)

    def _patch(self, seed, radius, mask):
        distance = {seed: 0.}
        todo = [(0., seed)]
        while todo:
            d, v = heapq.heappop(todo)
            if d != distance[v]:
                continue
            for j in self.links[v]:
                if not mask[j]:
                    continue
                vj = self.p[v] - self.p[j]
                s = d + float(vj @ vj) ** .5
                if s < distance.get(j, radius):
                    distance[j] = s
                    heapq.heappush(todo, (s, j))
        ids = np.array(list(distance))
        t = 1 - np.array(list(distance.values())) / radius
        return ids, (t*t*(3-2*t)*mask[ids])[:, None]

    def stroke(self, mode, seed, radius, strength, mask, region, direction=None):
        """Use a unitless fraction for flatten, pinch and smooth. Otherwise use mm."""
        mask = np.asarray(mask, dtype=float)
        if (mask.shape != (len(self.p),) or not np.isfinite(mask).all()
                or mask.min() < 0 or mask.max() > 1 or not str(region).strip()
                or not isinstance(seed, (int, np.integer)) or not 0 <= seed < len(mask)
                or not mask[seed] or not np.isfinite([radius, strength]).all() or radius <= 0):
            raise ValueError('Check anchor, mask and physical brush dimensions')
        ids, w = self._patch(seed, radius, mask)
        if len(ids) < 4:
            raise ValueError('Insufficient support for this brush')
        faces = self.f[np.unique([j for i in ids for j in self.incident[i]])]
        p = self.p
        def areas():
            a, b, c = p[faces].transpose(1, 0, 2)
            return np.cross(b-a, c-a)
        old = areas()
        n = np.zeros_like(p)
        for v in faces.T:
            np.add.at(n, v, old)
        n = n[ids]
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        axis = n[0].copy() if direction is None else np.array(direction, dtype=float)
        if axis.shape != (3,) or not np.isfinite(axis).all() or np.linalg.norm(axis) < 1e-9:
            raise ValueError('Bad brush direction')
        axis /= np.linalg.norm(axis)
        if mode in ('flatten', 'pinch', 'smooth') and not 0 < strength <= 1:
            raise ValueError('Expected strength in (0, 1]')
        x = p[ids]
        towards = p[seed] - x
        if mode == 'grab':
            delta = axis
        elif mode == 'inflate':
            delta = n
        elif mode == 'flatten':
            delta = (towards @ axis)[:, None] * axis
        elif mode == 'pinch':
            delta = towards - (towards * n).sum(1)[:, None] * n
        elif mode == 'smooth':
            delta = np.array([p[list(self.links[i])].mean(0) for i in ids]) - x
        else:
            raise ValueError('Unknown brush')
        before = fingerprint(p)
        p[ids] += delta * w * strength
        new = areas()
        change = np.linalg.norm(p[ids] - x, axis=1)
        if (not np.isfinite(new).all() or change.max() < 1e-9
                or np.any((old * new).sum(1) <= .05 * (old * old).sum(1))):
            p[ids] = x
            raise ValueError('Ineffective stroke or local fold, rolled back')
        self.log.append(dict(region=region, mode=mode, vertex=int(seed), radius_mm=radius,
                             strength=strength, axis=axis.tolist(), falloff='smoothstep',
                             moved=int((change > 1e-9).sum()), peak_mm=float(change.max()),
                             mask=fingerprint(mask), topology=self.topology,
                             before=before, after=fingerprint(p)))
        return self.log[-1]

    def relax_displacement(self, checkpoint, iterations, region):
        """Diffuse the stroke offsets on the touched mesh, keeping the source detail."""
        start = np.asarray(checkpoint, dtype=float)
        if (start.shape != self.p.shape or not np.isfinite(start).all()
                or type(iterations) is not int or iterations < 1 or not str(region).strip()):
            raise ValueError('Check checkpoint, iteration count and region')
        offset = self.p - start
        active = np.flatnonzero(np.any(offset != 0, axis=1))
        if not active.size:
            raise ValueError('No brush edits to relax')
        # Pinned neighbours contribute zero. Disjoint shells never mix.
        faces = self.f[np.unique([j for i in active for j in self.incident[i]])]
        if not faces.size:
            raise ValueError('Unconnected brush edits')
        i, j = faces.ravel(), np.roll(faces, -1, axis=1).ravel()
        src, dst = np.r_[i, j], np.r_[j, i]
        counts = np.bincount(src, minlength=len(start))[active]
        if counts.min() == 0:
            raise ValueError('Unconnected brush edits')
        for _ in range(iterations):
            for axis in offset.T:
                sums = np.bincount(src, axis[dst], minlength=len(start))
                axis[active] = .5 * (axis[active] + sums[active] / counts)
        end = start + offset
        def areas(points):
            a, b, c = points[faces].transpose(1, 0, 2)
            return np.cross(b-a, c-a)
        old, new = areas(start), areas(end)
        if (not np.isfinite(new).all() or
                np.any((old * new).sum(1) <= .05 * (old * old).sum(1))):
            raise ValueError('Relaxation would fold the surface')
        change = np.linalg.norm(end - self.p, axis=1)
        self.log.append(dict(region=region, mode='relax_displacement', iterations=iterations,
                             moved=int((change > 1e-9).sum()), peak_mm=float(change.max()),
                             checkpoint=fingerprint(start), topology=self.topology,
                             before=fingerprint(self.p), after=fingerprint(end)))
        self.p[:] = end
        return self.log[-1]
