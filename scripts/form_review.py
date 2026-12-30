"""Compare registered grey evidence with reference landmarks or visible plane boundaries."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

FACE_STEPS = ('skull', 'forehead_sockets', 'cheek_jaw', 'eyes', 'lids',
              'nose_mouth', 'brows_hairline', 'identity', 'artistic_treatment')
STYLE_STEPS = ('foundation', 'primary_planes', 'secondary_planes', 'shading', 'styled_grey')
LANDMARKS = ('hairline', 'forehead', 'temple', 'brow', 'inner_eye', 'outer_eye',
             'upper_lid', 'lower_lid', 'cheek', 'nose', 'mouth', 'jaw', 'chin')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def frame(box, w, h):
    check(isinstance(box, list) and len(box) == 4 and all(type(x) is int for x in box),
          'Expected integer [left,top,right,bottom]')
    l,t,r,b = box
    check(0 <= l < r <= w and 0 <= t < b <= h, 'Region outside frame')
    return np.s_[t:b, l:r]


def validate_face(spec,w,h,paired):
    points = spec['points']
    hidden = spec.get('hidden', {})
    check(isinstance(points, dict) and isinstance(hidden, dict), 'Expected named landmarks')
    groups = {name.split('.')[0] for name in points}
    check(groups | set(hidden) == set(LANDMARKS) and not groups.intersection(hidden),
          'Account for each landmark family exactly once')
    check(len(groups) >= 3 and all(isinstance(v,str) and v.strip() for v in hidden.values()),
          'Need at least three visible families and reasons for occlusions')
    unit = float(spec['scale_px'])
    check(math.isfinite(unit) and 1 <= unit <= math.hypot(w,h), 'Invalid reference scale')
    for name,point in points.items():
        v = np.asarray(point,dtype=float)
        check(v.shape == ((2,2) if paired else (2,)) and ((v>=0)&(v<[w,h])).all(),
              'Invalid landmark '+name)
    return points,hidden,unit


def facial(reference, model, spec):
    w,h = reference.size
    points,hidden,unit = validate_face(spec,w,h,True)
    overlay = Image.blend(reference,model,.5)
    draw = ImageDraw.Draw(overlay)
    field = np.zeros((h,w),dtype='f')
    yy,xx = np.ogrid[:h,:w]
    results = {}
    for name,pair in points.items():
        v = np.asarray(pair,dtype=float)
        check(v.shape == (2,2) and ((v >= 0) & (v < [w,h])).all(), 'Invalid pair '+name)
        a,b = v
        delta = b-a
        distance = float(np.linalg.norm(delta))
        results[name] = dict(pair=pair, delta_px=delta.tolist(), distance_px=distance,
                             percent_of_scale=100*distance/unit)
        radius = max(3,.035*unit)
        bump = np.exp(-((xx-a[0])**2+(yy-a[1])**2)/(2*radius**2))
        field = np.maximum(field, bump * min(1,distance/(.10*unit)))
        draw.line([tuple(a),tuple(b)],fill='yellow',width=2)
        for (x,y),colour in [(a,'cyan'),(b,'magenta')]:
            draw.ellipse((x-3,y-3,x+3,y+3),outline=colour,width=2)
    heat = np.stack([np.clip(field*3-i,0,1) for i in range(3)],axis=-1)
    pixels = np.asarray(reference)*.22*(1-field[...,None])+heat*255
    return dict(scale_px=unit, hidden=hidden, landmarks=results), {
        'landmarks.png':overlay, 'displacement.png':Image.fromarray(pixels.clip(0,255).astype('uint8'))}


def edges(image, mask, sigma):
    # Use interior ridges only. Extend the foreground to suppress silhouette halos.
    y,x = nd.distance_transform_edt(~mask,return_indices=True,return_distances=False)
    a = np.asarray(image.convert('L'),dtype='f')[y,x]/255
    gy,gx = np.gradient(nd.gaussian_filter(a,sigma))
    strength = np.hypot(gx,gy)*sigma
    wide = np.hypot(*np.gradient(nd.gaussian_filter(a,3*sigma)))*3*sigma
    # Suppress off-ridge samples on the dominant derivative axis.
    peaks = []
    for axis in (0,1):
        peaks.append((strength > np.roll(strength,-1,axis)) & (strength >= np.roll(strength,1,axis)))
    ridge = np.where(abs(gy)>abs(gx),peaks[0],peaks[1]) & (strength>.028)
    ridge &= nd.binary_erosion(mask,iterations=max(3,round(4*sigma)))
    return ridge, strength/(wide+1e-6) >= .76, np.arctan2(gy,gx)+np.pi/2


def stats(features, valid):
    ridge,hard,angle = features
    ridge = ridge & valid
    n = int(valid.sum())
    count = int(ridge.sum())
    axial = np.exp(2j*angle[ridge]).mean() if count else 0j
    # Enclosed patches are a size proxy. Never assign a plane size to a blank image.
    band = nd.binary_dilation(ridge)
    labels,num = nd.label(valid & ~band)
    boundary = valid & ~nd.binary_erosion(valid)
    sizes = np.bincount(labels.ravel(),minlength=num+1)
    sizes[np.unique(labels[boundary])] = 0
    patches = sizes[sizes>=6]
    return dict(interior_px=n,edge_px=count,
                median_enclosed_area_px=float(np.median(patches)) if patches.size else None,
                enclosed_per_10k=10000*len(patches)/n, edge_density=count/n,
                orientation_deg=float(np.rad2deg(np.angle(axial))/2%180) if abs(axial)>.08 else None,
                axial_variation=float(1-min(1,abs(axial))) if count else None,
                hard_per_10k=10000*int((ridge & hard).sum())/n,
                soft_per_10k=10000*int((ridge & ~hard).sum())/n)


def distribution(reference, model, spec, masks):
    w,h = reference.size
    sigma = max(.8,min(w,h)/440)
    valid = nd.binary_erosion(masks[0] & masks[1],iterations=round(4*sigma))
    check(valid.any(),'No common interior')
    features = [edges(im,mask,sigma) for im,mask in zip((reference,model),masks)]
    regions = spec['regions']
    check(isinstance(regions,dict) and regions,'Specify named study regions')
    data = {}
    for name,box in regions.items():
        area = frame(box,w,h)
        check(name.strip() and valid[area].sum() >= 32, 'Insufficient interior in '+name)
        data[name] = {key:stats(tuple(value[area] for value in f),valid[area])
                      for key,f in zip(('reference','model'),features)}
    fields = []
    for ridge,hard,angle in features:
        def blur(x):
            return nd.gaussian_filter(np.asarray(x,dtype='f'),sigma*10)
        edge = ridge & valid
        d = blur(edge)
        z = (blur(edge*np.cos(2*angle))+1j*blur(edge*np.sin(2*angle)))/(d+1e-7)
        fields.append((d,z,blur(edge & hard)/(d+1e-7)))
    (a,u,p),(b,v,q) = fields
    active = np.maximum(a,b)>.006
    delta = (b-a)/(a+b+.01)
    direction = np.abs(u-v)/2
    change = np.maximum(direction,abs(p-q))
    rgb = np.zeros((h,w,3),dtype='uint8')
    rgb[valid] = [86,90,101]
    sel = valid & active
    rgb[sel] = [32,158,104]
    rgb[sel & (change>.38)] = [255,196,43]
    rgb[sel & (delta>.22)] = [255,58,48]
    rgb[sel & (delta<-.22)] = [46,136,255]
    gain = .55+.45*np.minimum(1,np.maximum(abs(delta)*1.6,change))
    rgb[sel] = (rgb[sel]*gain[sel,None]).astype('uint8')
    rgb[(masks[0] | masks[1]) & ~valid] = 110
    maps = {'distribution.png':Image.fromarray(rgb)}
    for key,(ridge,hard,_) in zip(('reference','model'),features):
        out = np.zeros_like(rgb)
        out[ridge & valid] = [103,196,239]
        out[ridge & valid & hard] = [255,211,88]
        maps[key+'-edges.png'] = Image.fromarray(out)
    return dict(regions=data,sigma=sigma,method='projected luminance boundary proxy'),maps


def target(folder, spec_path):
    from surface import scan, thermal, MAPS
    spec = json.loads(spec_path.read_text())
    files = [folder/spec[k] for k in ('reference','mask')]
    ref = Image.open(files[0]).convert('RGB')
    mask = Image.open(files[1]).convert('L')
    w,h = ref.size
    valid = np.asarray(mask)>=128
    check(min(w,h)>=64 and mask.size==ref.size and valid.any(),'Invalid reference or mask')
    sigma = max(.8,min(w,h)/440)
    inside = nd.binary_erosion(valid,iterations=round(4*sigma))
    features = edges(ref,valid,sigma)
    ridge,hard,angle = features
    regions = spec['regions']
    check(isinstance(regions,dict) and regions,'Specify named study regions')
    data = {}
    for key,box in regions.items():
        area = frame(box,w,h)
        check(key.strip() and inside[area].sum()>=32,'Insufficient interior in '+key)
        data[key] = stats(tuple(x[area] for x in features),inside[area])
    scale = min(1,720/max(w,h))
    size = round(w*scale),round(h*scale)
    small = np.asarray(mask.resize(size))>=128
    fields = scan(np.asarray(ref.resize(size).convert('L'),dtype='f')[...,None],
                  small,[0,15,30,45,60,75])
    maps = {k+'.png':Image.fromarray(thermal(fields[k]/(.08 if k=='grid' else .76))) for k in MAPS}
    boundary = valid & ~nd.binary_erosion(valid,iterations=2)
    rgb = np.zeros((h,w,3),dtype='uint8')
    rgb[boundary] = 255
    rgb[ridge] = [103,196,239]
    rgb[ridge & hard] = [255,211,88]
    maps['edges.png'] = Image.fromarray(rgb)
    density = nd.gaussian_filter(ridge.astype('f'),sigma*10)
    maps['density.png'] = Image.fromarray(thermal(density*inside/.16))
    overlay = ref.copy()
    draw = ImageDraw.Draw(overlay)
    for key,(l,t,r,b) in regions.items():
        draw.rectangle((l,t,r-1,b-1),outline='gold')
        draw.text((l+2,t+2),key,fill='gold',stroke_width=1,stroke_fill='black')
    if 'face' in spec:
        face = spec['face']
        validate_face(face,w,h,False)
        for x,y in face['points'].values():
            draw.ellipse((x-3,y-3,x+3,y+3),outline='cyan',width=2)
    maps['study.png'] = overlay
    return dict(kind='target',version=1,inputs=list(map(digest,files)),annotations=digest(spec_path),
                data=dict(size=[w,h],regions=data,sigma=sigma)),maps


def analyse(kind, folder, spec_path):
    if kind == 'target':
        return target(folder,spec_path)
    meta = json.loads((folder/'measurements.json').read_text())
    sources = [folder/path for path in meta['paths'][:4]]
    inputs = [digest(path) for path in sources]
    check(inputs == meta['inputs'][:4], 'Stale registered inputs')
    ref,model = [Image.open(p).convert('RGB') for p in sources[:2]]
    masks = [np.asarray(Image.open(p).convert('L'))>=128 for p in sources[2:]]
    check(ref.size == model.size == tuple(meta['size']) and
          all(m.shape == ref.size[::-1] and m.any() for m in masks),'Registration mismatch')
    spec = json.loads(spec_path.read_text())
    if kind == 'face':
        data,maps = facial(ref,model,spec)
    else:
        data,maps = distribution(ref,model,spec,masks)
    return dict(kind=kind,version=1,inputs=inputs,annotations=digest(spec_path),data=data),maps


def execute(kind, folder, verify=False):
    base = folder/kind
    report,maps = analyse(kind,folder,folder/(kind+'.json'))
    if not verify:
        base.mkdir(exist_ok=False)
        for name,im in maps.items():
            im.save(base/name)
    report['outputs'] = {name:digest(base/name) for name in maps}
    target = base/'report.json'
    if verify:
        check(json.loads(target.read_text())==report,'Stale or altered '+kind+' diagnostics')
        for name,im in maps.items():
            with Image.open(base/name) as saved:
                check(saved.format=='PNG' and np.array_equal(np.asarray(im),np.asarray(saved)),
                      'Incorrect '+name)
    else:
        target.write_text(json.dumps(report,indent=2,allow_nan=False))
    return digest(target)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('kind',choices=['target','face','distribution'])
    p.add_argument('comparison',type=Path)
    args=p.parse_args()
    try:
        print(execute(args.kind,args.comparison))
    except (ValueError,TypeError,OSError,KeyError) as e:
        p.error(str(e))
