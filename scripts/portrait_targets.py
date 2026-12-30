"""Reproducible portrait priors. Inputs are annotations, never measured depth."""
from pathlib import Path
import argparse
import json
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from PIL import Image,ImageDraw
from reconstruct import need,sha,save


def envelope(inner,outer):
    """Signed 2D extensions in common calibrated units, not 3D volume."""
    a,b=np.asarray(inner,float),np.asarray(outer,float)
    need(a.shape==b.shape and a.ndim==1 and len(a)>=3 and np.isfinite([a,b]).all()
         and (a>0).all() and (b>0).all(),'Invalid radial samples')
    return (b-a).tolist()


def fields(shape,anchors):
    p=np.asarray(anchors,float)
    h,w=shape
    need(p.ndim==2 and p.shape[1]==3 and len(p)>=3 and np.isfinite(p).all()
         and (p[:,:2]>=0).all() and (p[:,:2]<[w,h]).all()
         and len(np.unique(p[:,:2],axis=0))==len(p)
         and np.linalg.matrix_rank(p[:,:2]-p[0,:2])==2,'Invalid depth controls')
    y,x=np.mgrid[:h,:w]
    z=LinearNDInterpolator(p[:,:2],p[:,2])(x,y)
    dy,dx=np.gradient(z)
    n=np.stack([-dx,dy,np.ones_like(z)],axis=-1)
    valid=np.isfinite(n).all(axis=-1)&np.isfinite(z)
    need(valid.sum()>0,'No supported surface')
    n[~valid]=0
    n[valid]/=np.linalg.norm(n[valid],axis=1)[:,None]
    return z,n,valid


def produce(config):
    cfg=json.loads(config.read_text())
    image=config.parent/cfg['image']
    with Image.open(image) as im:
        w,h=im.size
    z,n,v=fields((h,w),cfg['anchors'])
    lo,hi=cfg['range']
    need(np.isfinite([lo,hi]).all() and lo<hi,'Invalid depth range')
    depth=np.where(v,1+254*np.clip((z-lo)/(hi-lo),0,1),0)
    normal=np.where(v[:,:,None],127.5*(n+1),0)
    planes=Image.new('RGB',(w,h))
    draw=ImageDraw.Draw(planes)
    need(cfg['planes'] and cfg['confidence'].strip(),'Missing regional evidence')
    for i,(key,poly) in enumerate(cfg['planes'].items()):
        need(key.strip() and len(poly)>=3 and all(0<=x<w and 0<=y<h for x,y in poly),
             'Invalid plane polygon')
        draw.polygon([tuple(x) for x in poly],fill=tuple(65+(i*m)%185 for m in (67,101,149)),outline='white')
    report=dict(kind='inferred',config=sha(config),image=sha(image),supported=int(v.sum()),
                confidence=cfg['confidence'],regions=list(cfg['planes']))
    if 'rays' in cfg:
        rays=cfg['rays']
        need(all(len(r)==3 for r in rays) and len({r[0] for r in rays})==len(rays) and all(0<=r[0]<360 for r in rays),
             'Repeated or invalid angle')
        report['extension']=envelope([r[1] for r in rays],[r[2] for r in rays])
    return report,dict(depth=Image.fromarray(depth.astype('uint8')),normals=Image.fromarray(normal.astype('uint8')),
                       support=Image.fromarray(v.astype('uint8')*255),planes=planes)


def run(config,out,verify=False):
    result,images=produce(config)
    if verify:
        need(result==json.loads((out/'target.json').read_text()),'Stale portrait target')
        for k,img in images.items():
            with Image.open(out/(k+'.png')) as saved:
                need(saved.mode==img.mode and saved.size==img.size and saved.tobytes()==img.tobytes(),
                     'Changed portrait map '+k)
    else:
        out.mkdir(parents=True,exist_ok=False)
        save(out/'target.json',result)
        for k,img in images.items():
            img.save(out/(k+'.png'))
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('config',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--verify',action='store_true')
    args=p.parse_args()
    run(args.config,args.output,args.verify)
