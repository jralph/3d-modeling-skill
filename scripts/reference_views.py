"""Build square, registered RGBA views and a separate optional Pixal3D fit directory."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import tempfile

import numpy as np
from PIL import Image

from assembly_index import local
from cameras import HORIZONTAL
from detail import need, sha
from segment_reference import read_mask


def camera(yaw, span, fov):
    """Level Blender camera. A zero FOV denotes a native orthographic projection."""
    need(np.isfinite([yaw,span,fov]).all() and span>0 and 0 <= fov < 180, 'Invalid camera')
    angle = math.radians(yaw)
    c,s = math.cos(angle),math.sin(angle)
    # The subject's left is +X. The front camera is on -Y.
    distance = span/(2*math.tan(math.radians(fov)/2)) if fov else 2*span
    return np.array([[c,0,-s,-s*distance],[-s,0,-c,-c*distance],
                     [0,1,0,0],[0,0,0,1]],float)


def project(xyz, matrix, span, fov, size):
    """Return pixel centres (origin at the top left pixel centre) and positive depth."""
    cam = (xyz-matrix[:3,3])@matrix[:3,:3]
    depth = -cam[:,2]
    need(np.isfinite(cam).all() and (depth>0).all(), 'Geometry on or behind camera')
    scale = size/span
    if fov:
        scale = size/(2*math.tan(math.radians(fov)/2)*depth[:,None])
    xy = cam[:,:2]*[1,-1]*scale + (size-1)/2
    return np.column_stack((xy,depth))


def square(image, mask, centre, width, size):
    """Sample one square window, with transparent padding and premultiplied edges."""
    x,y = centre
    need(np.isfinite([x,y,width]).all() and width>0 and
         0 <= x <= image.width and 0 <= y <= image.height,'Invalid registration')
    bounds = Image.fromarray(mask).getbbox()
    need(bounds is not None and not mask.all(),'Empty or full mask')
    l,t,r,b = bounds
    step = width/size
    need(min(l-x+width/2,t-y+width/2,x+width/2-r,y+width/2-b)>=step,
         'Registered window clips the component')
    im = image.convert('RGB')
    im.putalpha(Image.fromarray(mask.astype(np.uint8)*255))
    # Pillow uses image edges for affine transforms, pixel 0 spans [0,1].
    res = im.convert('RGBa').transform((size,size),Image.Transform.AFFINE,
                 (step,0,x-width/2,0,step,y-width/2),resample=Image.Resampling.BILINEAR)
    out = res.convert('RGBA')
    need(out.getchannel('A').getextrema() == (0,255), 'Insufficient mask after sampling')
    return out


def prepare(config, dest):
    """The source masks are immutable. Never infer pose from a candidate mesh."""
    root = config.parent
    d = json.loads(config.read_text())
    fit,views,size,span,fov = (d[k] for k in ('fit','views','size','span','fov_deg'))
    need(type(size) is int and 64<=size<=4096 and np.isfinite([span,fov]).all()
         and span>0 and 0 <= fov < 180,'Check output resolution, span and field of view')
    need(isinstance(fit,list) and fit and fit[0]=='front' and len(set(fit))==len(fit)
         and set(fit)<set(views)<=set(HORIZONTAL),'Reserve distinct tests and fit front first')
    need(d['registration'].strip() and d['subject'].strip(), 'Document the subject and framing')
    need(not dest.exists() and not dest.is_symlink(), 'Use a new output directory')
    digests,frames,records = set(),[],{}
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        work = Path(temp)/'bundle'
        for sub in ('fit','test'):
            (work/sub).mkdir(parents=True)
        for k in fit+sorted(set(views)-set(fit)):
            v = views[k]
            image,mask = local(root,v['image']),local(root,v['mask'])
            role = 'fit' if k in fit else 'test'
            name = k+'.png'
            target = work/role/name
            with Image.open(image) as im:
                need(im.getexif().get(274,1)==1, 'Orient the original and mask consistently')
                m = read_mask(mask,im.size)
                px = hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
                need(px not in digests, 'Duplicate reference pixels')
                digests.add(px)
                out = square(im,m,v['centre'],v['window'],size)
                out.save(target)
                digest = sha(target)
                need(digest not in digests,'Duplicate registered views')
                digests.add(digest)
                records[k] = dict(role=role,source_sha256=sha(image),mask_sha256=sha(mask),
                        native_size=list(im.size),mask_pixels=int(m.sum()),centre=v['centre'],
                        window=v['window'],sha256=digest)
            if role=='fit' and fov:
                frames.append(dict(file_path=name,name=k,
                    transform_matrix=camera(HORIZONTAL[k],span,fov).tolist()))
        if fov:
            cal = dict(camera_angle_x=math.radians(fov),mesh_scale=1.0,frames=frames)
            (work/'fit/transforms.json').write_text(json.dumps(cal,indent=2))
        report = dict(subject=d['subject'],registration=d['registration'],size=size,span=span,
                      fov_deg=fov,fit=fit,views=records,config_sha256=sha(config),
                      decision='REVIEW',transforms_sha256=sha(work/'fit/transforms.json') if fov else None)
        (work/'registration.json').write_text(json.dumps(report,indent=2))
        work.rename(dest)
    return report


def check_bundle(root):
    info = json.loads((root/'registration.json').read_text())
    fit, views = info['fit'],info['views']
    need(fit and fit[0]=='front' and len(set(fit))==len(fit)
         and set(fit)<set(views)<=set(HORIZONTAL),'Invalid comparison split')
    files = {k+'.png' for k in fit}
    fov = info['fov_deg']
    if fov:
        files.add('transforms.json')
        path = local(root/'fit','transforms.json')
        need(sha(path)==info['transforms_sha256'], 'Changed camera file')
        cal = json.loads(path.read_text())
        need(cal['camera_angle_x']==math.radians(fov) and cal['mesh_scale']==1.0
             and len(cal['frames'])==len(fit),'Changed camera settings')
        for k,frame in zip(fit,cal['frames']):
            need(frame['file_path']==k+'.png' and frame['name']==k and
                 frame['transform_matrix']==camera(HORIZONTAL[k],info['span'],fov).tolist(),
                 'Changed camera order or pose')
    need({f.name for f in (root/'fit').iterdir()}==files,'Foreign file in fit directory')
    seen = set()
    for k,v in views.items():
        role = 'fit' if k in fit else 'test'
        digest = sha(local(root/role,k+'.png'))
        need(v['role']==role and digest==v['sha256'] and digest not in seen,
             'Changed or repeated view')
        seen.add(digest)
    return info


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('config', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    prepare(args.config,args.output)
    record = check_bundle(args.output)
    print('REVIEW',len(record['fit']),'fit and',len(record['views'])-len(record['fit']),'test views')
