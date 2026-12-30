"""Surface diagnostics for the grey review. Python 3.9+, Pillow, NumPy, SciPy."""
import argparse
from correspondence import compare as correspondence
import hashlib
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

SOURCES = ('reference', 'grey', 'smooth', 'matcap', 'normals')
MAPS = ('vertical', 'horizontal', 'straight', 'grid', 'repetition')
VERSION = 1


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def emit(folder, inputs, outputs, **stats):
    manifest = dict(version=VERSION, paths={k: os.path.relpath(p, folder) for k, p in inputs.items()},
                    inputs={k: sha(p) for k, p in inputs.items()},
                    outputs={name: sha(folder / name) for name in outputs}, **stats)
    (folder / 'surface.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')


def thermal(values):
    colours = np.array([[4, 7, 15], [70, 18, 102], [180, 32, 70],
                        [250, 97, 14], [255, 221, 66], [255, 255, 248]])
    palette = np.stack([np.interp(np.linspace(0, 5, 256), np.arange(6), c)
                        for c in colours.T], axis=-1).astype('uint8')
    return palette[np.clip(values * 255, 0, 255).astype('uint8')]


def runs(a, valid, scale):
    # Signed high-pass steps sustained along columns. Smooth ramps cancel.
    d = np.gradient(a, axis=1)
    hp = d - nd.gaussian_filter1d(d, 2.1 * scale, axis=1)
    magnitude = np.linalg.norm(hp, axis=2)
    signed = hp / (magnitude[..., None] + 1.65)
    signed[~valid] = 0
    score = np.zeros_like(magnitude)
    for length in (17, 33, 57):
        avg = nd.uniform_filter1d(signed, round(length * scale), axis=0, mode='constant')
        score = np.maximum(score, np.linalg.norm(avg, axis=2) * (length / 33) ** .35)
    score *= np.minimum(1, magnitude * (1.1 / np.sqrt(a.shape[2])))
    score *= score >= nd.maximum_filter1d(score, 5, axis=1)
    score *= valid
    # A centre ridge with two neighbours at the same pitch. Never wrap at edges.
    band = nd.maximum_filter1d(score, 3, axis=1)
    repeat = np.zeros_like(score)
    for pitch in range(max(5, round(6 * scale)), round(32 * scale) + 1):
        neighbours = np.minimum(band[:, :-2*pitch], band[:, 2*pitch:])
        mid = repeat[:, pitch:-pitch]
        np.maximum(mid, np.minimum(neighbours, score[:, pitch:-pitch]), out=mid)
    return nd.maximum_filter1d(score, 2, axis=1), nd.maximum_filter1d(repeat, 3, axis=1)


