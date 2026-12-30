"""Report framing and illumination sensitivity in one fixed camera."""
import argparse
import json
from pathlib import Path

import numpy as np


def assess(xy, sigma, visible, width, limit):
    """Use original image coordinates. Every trial must address the same IDs."""
    p, s, v = map(np.asarray, (xy, sigma, visible))
    if (p.ndim != 3 or p.shape[0] < 2 or not p.shape[1] or p.shape[2] != 2
            or s.shape != p.shape[:2] or v.shape != s.shape or v.dtype.kind != 'b'
            or not np.isfinite([width, limit]).all() or width <= 0 or not 0 < limit < 1
            or not np.isfinite(p).all() or not np.isfinite(s).all() or np.any(s < 0)):
        raise ValueError('Expected matching finite trials, sigma, visibility, width and tolerance')
    p = p.astype(float)
    centre = np.median(p, axis=0)
    spread = np.linalg.norm(p - centre, axis=2).max(axis=0)
    uncertainty = s.max(axis=0)
    risk = np.maximum(uncertainty, spread)/width
    use = v.all(axis=0) & (risk <= limit)
    return dict(width_px=width, limit_fraction=limit, trials=len(p),
                median_xy=centre.tolist(), max_spread_px=spread.tolist(),
                max_sigma_px=uncertainty.tolist(), visible=v.all(axis=0).tolist(),
                risk_fraction=risk.tolist(), eligible=use.tolist(),
                eligible_count=int(use.sum()), point_count=len(use))


def write_map(result, image_size, path):
    """Draw a transparent SVG. Use the same-sized capture underneath."""
    w, h = image_size
    if min(w, h) <= 0:
        raise ValueError('Expected positive image dimensions')
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {int(w)} {int(h)}">']
    for i, ((x, y), ok, visible) in enumerate(zip(result['median_xy'], result['eligible'], result['visible'])):
        colour = '#54efe9' if ok else '#ffbc4b' if visible else '#c48dff'
        out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.3" fill="{colour}"><title>{i}</title></circle>')
    path.write_text('\n'.join(out + ['</svg>']), encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trials', type=Path)
    parser.add_argument('report', type=Path)
    parser.add_argument('--limit', type=float, required=True, help='fraction of fixed ROI width')
    args = parser.parse_args()
    with np.load(args.trials, allow_pickle=False) as d:
        result = assess(d['xy'], d['sigma'], d['visible'], float(d['width']), args.limit)
        write_map(result, d['image_size'], args.report.with_suffix('.svg'))
    args.report.write_text(json.dumps(result, indent=2), encoding='utf8')
