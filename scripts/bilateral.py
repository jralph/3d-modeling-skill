"""Read paired silhouettes. Report framing and shape separately, without fitting either contour."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from assembly_index import local
from detail import need, sha

PAIRS = {str(n): ('left' + suffix, 'right' + suffix)
         for n, suffix in [(35, '35'), (54, '54'), (72, '72'), (90, '')]}
BANDS = {'vault': (6, 38), 'brow_orbit': (38, 59), 'midface': (59, 76), 'jaw': (76, 96)}


def outline(mask, crown, chin, flip=False):
    """Floating point pixel-centre positions. The right view is reflected only for analysis."""
    height, width = mask.shape
    need(0 <= crown < chin < height and chin-crown >= 100, 'Check crown and chin landmarks')
    if flip:
        mask = mask[:, ::-1]
    cut = mask[crown:chin+1]
    need(cut.any(axis=1).all() and not cut[:, [0,-1]].any(), 'Empty or clipped head outline')
    left = cut.argmax(axis=1)
    right = width-1-cut[:,::-1].argmax(axis=1)
    h = chin-crown
    row = np.arange(101)*h/100
    edges = np.column_stack([np.interp(row, np.arange(h+1), x) for x in (left,right)])
    origin = float(np.median(edges[20:36].mean(axis=1)))
    return dict(size=[width,height], centre=origin, crown=crown, chin=chin, height=h,
                edges_pct=((edges-origin)*100/h).round(5).tolist())


def measure(a, b):
    x, y = (np.asarray(o['edges_pct']) for o in (a,b))
    scale = [o['height']/o['size'][1] for o in (a,b)]
    result = dict(frame_fill_pct=[100*s for s in scale], relative_size_gap_pct=
                  200*abs(scale[0]-scale[1])/sum(scale), bands={})
    for name, (start,end) in BANDS.items():
        gap = abs(x[start:end]-y[start:end])
        width = abs(np.diff(x[start:end],axis=1)-np.diff(y[start:end],axis=1))
        result['bands'][name] = dict(mean_span_pct=float(width.mean()),
                                     mean_outline_pct=float(gap.mean()),
                                     p95_outline_pct=float(np.percentile(gap,95)),
                                     peak_row_pct=int(start+gap.max(axis=1).argmax()))
    return result


def extract(root, item, flip):
    image = local(root, item['image'])
    with Image.open(image) as im:
        size = im.size
        method = item.get('method','mask')
        if method == 'mask':
            matte = local(root, item['mask'])
            with Image.open(matte) as mask:
                need(size == mask.size, 'Mask and image differ in size')
                m = np.asarray(mask.convert('L')) >= 128
        else:
            need(method in ('red_minus_blue','red'), 'Use a mask or a documented colour separation')
            arr = np.asarray(im.convert('RGB'), dtype=np.int16)
            field = arr[:,:,0] - arr[:,:,2] if method == 'red_minus_blue' else arr[:,:,0]
            m = field > item['threshold']
    rec = outline(m, item['crown'], item['chin'], flip)
    rec.update(image_sha256=sha(image), reflected=flip)
    if method == 'mask':
        rec['mask_sha256'] = sha(matte)
    return rec


def run(config):
    spec = json.loads(config.read_text())
    results, samples = {}, {}
    for angle, (left, right) in PAIRS.items():
        if left not in spec and right not in spec:
            continue
        need(left in spec and right in spec, 'Both sides required at '+angle)
        for view in (left, right):
            samples[view] = extract(config.parent, spec[view], view==right)
        results[angle] = measure(samples[left], samples[right])
    need(results and set(samples) == set(spec), 'Supply named bilateral pairs')
    return dict(config=sha(config), bands=BANDS, pairs=results, samples=samples)


def check(root, record, images, hashes):
    config = local(root, record['config'])
    report = local(root, record['report'])
    data = run(config)
    need(json.loads(report.read_text()) == json.loads(json.dumps(data)), 'Stale bilateral evidence')
    need(set(data['pairs']) == set(PAIRS) == set(record['findings']), 'Inspect all four angle pairs')
    for key, item in data['samples'].items():
        need(item['image_sha256'] == sha(local(root, images[key])), 'Wrong bare head for '+key)
    for item in record['findings'].values():
        need(all(isinstance(item[k],str) and item[k].strip() for k in
                 ('camera','vault','jaw','asymmetry','decision')) and item['blockers'] == []
             and item['verdict'] == 'PASS', 'Unresolved bilateral discrepancy')
    hashes.extend([sha(config),sha(report)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    data = run(args.config)
    with args.output.open('x') as f:
        json.dump(data, f, indent=2, allow_nan=False)
        f.write('\n')
