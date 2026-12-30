"""Measure two registered views. Inputs stay untouched. Requires Pillow, NumPy and SciPy."""
import argparse
import hashlib
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_gradient_magnitude, maximum_filter


def thermal(values):
    stops = np.array([[0, 0, 0], [61, 15, 102], [181, 34, 66],
                      [255, 109, 10], [255, 230, 88], [255, 255, 255]])
    x = np.linspace(0, 1, len(stops))
    return Image.fromarray(np.stack([np.interp(values, x, c)
                                     for c in stops.T], axis=-1).astype('uint8'))


def edges(image, mask):
    strength = gaussian_gradient_magnitude(np.asarray(image.convert('L'), float), 1.5)
    return mask & (strength >= 5) & (strength == maximum_filter(strength, 3))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('reference', 'candidate', 'ref_mask', 'model_mask', 'points', 'output'):
        p.add_argument(name, type=Path)
    p.add_argument('--white', type=float, default=0.03, help='White distance in frame heights')
    p.add_argument('--finish', action='store_true', help='Also measure matched-light RGB differences')
    a = p.parse_args()
    if not 0 < a.white <= 1:
        p.error('Expected white distance in (0,1]')
    inputs = [a.reference, a.candidate, a.ref_mask, a.model_mask, a.points]
    ref, model = [Image.open(path).convert('RGB') for path in inputs[:2]]
    w, h = ref.size
    masks = [Image.open(path).convert('L') for path in inputs[2:4]]
    if any(im.size != ref.size for im in [model] + masks):
        p.error('Register inputs at equal dimensions first')
    r, m = [np.asarray(im) >= 128 for im in masks]
    if not all(mask.any() and not mask.all() for mask in (r, m)):
        p.error('Expected white subject and black background in each mask')
    points = json.loads(a.points.read_text('utf8'))
    if not isinstance(points, dict) or not points:
        p.error('Provide corresponding named landmark pairs')
    measurements = {}
    for name, pair in points.items():
        xy = np.asarray(pair, dtype=float)
        if xy.shape != (2, 2) or not ((xy >= 0) & (xy < [w, h])).all():
            p.error('Expected two in-frame [x,y] positions for ' + name)
        delta = xy[1] - xy[0]
        measurements[name] = dict(points=pair, delta_px=delta.tolist(),
                                  distance_px=float(np.linalg.norm(delta)))
    a.output.mkdir(parents=True, exist_ok=False)
    pair = Image.new('RGB', (w * 2, h))
    pair.paste(ref)
    pair.paste(model, (w, 0))
    pair.save(a.output / 'pair.png')
    Image.blend(ref, model, 0.5).save(a.output / 'overlay.png')
    mismatch = np.zeros((h, w, 3), 'uint8')
    mismatch[r & ~m] = (255, 120, 0)
    mismatch[m & ~r] = (0, 200, 255)
    Image.fromarray(mismatch).save(a.output / 'silhouette.png')
    # Distance outside the opposite mask, plus displaced internal edge peaks.
    deviation = np.maximum(r * distance_transform_edt(~m), m * distance_transform_edt(~r))
    e, f = edges(ref, r), edges(model, m)
    if e.any() and f.any():
        offsets = np.maximum(e * distance_transform_edt(~f), f * distance_transform_edt(~e))
        deviation = np.maximum(deviation, maximum_filter(offsets, 3))
    thermal(deviation / (a.white * h)).save(a.output / 'heat.png')
    if a.finish:
        rgb = np.abs(np.asarray(ref, float) - np.asarray(model, float))
        thermal(rgb.mean(axis=2) * (r & m) / 255).save(a.output / 'finish.png')
    report = dict(landmarks=measurements, size=[w, h], white_px=a.white * h,
                  internal_edges=bool(e.any() and f.any()), finish=a.finish,
                  paths=[os.path.relpath(path, a.output) for path in inputs],
                  inputs=[hashlib.sha256(path.read_bytes()).hexdigest() for path in inputs])
    (a.output / 'measurements.json').write_text(json.dumps(report, indent=2), encoding='utf8')


if __name__ == '__main__':
    main()
