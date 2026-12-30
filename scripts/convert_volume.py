"""Explicit conversion of closed triangle meshes, sampled SDFs and degree-zero splats."""
import argparse
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

from reconstruct import (extract, obj, read_obj, read_gaussian, ply, sample,
                         need, sha, save, evidence)


def mesh_field(p, f, step):
    """Parity scan along X through offset YZ grid centres, then a sampled EDT."""
    need(np.isfinite(step) and step>0,'Expected positive spacing')
    pairs = f[:,[0,1,1,2,2,0]].reshape(-1,2)
    _,counts = np.unique(np.sort(pairs,axis=1),axis=0,return_counts=True)
    need((counts==2).all() and len(np.unique(pairs,axis=0))==len(pairs),
         'Need a consistently wound closed mesh')
    o = p.min(0)-np.array([3.17,3.27819,3.39531])*step
    q = (p-o)/step
    size = np.ceil(q.max(0))+4
    need(size.prod()<=16000000,'Choose a coarser grid')
    hits = np.zeros(tuple(size.astype(int)),dtype=np.int32)
    # Chunked barycentric intersections on the YZ projection of each triangle.
    def cast(faces):
        v = q[faces]
        low = np.ceil(v[:,:,1:].min(1)).astype(int)
        extent = (np.floor(v[:,:,1:].max(1)).astype(int)-low+1).clip(min=0)
        counts = extent.prod(1)
        if counts.sum()>1000000 and len(faces)>1:
            cast(faces[:len(faces)//2])
            cast(faces[len(faces)//2:])
            return
        ids = np.repeat(np.arange(len(v)),counts)
        offsets = np.arange(len(ids))-np.repeat(counts.cumsum()-counts,counts)
        j,k = np.divmod(offsets,extent[ids,1])+low[ids].T
        a,b,c = v[ids].transpose(1,0,2)
        b,c = b-a,c-a
        det = b[:,1]*c[:,2]-c[:,1]*b[:,2]
        good = abs(det)>1e-12
        det[~good]=1
        u = ((j-a[:,1])*c[:,2]-(k-a[:,2])*c[:,1])/det
        w = ((k-a[:,2])*b[:,1]-(j-a[:,1])*b[:,2])/det
        good &= (u>=0)&(w>=0)&(u+w<=1)
        x = np.ceil(a[:,0]+u*b[:,0]+w*c[:,0]).astype(int)
        np.add.at(hits,(x[good],j[good],k[good]),1)
    cast(f)
    need(not (hits.sum(0)%2).any(),'Ambiguous ray parity. Inspect mesh or change spacing')
    solid = hits.cumsum(0)%2==1
    need(solid.any(),'No resolved interior')
    field = nd.distance_transform_edt(~solid)-nd.distance_transform_edt(solid)
    return (field-.5*np.sign(field)).astype('f')*step,o


def convert(kind,source,folder,spacing=None,units=None):
    folder.mkdir(parents=True,exist_ok=False)
    report = dict(kind=kind,source=sha(source))
    if kind=='mesh-to-sdf':
        need(spacing is not None and units,'Supply --spacing and --units')
        p,f = read_obj(source)
        d,o = mesh_field(p,f,spacing)
        np.savez_compressed(folder/'field.npz',distance=d,origin=o,spacing=spacing,units=units)
        report.update(units=units,spacing=spacing,
                      p95_surface_error=float(np.percentile(abs(sample(d,p,o,spacing)),95)))
    elif kind=='sdf-to-mesh':
        with np.load(source) as field:
            d,o,s = field['distance'],field['origin'],float(field['spacing'])
            need(d.ndim==3 and np.isfinite(d).all() and s>0 and o.shape==(3,),'Invalid field')
            p,f = extract(d,o,s)
            obj(folder/'surface.obj',p,f)
            v,t = read_obj(folder/'surface.obj')
            need(np.allclose(p,v) and np.array_equal(f,t),'Failed OBJ verification')
            report.update(units=str(field['units']),vertices=len(v),triangles=len(t),
                          p95_field_residual=float(np.percentile(abs(sample(d,v,o,s)),95)))
    elif kind=='splat-to-points':
        p,rgb,_,_ = read_gaussian(source)
        ply(folder/'points.ply',p,np.rint(rgb).astype('uint8'))
        report.update(points=len(p),loss='opacity, extent and blending discarded')
    else:
        raise ValueError('Unknown conversion')
    report['outputs']=evidence(folder)
    save(folder/'report.json',report)
    return report


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('kind',choices=['mesh-to-sdf','sdf-to-mesh','splat-to-points'])
    cli.add_argument('source',type=Path)
    cli.add_argument('folder',type=Path)
    cli.add_argument('--spacing',type=float)
    cli.add_argument('--units')
    options = cli.parse_args()
    try:
        print(convert(**vars(options)))
    except (ValueError,KeyError,OSError) as e:
        cli.error(str(e))
