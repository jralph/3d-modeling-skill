"""Estimate orthographic camera yaw from reliable anchors, leaving other landmarks out."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

from detail import need


def project(xyz, pose):
    """World +Z up, zero yaw looking from -Y. Output is right/down in pixels."""
    yaw, pitch, roll = np.deg2rad(pose[:3])
    x, y, z = xyz.T
    u = np.cos(yaw)*x + np.sin(yaw)*y
    depth = np.sin(yaw)*x - np.cos(yaw)*y
    v = -np.cos(pitch)*z + np.sin(pitch)*depth
    r, s = np.cos(roll), np.sin(roll)
    return np.column_stack((r*u-s*v, s*u+r*v))*pose[3] + pose[4:]


def fit(record):
    names = list(record['points'])
    data = np.array(list(record['points'].values()), dtype=float)
    need(data.shape == (len(names), 5) and np.isfinite(data).all(), 'Expected [X,Y,Z,u,v] for each landmark')
    held = record['held_out']
    need(isinstance(held, list) and held and set(held) < set(names), 'Reserve independent landmarks')
    active = np.array([i for i, k in enumerate(names) if k not in held])
    xyz, uv = data[:, :3], data[:, 3:]
    start = np.array(record['nominal'], dtype=float)
    span = np.array(record['bounds'], dtype=float)
    need(start.shape == span.shape == (6,) and np.isfinite(start).all() and np.isfinite(span).all()
         and (span > 0).all() and start[3] > span[3] and span[0] <= 90, 'Check pose and search bounds')
    need(len(active) >= 6, 'Supply six or more fitting landmarks')

    def solve(ids):
        p = xyz[ids]
        need(np.linalg.matrix_rank(p-p.mean(0)) == 3, 'Insufficient landmark depth')
        def objective(pose):
            return (project(p, pose)-uv[ids]).ravel()
        result = least_squares(objective, start, bounds=(start-span, start+span),
                               loss='soft_l1', f_scale=3., x_scale='jac')
        need(result.success, 'Camera estimate did not converge')
        return result.x

    best = solve(active)
    sensitivity = [solve(np.delete(active, j))[0] for j in range(len(active))]
    def errors(pose):
        return dict(zip(names, np.linalg.norm(project(xyz, pose)-uv, axis=1).tolist()))
    return dict(pose=best.tolist(), held_out=held, nominal_px=errors(start), fitted_px=errors(best),
                yaw_without_one=[min(sensitivity), max(sensitivity)],
                near_bounds=np.flatnonzero(np.abs((best-start)/span) > .98).tolist())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('anchors', type=Path)
    parser.add_argument('result', type=Path)
    args = parser.parse_args()
    result = {k: fit(v) for k, v in json.loads(args.anchors.read_text()).items()}
    with args.result.open('x') as dest:
        json.dump(result, dest, indent=2, allow_nan=False)