def scan(a, mask, angles):
    scale = np.clip(min(mask.shape) / 540, .55, 1.3)
    valid = nd.binary_erosion(mask, iterations=max(3, round(5 * scale)))
    if not valid.any():
        raise ValueError('No usable interior. Supply a closer shot or a better mask.')
    # Extend foreground values through the filter footprint to avoid phantom silhouette ridges.
    if not mask.all():
        nearest = nd.distance_transform_edt(~mask, return_distances=False, return_indices=True)
        a = a[tuple(nearest)]
    a = nd.gaussian_filter(a, (.72 * scale, .72 * scale, 0))
    best = np.zeros(mask.shape, dtype='f')
    result = dict(direction=best.copy(), span=best.copy())
    for angle in angles:
        def turn(x, degree):
            if not degree:
                return x
            return nd.rotate(x, degree, order=1, reshape=False, mode='constant', prefilter=False)
        # Pad to avoid clipping corners in oblique sweeps.
        h, w = mask.shape
        pad = int(np.ceil(np.hypot(h, w))) if angle else 0
        y, x = max(0, (pad-h+1)//2), max(0, (pad-w+1)//2)
        def rotate(img):
            padding = [(y, y), (x, x)] + [(0, 0)] * (img.ndim-2)
            return turn(np.pad(img, padding), angle)
        rot, ok = rotate(a), rotate(valid.astype('f')) > .99
        v, vr = runs(rot, ok, scale)
        t, tr = runs(rot.transpose(1, 0, 2), ok.T, scale)
        horiz = t.T
        if not angle:
            result.update(vertical=v, horizontal=horiz)
        def density(s):
            return nd.gaussian_filter(np.maximum(s-.195, 0), 9 * scale)
        grid = np.sqrt(density(v) * density(horiz))
        for key, field in [('straight', np.maximum(v, horiz)), ('grid', grid),
                           ('repetition', np.maximum(vr, tr.T))]:
            z = turn(field, -angle)[y:y+h, x:x+w] * valid
            if key == 'straight':
                stronger = z > result.get(key, best)
                vertical = v >= horiz
                # Fraction of a 49px axial neighbourhood with sustained support.
                width = max(3, round(49*scale))
                support = np.where(vertical, nd.uniform_filter1d((v>.17).astype('f'),width,axis=0),
                                    nd.uniform_filter1d((horiz>.17).astype('f'),width,axis=1))
                direction = turn(vertical.astype('f'), -angle)[y:y+h,x:x+w] >= .5
                result['direction'][stronger] = np.where(direction,90+angle,angle)[stronger]
                result['span'][stronger] = turn(support,-angle)[y:y+h,x:x+w][stronger]
            result[key] = np.maximum(result.get(key, best), z)
    return result


def viewer(folder):
    html = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Surface diagnostics</title>
<style>body{background:#10171f;color:#ede8da;font:16px system-ui;margin:3%}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(260px,100%),1fr));gap:14px}
figure{margin:0}img{width:100%;display:block}figcaption{margin:12px 0;color:#ffcb87}
select{padding:7px;font:inherit}label{display:inline-block;margin:8px}</style>
<h1>Reference comparison</h1>
<section><figure><img src="relative-lines.png" alt="Line comparison"><figcaption>Lines · green matched, red extra, blue missing, yellow displaced or changed, white uncertain</figcaption></figure>
<figure><img src="relative-form.png" alt="Apparent relief comparison"><figcaption>Apparent relief · green similar, red stronger, blue weaker, grey uncertain</figcaption></figure></section>
<p>Check the source, silhouette and adjacent angles before editing. Paint and light can mimic form.</p>
<h2>Absolute responses</h2>
<select id="mode" aria-label="Diagnostic"><option value="straight">Straight lines</option>
<option value="vertical">Vertical</option><option value="horizontal">Horizontal</option>
<option value="grid">Grid density</option><option value="repetition">Repetition</option></select>
<label>Display brightness <input id="gain" type="range" min="50" max="200" value="100"></label>
<p>Brighter means a stronger response. Check suspicious regions against the native views.
The final panel always shows local normal changes.</p><section id="absolute"></section>
<script>
const mode=document.querySelector('#mode'), gain=document.querySelector('#gain');
for(const source of ['normals','reference','smooth','grey','matcap','curvature']){
 const f=document.createElement('figure'), t=document.createElement('figcaption'), img=new Image();
 t.textContent=source.toUpperCase();img.alt=source;img.dataset.source=source;
 f.append(t,img);document.querySelector('#absolute').append(f);
}
function refresh(){for(const img of document.querySelectorAll("img[data-source]")){
 const s=img.dataset.source;
 img.src=s==='curvature'?'curvature.png':s+'-'+mode.value+'.png';
 img.style.filter='brightness('+gain.value+'%)';
}}
mode.onchange=gain.oninput=refresh;refresh();
</script></html>"""
    (folder / 'index.html').write_text(html, encoding='utf8')


def view(args):
    inputs = {name: getattr(args, name) for name in SOURCES + ('ref_mask', 'mask')}
    images = {key: Image.open(path).convert('L' if key.endswith('mask') else 'RGB')
              for key, path in inputs.items()}
    w, h = images['grey'].size
    if min(w, h) < 64 or any(im.size != (w, h) for im in images.values()):
        raise ValueError('Use matched images at least 64 pixels on each axis')
    factor = min(1, 720 / max(w, h))
    size = (round(w * factor), round(h * factor))
    masks = {}
    for key in ('ref_mask', 'mask'):
        masks[key] = np.asarray(images[key].resize(size)) >= 128
        if not masks[key].any():
            raise ValueError('Empty mask')
    angles = sorted({0, 15, 30, 45, 60, 75, *(n % 90 for n in args.angle)})
    args.output.mkdir(parents=True, exist_ok=False)
    outputs, profiles = [], {}
    def save(name, field):
        Image.fromarray(thermal(field)).save(args.output / name)
        outputs.append(name)
    fields = {}
    for name in SOURCES:
        pixels = images[name].resize(size)
        mask = masks['ref_mask' if name == 'reference' else 'mask']
        if name == 'normals':
            a = np.asarray(pixels, dtype='f')
            if args.normal_encoding == 'srgb':
                a = a / 255
                a = np.where(a < .04045, a/12.92, ((a+.055)/1.055)**2.4) * 255
            n = a / 127.5 - 1
            n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6)
            # Local change of normal direction, in degrees per sampled pixel.
            delta = np.zeros(mask.shape, dtype='f')
            for axis in (0, 1):
                dot = np.sum(n * np.roll(n, 1, axis=axis), axis=2)
                delta = np.maximum(delta, np.degrees(np.arccos(dot.clip(-1, 1))))
            save('curvature.png', delta * nd.binary_erosion(mask, iterations=2) / 20)
        else:
            a = np.asarray(pixels.convert('L'), dtype='f')[..., None]
        maps = scan(a, mask, angles)
        fields[name] = maps
        for mode in MAPS:
            field = maps[mode]
            save(name + '-' + mode + '.png', field / (.08 if mode == 'grid' else .76))
        profiles[name] = {}
        for key, axis in (('vertical', 0), ('horizontal', 1)):
            field = maps[key]
            if args.roi:
                l, t, r, b = args.roi
                if not (0 <= l < r <= size[0] and 0 <= t < b <= size[1]):
                    raise ValueError('ROI outside analysis grid')
                field = field[t:b, l:r]
            profiles[name][key] = field.mean(axis=axis).round(5).tolist()
    relative = correspondence(images, {'reference':masks['ref_mask'],'grey':masks['mask']},
                              fields, size, args.output)
    outputs.extend(['relative-lines.png','relative-form.png'])
    viewer(args.output)
    emit(args.output, inputs, outputs, size=size, angles=angles, roi=args.roi,
         normal_encoding=args.normal_encoding, relative=relative, profiles=profiles)


def mesh(args):
    """Map maximum adjacent face bend and nearly straight edge pairs on evaluated OBJ."""
    vertices, faces = [], []
    with args.obj.open(encoding='utf8') as stream:
        for line in stream:
            parts = line.split()
            if parts[:1] == ['v']:
                vertices.append([float(v) for v in parts[1:4]])
            elif parts[:1] == ['f']:
                if len(parts) != 4:
                    raise ValueError('Export a triangulated copy of the evaluated master')
                face = []
                for token in parts[1:]:
                    i = int(token.split('/')[0])
                    j = i-1 if i > 0 else len(vertices)+i
                    if not 0 <= j < len(vertices):
                        raise ValueError('Invalid OBJ index')
                    face.append(j)
                faces.append(face)
    if not faces:
        raise ValueError('No triangles')
    v = np.asarray(vertices)
    if not np.isfinite(v).all():
        raise ValueError('Non-finite position')
    triangles = v[np.asarray(faces)]
    normals = np.cross(triangles[:, 1]-triangles[:, 0], triangles[:, 2]-triangles[:, 0])
    lengths = np.linalg.norm(normals, axis=1)
    normals /= np.maximum(lengths[:, None], 1e-30)
    adjacency, neighbours = {}, [set() for _ in vertices]
    for i, (a, b, c) in enumerate(faces):
        if lengths[i] > 0:
            for x, y in ((a, b), (b, c), (c, a)):
                adjacency.setdefault((min(x, y), max(x, y)), []).append(i)
                neighbours[x].add(y)
                neighbours[y].add(x)
    bend = np.zeros(len(v))
    straight = np.zeros(len(v))
    for (x, y), ids in adjacency.items():
        if len(ids) == 2:
            angle = np.degrees(np.arccos(np.clip(normals[ids[0]] @ normals[ids[1]], -1, 1)))
            bend[x], bend[y] = max(angle, bend[x]), max(angle, bend[y])
    for i, group in enumerate(neighbours):
        if len(group) >= 2:
            d = v[list(group)] - v[i]
            d /= np.linalg.norm(d, axis=1)[:, None]
            straight[i] = np.clip((np.degrees(np.arccos(np.clip((d @ d.T).min(), -1, 1)))-165)/15, 0, 1)
    args.output.mkdir(parents=True, exist_ok=False)
    outputs = []
    for filename, values in [('bend.ply', bend / 45), ('alignment.ply', straight)]:
        with (args.output / filename).open('w', encoding='ascii') as stream:
            print('ply\nformat ascii 1.0\nelement vertex', len(v), file=stream)
            for key in 'xyz':
                print('property float', key, file=stream)
            for key in ('red', 'green', 'blue'):
                print('property uchar', key, file=stream)
            print('element face', len(faces), file=stream)
            print('property list uchar int vertex_indices\nend_header', file=stream)
            for xyz, colour in zip(v, thermal(values)):
                print(*xyz, *colour, file=stream)
            for face in faces:
                print(3, *face, file=stream)
        outputs.append(filename)
    emit(args.output, {'obj': args.obj}, outputs, triangles=len(faces), vertices=len(v),
         degenerate=int((lengths == 0).sum()), open_or_nonmanifold=sum(len(i) != 2 for i in adjacency.values()))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest='command', required=True)
    m = commands.add_parser('mesh')
    m.add_argument('obj', type=Path)
    m.add_argument('output', type=Path)
    q = commands.add_parser('view')
    q.add_argument('output', type=Path)
    for k in SOURCES + ('ref_mask', 'mask'):
        q.add_argument('--' + k.replace('_', '-'), type=Path, required=True)
    q.add_argument('--normal-encoding', choices=('linear', 'srgb'), required=True)
    q.add_argument('--angle', type=float, action='append', default=[], help='Additional rotation in degrees')
    q.add_argument('--roi', type=int, nargs=4, help='Profile rectangle in analysis pixels, left top right bottom')
    args = p.parse_args()
    try:
        (mesh if args.command == 'mesh' else view)(args)
    except (OSError, ValueError) as e:
        p.error(str(e))


if __name__ == '__main__':
    main()
