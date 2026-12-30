"""Check a registered triangle mesh against withheld silhouettes and projected colour."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from cameras import HORIZONTAL
from detail import need, sha
from reference_views import check_bundle, camera, project


def raster(points, faces, size, perspective):
    """Two-sided nearest depth at pixel centres. No vertex splatting through gaps."""
    depth = np.full(size*size,np.inf)
    for start in range(0,len(faces),8192):
        tris = points[faces[start:start+8192]]
        lo = np.ceil(np.maximum(0,tris[:,:,:2].min(1))).clip(0,size).astype(int)
        hi = np.floor(np.minimum(size-1,tris[:,:,:2].max(1))).clip(-1,size-1).astype(int)
        dims = np.maximum(hi-lo+1,0)
        steps = np.cumsum(dims[:,0]*dims[:,1])
        for offset in range(0,steps[-1],150000):
            flat = np.arange(offset,min(steps[-1],offset+150000))
            ids = np.searchsorted(steps,flat,side='right')
            w = dims[ids,0]
            inside = flat+ w*dims[ids,1]-steps[ids]
            x,y = lo[ids,0]+inside%w,lo[ids,1]+inside//w
            a,b,c = tris[ids].transpose(1,2,0)
            ux,uy = b[0]-a[0],b[1]-a[1]
            vx,vy = c[0]-a[0],c[1]-a[1]
            den = ux*vy-uy*vx
            valid = np.abs(den)>1e-10
            den = np.where(valid,den,1.)
            u = ((x-a[0])*vy-(y-a[1])*vx)/den
            v = ((y-a[1])*ux-(x-a[0])*uy)/den
            valid &= (u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)
            i,j = u[valid],v[valid]
            z = np.vstack((a[2,valid],b[2,valid],c[2,valid]))
            weights = np.vstack((1-i-j,i,j))
            z = 1/(weights/z).sum(0) if perspective else (weights*z).sum(0)
            np.minimum.at(depth,y[valid]*size+x[valid],z)
    return depth.reshape(size,size)


def unproject(depth, matrix, span, fov):
    size = len(depth)
    y,x = np.where(np.isfinite(depth))
    d = depth[y,x]
    xy = np.column_stack((x,y))-(size-1)/2
    xy *= [span/size,-span/size]
    if fov:
        xy *= d[:,None]/np.linalg.norm(matrix[:3,3])
    return (y,x),np.column_stack((xy,-d))@matrix[:3,:3].T+matrix[:3,3]


def sample(world, view, span, fov, tolerance):
    """Return just visible source pixels. Occluded and masked samples carry no colour."""
    mat,dep,rgba = view
    size = len(dep)
    p = project(world,mat,span,fov,size)
    x,y = np.rint(p[:,:2]).astype(int).T
    i = np.flatnonzero((x>=0)&(y>=0)&(x<size)&(y<size))
    idx = (y[i],x[i])
    use = (rgba[idx][:,3]>=128)&(abs(dep[idx]-p[i,2])<=tolerance)
    return i[use],rgba[idx][use,:3]


def assess(bundle, mesh, output, size=384, single=False, tolerance_px=1.5):
    need(type(size) is int and 64<=size<=1536 and 0<tolerance_px<=4,'Check size or tolerance')
    cfg = check_bundle(bundle)
    span, fov = cfg['span'], cfg['fov_deg']
    fit = cfg['fit'][:1] if single else cfg['fit']
    test = sorted(set(cfg['views'])-set(cfg['fit']))
    with np.load(mesh,allow_pickle=False) as data:
        xyz = data['xyz'].astype(float)
        tri = data['tri']
    need(xyz.ndim==tri.ndim==2 and xyz.shape[1]==tri.shape[1]==3 and len(tri)>0 and
         np.isfinite(xyz).all() and tri.dtype.kind in 'iu' and tri.min()>=0 and tri.max()<len(xyz),
         'Expected finite vertices and zero-based triangle indices')
    need(not output.exists(), 'Use a fresh output folder')
    output.mkdir()
    metrics = {}
    tol = tolerance_px*span/size

    def view(k):
        mat = camera(HORIZONTAL[k],span,fov)
        points = project(xyz,mat,span,fov,size)
        dep = raster(points,tri,size,bool(fov))
        info = cfg['views'][k]
        with Image.open(bundle/info['role']/(k+'.png')) as im:
            need(im.size==(cfg['size'],)*2 and im.mode=='RGBA','Check registered view')
            rgba = np.asarray(im.resize((size,size),Image.Resampling.LANCZOS))
        return mat,dep,rgba

    sources = [view(k) for k in fit]
    for key in test:
        mat,dep,observed = view(key)
        render = np.isfinite(dep)
        ref = observed[...,3]>=128
        need(render.any() and ref.any(),'Empty projected or target mask')
        mask = render & ref
        yx,world = unproject(dep,mat,span,fov)
        count = np.zeros(len(world),int)
        rgb = np.zeros(world.shape)
        for index,src in enumerate(sources):
            idx,values = sample(world,src,span,fov,tol)
            if index==0:
                front = idx[ref[yx][idx]]
                front_rgb = values[ref[yx][idx]]
            rgb[idx] += values
            count[idx] += 1
        rgb /= np.maximum(count,1)[:,None]
        shown = ref[yx] & (count>0)
        diff = np.mean(abs(rgb-observed[yx][:,:3]),axis=1)
        supported = int(shown.sum())
        front_error = abs(front_rgb.astype(float)-observed[yx][front,:3])
        metrics[key] = dict(common_pixels=len(front),
            front_mae_common=float(front_error.mean()) if len(front) else None,
            combined_mae_common=float(diff[front].mean()) if len(front) else None,
            iou=float(mask.sum()/(render|ref).sum()),
            supported_fraction=float(supported/ref.sum()),
            multi_fraction=float((ref[yx] & (count>=2)).sum()/ref.sum()),
            rgb_mae=float(diff[shown].mean()) if supported else None,
            border_clipped=bool(render[[0,-1],:].any() or render[:,[0,-1]].any()))
        # These images are diagnostics. They are never baked into a production texture.
        overlap = np.full((size,size,3),[14,24,33],np.uint8)
        overlap[mask]=[128,154,171]
        overlap[render&~ref]=[255,129,103]
        overlap[ref&~render]=[76,204,255]
        support = np.full_like(overlap,[14,24,33])
        support[yx]=np.array([[57,69,83],[248,187,105],[75,221,191]])[np.minimum(count,2)]
        heat = np.full_like(overlap,[14,24,33])
        heat[ref]=[72,80,95]
        ids = tuple(x[shown] for x in yx)
        heat[ids] = np.column_stack([np.interp(diff[shown],[0,16,40,80],c)
                              for c in [[28,66,242,255],[45,118,100,233],[78,184,80,140]]])
        for name,image in [('overlap',overlap),('support',support),('colour',heat)]:
            Image.fromarray(image).save(output/(key+'-'+name+'.png'))
    data = dict(decision='REVIEW',mesh_sha256=sha(mesh),registration_sha256=sha(bundle/'registration.json'),
                size=size,tolerance_px=tolerance_px,fit=fit,test=metrics,
                diagnostics={p.name:sha(p) for p in sorted(output.glob('*.png'))})
    (output/'report.json').write_text(json.dumps(data,indent=2,allow_nan=False))
    return data


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('bundle',type=Path)
    p.add_argument('mesh',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--size',type=int,default=384)
    p.add_argument('--single',action='store_true',help='Use only the front as a source, keep the same tests')
    p.add_argument('--tolerance-px',type=float,default=1.5)
    a = p.parse_args()
    result = assess(a.bundle,a.mesh,a.output,a.size,a.single,a.tolerance_px)
    for key,record in result['test'].items():
        print(key,record)
