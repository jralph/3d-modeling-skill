"""Diagnose an evaluated triangle atlas. No file is modified or approved."""
import argparse
import json
from pathlib import Path
import numpy as np
from detail import need, sha


def cross(a, b):
    return a[..., 0]*b[..., 1] - a[..., 1]*b[..., 0]


def signed(uv):
    return cross(uv[:, 1]-uv[:, 0], uv[:, 2]-uv[:, 0])*.5


def overlaps(uv, good, batch=4096):
    """Sweep on a bounding axis and use both triangles' separating axes."""
    lo = uv.min(axis=1)
    hi = uv.max(axis=1)
    u = int(np.mean(hi-lo, axis=0).argmin())
    v = 1-u
    order = np.flatnonzero(good)
    order = order[np.argsort(lo[order, u])]
    high = hi[order, u]
    low = lo[order, u]
    ends = np.searchsorted(low, high, side='left')
    # Bound memory even when one column contains many disconnected faces.
    pairs = []
    def inspect(ids):
        a, b = uv[ids[:, 0]], uv[ids[:, 1]]
        keep = np.ones(len(a), dtype=bool)
        for s, t in ((a,b),(b,a)):
            for j in range(3):
                edge = s[:,(j+1)%3]-s[:,j]
                p = cross(edge[:,None], s-s[:,j,None])
                q = cross(edge[:,None], t-s[:,j,None])
                width = np.minimum(p.max(1),q.max(1))-np.maximum(p.min(1),q.min(1))
                keep &= width > np.linalg.norm(edge,axis=1)*1.e-12
        return ids[keep]
    for j, idx in enumerate(order):
        for a in range(j+1, int(ends[j]), batch):
            other = order[a:min(ends[j],a+batch)]
            other = other[(lo[other,v]<hi[idx,v]) & (hi[other,v]>lo[idx,v])]
            if len(other):
                pairs.extend((idx, i) for i in other)
            if len(pairs)>=batch:
                yield from inspect(np.asarray(pairs))
                pairs.clear()
    if pairs:
        yield from inspect(np.asarray(pairs))


def stretch(xyz, uv, size):
    """Ratio of the principal scales of the world-to-pixel map, independent of area."""
    a, b = xyz[:, 1]-xyz[:, 0], xyz[:, 2]-xyz[:, 0]
    edge = np.linalg.norm(a, axis=1)
    offset = np.sum(a*b, axis=1)/edge
    height = np.linalg.norm(np.cross(a, b), axis=1)/edge
    x = (uv[:, 1]-uv[:, 0])*size/edge[:, None]
    y = ((uv[:, 2]-uv[:, 0])*size - offset[:, None]*x)/height[:, None]
    sv = np.linalg.svd(np.stack([x, y], axis=1), compute_uv=False)
    need((sv[:, 1] > 0).all(), 'Unresolved singular UV projection')
    return sv[:, 0]/sv[:, 1]


def analyse(xyz, uv, size):
    uv,xyz=np.asarray(uv,float),np.asarray(xyz,float)
    need(uv.ndim==3 and uv.shape[1:]==(3,2) and len(uv)>0 and xyz.shape==(len(uv),3,3),
         'Use triangle corner arrays (N,3,2) and (N,3,3)')
    need(np.isfinite(uv).all() and np.isfinite(xyz).all(),'Non-finite geometry or UV')
    need(len(size)==2 and all(type(k) is int and k>0 for k in size),'Invalid pixel dimensions')
    area=signed(uv)
    world=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)*.5
    outside=((uv<0)|(uv>1)).any(axis=(1,2))
    good=np.abs(area)>1.e-14
    solid=world>1.e-18
    valid=good&solid
    density=np.sqrt(np.abs(area[valid])*size[0]*size[1]/world[valid])
    ratio=stretch(xyz[valid],uv[valid],size)
    samples=[]
    count=0
    for pair in overlaps(uv,good):
        count+=1
        if len(samples)<20:
            samples.append([int(x) for x in pair])
    return dict(decision='REVIEW',triangles=len(area),pixels=list(size),
                outside=int(outside.sum()),collapsed_uv=int((~good).sum()),
                collapsed_geometry=int((~solid).sum()),negative_winding=int((area< -1.e-14).sum()),
                stretch_p50_p95_max=(np.percentile(ratio,[50,95,100]).tolist() if len(ratio) else []),
                area_sum=float(np.abs(area).sum()),overlapping_pairs=count,
                first_pairs=samples,texels_per_unit_p10_p50_p90=(
                    np.percentile(density,[10,50,90]).tolist() if len(density) else []))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mesh',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--size',nargs=2,type=int,required=True)
    args=parser.parse_args()
    with np.load(args.mesh,allow_pickle=False) as f:
        result=analyse(f['xyz'],f['uv'],args.size)
    result['mesh_sha256']=sha(args.mesh)
    with args.output.open('x', encoding='utf8') as out:
        json.dump(result,out,indent=2,allow_nan=False)
    print('REVIEW',result['triangles'],'triangles',result['overlapping_pairs'],'overlap pairs')
