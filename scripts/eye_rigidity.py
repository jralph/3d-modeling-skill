"""Measure residual deformation after a proper rigid fit, independently per eye."""
import argparse
import json
from pathlib import Path

import numpy as np

from detail import need, sha

RMS_MM = 0.05
PEAK_MM = 0.15


def sample(*parts):
    """Sample evaluated Blender objects, in a stable order, in world millimetres."""
    import bpy
    need(parts, 'Supply a globe and its rigid attachments')
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    scale = bpy.context.scene.unit_settings.scale_length * 1000
    rows = []
    for part in parts:
        obj = part.evaluated_get(graph)
        xyz = np.empty(len(obj.data.vertices) * 3, dtype=np.float32)
        obj.data.vertices.foreach_get('co', xyz)
        mat = np.asarray(obj.matrix_world, dtype=float)
        rows.append((xyz.reshape(-1, 3) @ mat[:3, :3].T + mat[:3, 3]) * scale)
    return np.concatenate(rows)


def residual(source, target):
    """Fit translation and rotation only. Keep reflections and scale in the error."""
    a = source - source.mean(0)
    b = target - target.mean(0)
    u, _, vt = np.linalg.svd(a.T @ b)
    if np.linalg.det(u @ vt) < 0:
        u[:, -1] *= -1
    errors = np.linalg.norm(a @ (u @ vt) - b, axis=1)
    rms = float(np.sqrt(np.mean(errors ** 2)))
    peak = float(errors.max())
    return dict(rms_mm=round(rms, 7), peak_mm=round(peak, 7),
                within_limits=rms <= RMS_MM and peak <= PEAK_MM)


def analyse(path, revision, capture):
    report = dict(version=1, revision=revision, capture=capture, samples_sha256=sha(path),
                  rms_limit_mm=RMS_MM, peak_limit_mm=PEAK_MM, eyes={}, verdict='PASS')
    with np.load(path, allow_pickle=False) as bundle:
        names = bundle['states'].tolist()
        need(isinstance(names, list) and names[:2] == ['source', 'fitted']
             and all(isinstance(n, str) and n.strip() for n in names)
             and len(set(names)) == len(names), 'Expected unique states starting with source and fitted')
        report['states'] = names
        for side in ('left', 'right'):
            raw = bundle[side]
            need(raw.dtype.kind in 'fi' and raw.ndim == 3 and raw.shape[0] == len(names)
                 and raw.shape[1] >= 12 and raw.shape[2] == 3 and np.isfinite(raw).all(),
                 'Expected finite corresponding world XYZ samples for '+side)
            xyz = raw.astype(float)
            # Reject points, lines, flat patches, metre values and collapsed states.
            spread = np.linalg.svd(xyz - xyz.mean(1, keepdims=True), compute_uv=False)
            need((spread[:, -1] / np.sqrt(xyz.shape[1]) > 0.25).all(),
                 'Check globe coverage and millimetre units on '+side)
            centres = xyz.mean(1)
            if side == 'left':
                left = centres
            else:
                need((np.linalg.norm(left - centres, axis=1) > 1).all(), 'Duplicated or coincident eyes')
            tests = {state: residual(xyz[0], points) for state, points in zip(names[1:], xyz[1:])}
            report['eyes'][side] = dict(vertices=xyz.shape[1], checks=tests)
            if not all(test['within_limits'] for test in tests.values()):
                report['verdict'] = 'REJECT'
    return report


def verify(root, record, revision, hashes):
    evidence = record.get('eye_rigidity', {})
    if evidence.get('mode') == 'alternate':
        need(all(evidence[key].strip() for key in ('design', 'equivalent_test', 'reviewer'))
             and evidence['revision'] == revision and evidence['capture'] == record['capture']
             and evidence['verdict'] == 'PASS', 'Unresolved alternate eye anatomy')
        hashes.append(sha(root / evidence['evidence']))
        return
    need(evidence.get('mode') == 'rigid', 'Missing grey eye rigidity evidence')
    path, report = (root / evidence[key] for key in ('samples', 'report'))
    result = analyse(path, revision, record['capture'])
    need(result['verdict'] == 'PASS', 'Globe or attached iris deformed')
    need(json.loads(report.read_text()) == result, 'Stale eye rigidity report')
    hashes.extend([result['samples_sha256'], sha(report)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('samples', type=Path)
    parser.add_argument('report', type=Path)
    parser.add_argument('--revision', required=True)
    parser.add_argument('--capture', type=Path, required=True, help='Grey bare front PNG')
    args = parser.parse_args()
    result = analyse(args.samples, args.revision, sha(args.capture))
    args.report.write_text(json.dumps(result, indent=2) + '\n')
    if result['verdict'] != 'PASS':
        parser.error('REJECT: inspect the failed eye states in the report')


if __name__ == '__main__':
    main()
