"""Reference studies and composition checks. No automated likeness verdicts."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.optimize import least_squares

from reconstruct import cameras, hull, project, read_obj, load, save, sha, need, unit


def image(path):
    return np.asarray(Image.open(path).convert('RGB'))


def mask(path):
    m = np.asarray(Image.open(path).convert('L'))>=128
    need(m.any() and not m.all(),'Need a foreground and background')
    return m


def output(path,a):
    Image.fromarray(np.clip(a,0,255).astype('uint8')).save(path)


def sdf(m):
    return nd.distance_transform_edt(~m)-nd.distance_transform_edt(m)


def iou(a,b):
    return float(np.count_nonzero(a&b)/np.count_nonzero(a|b))


def layers(rgb,m,folder):
    """Single-image hypotheses only. Never interpret shade as measured depth."""
    folder.mkdir()
    need(rgb.shape[:2]==m.shape,'Unregistered mask')
    x=rgb.astype('f')/255
    y=x@np.array([.213,.715,.072],dtype='f')
    sigma=max(1.,min(m.shape)/30)
    def smooth(a,s):
        return nd.gaussian_filter(a*m,s)/np.maximum(nd.gaussian_filter(m.astype('f'),s),1e-5)
    light=smooth(y,sigma)
    relief=smooth(y,2)-light
    depth=nd.distance_transform_edt(m)
    depth=np.sqrt(depth/depth.max())
    # Two complementary edge hypotheses: chromaticity and local luminance.
    chroma=x/(x.sum(2,keepdims=True)+.06)
    gy,gx=np.gradient(chroma,axis=(0,1))
    material=np.linalg.norm(np.hypot(gy,gx),axis=2)
    dy,dx=np.gradient(relief)
    normal=unit(np.stack([-dx*15,dy*15,np.ones_like(dx)],axis=2))
    products={'reflectance':x/(light[...,None]+.06)*.56,'lighting':light,
              'occlusion':1+np.minimum(relief,0)*3,'depth':depth,
              'normals':normal*.5+.5,'material':material*8,
              'planes':np.maximum(0,np.hypot(dx,dy)-.3*material)*16}
    for name,a in products.items():
        output(folder/(name+'.png'),255*a*(m if a.ndim==2 else m[...,None]))
    return {k:sha(folder/(k+'.png')) for k in products}


def disagreement(actual,predicted,tolerance):
    need(actual.shape==predicted.shape and predicted.any(),'Invalid projection')
    outside=np.where(predicted&~actual,sdf(actual),0)
    missing=np.where(actual&~predicted,sdf(predicted),0)
    delta=np.maximum(outside,missing)
    rgb=np.zeros(actual.shape+(3,),dtype=float)
    rgb[actual|predicted]=[46,87,87]
    rgb[delta>0]=[142,151,155]
    amount=np.clip((delta-tolerance)/max(tolerance*3,1),0,1)
    for side,colour in [(outside,[255,84,42]),(missing,[61,158,255])]:
        sel=side>tolerance
        rgb[sel]=np.array(colour)*(.5+.5*amount[sel,None])
    return rgb,dict(iou=iou(actual,predicted),tolerance_px=tolerance,
                    beyond_band_fraction=float((delta>tolerance).sum()/(actual|predicted).sum()))


def consistency(path,folder,band):
    spec,views=cameras(path)
    need(len(views)>=3 and np.isfinite(band) and 0<=band<.1,'Check number of cameras or band')
    folder.mkdir()
    report={}
    for name,v in views.items():
        # Separate cross-validation study. A previously reserved view is never
        # added to the production reconstruction or used to retune its cameras.
        train={k:dict(w,role='fit') for k,w in views.items() if k!=name}
        axes=[w['basis'][0] for w in train.values()]
        if np.linalg.matrix_rank(axes,tol=.15)<2:
            report[name]={'excluded':'insufficient independent directions'}
            continue
        d,o,s=hull(spec,train)
        p=np.argwhere(d<0)*s+o
        # Cover the projected voxel box, including oblique width and fractional pixels.
        uv,_=project(p,v)
        extent=.5*s*v['scale']*np.abs(v['basis'][:2]).sum(1)
        h,w=v['fg'].shape
        a,b=np.ceil(uv-extent).astype(int).clip([0,0],[w,h]).T
        c,e=(np.floor(uv+extent).astype(int)+1).clip([0,0],[w,h]).T
        spans=np.zeros((h+1,w+1),np.int32)
        for yy,xx,sign in ((b,a,1),(e,c,1),(b,c,-1),(e,a,-1)):
            np.add.at(spans,(yy,xx),sign)
        pred=spans.cumsum(0).cumsum(1)[:-1,:-1]>0
        h=np.ptp(np.where(v['fg'])[0])+1
        rgb,stats=disagreement(v['fg'],pred,float(h*band))
        dest=folder/(name+'.png')
        output(dest,rgb)
        report[name]=dict(stats,sha256=sha(dest),fit=list(train))
    return report


def study(config,folder):
    spec=load(config)
    folder.mkdir(parents=True,exist_ok=False)
    need(spec['views'] and set(spec['canonical'])<=set(spec['views']) and spec['canonical'],
         'Declare canonical views')
    data={'config':sha(config),'views':{},'projections':{}}
    for k,row in spec['views'].items():
        need(k.replace('-','').replace('_','').isalnum(),'Invalid name')
        src,matte=[config.parent/row[key] for key in ('image','mask')]
        data['views'][k]=dict(image=sha(src),mask=sha(matte),layers=layers(image(src),mask(matte),folder/k))
    if 'cameras' in spec:
        path=config.parent/spec['cameras']
        for key,v in cameras(path)[1].items():
            need(key in data['views'] and all(v[a]==data['views'][key][a] for a in ('image','mask')),
                 'Camera source mismatch')
        data['cameras']=sha(path)
        data['projections']=consistency(path,folder/'projections',spec['band_fraction'])
    save(folder/'report.json',data)
    return data


def solve(ref,model,limit,zoom,fit=None,test=None):
    """Differentiable inverse sampling of signed silhouettes, three global camera DOF."""
    need(ref.shape==model.shape and 0<limit and np.isfinite(limit) and 0<zoom<.25,'Check camera bounds')
    h,w=ref.shape
    fit=np.ones_like(ref) if fit is None else fit
    if test is not None:
        need(not (test&fit).any() and (test&ref).any(),'Invalid holdout')
    target,source=sdf(ref),sdf(model)
    rows,cols=np.where(fit & (abs(target)<3))
    need(len(rows)>=12,'Too few fitting samples')
    xy=np.stack([rows,cols])
    centre=(np.array([h,w])-1)[:,None]*.5
    def evaluate(params,q):
        dx,dy,z=params
        local=(q-centre-np.array([[dy],[dx]]))/(1+z)+centre
        return (1+z)*nd.map_coordinates(source,local,order=1,mode='constant',cval=max(h,w))
    def residual(params):
        return evaluate(params,xy)-target[rows,cols]
    bounds=np.array([limit,limit,zoom])
    opt=least_squares(residual,[0.,0.,0.],bounds=(-bounds,bounds),loss='soft_l1',f_scale=2)
    need(opt.success,'Camera solve failed')
    warped=evaluate(opt.x,np.indices(ref.shape).reshape(2,-1)).reshape(ref.shape)<0
    result=dict(dx_px=float(opt.x[0]),dy_px=float(opt.x[1]),scale=float(1+opt.x[2]),
                at_bound=bool(np.any(abs(opt.x)>.995*bounds)))
    for k,m in [('fit',fit),('test',test)]:
        if m is not None:
            result[k]=dict(before=iou(ref&m,model&m),after=iou(ref&m,warped&m))
    return result,warped


def sections(field,mesh,levels,band,folder):
    need(band>0 and levels,'Declare section heights and uncertainty')
    folder.mkdir(parents=True,exist_ok=False)
    p,f=read_obj(mesh)
    with np.load(field) as src:
        d,o,s=src['distance'],src['origin'],float(src['spacing'])
        report=dict(units=str(src['units']),field=sha(field),mesh=sha(mesh),band=band,sections={})
    low,high=p[f,1].min(1),p[f,1].max(1)
    for name,z in levels.items():
        need(name.replace('-','').replace('_','').isalnum(),'Invalid section')
        i=round((z-o[1])/s)
        need(0<i<d.shape[1]-1,'Section outside grid')
        y=o[1]+i*s
        plane=d[:,i,:].T
        a=p[f[(low<=y)&(high>y)]]
        b=np.roll(a,-1,axis=1)
        cross=(a[:,:,1]>y)!=(b[:,:,1]>y)
        a,b=a[cross],b[cross]
        need(len(a)>0 and (plane<0).any(),'No common section')
        verts=a+(b-a)*((y-a[:,1])/(b[:,1]-a[:,1]))[:,None]
        coords=(verts[:,[0,2]]-o[[0,2]])/s
        canvas=np.zeros((*plane.shape,3),dtype='uint8')+[14,23,33]
        canvas[abs(plane)<=band]=[30,75,79]
        canvas[abs(plane)<s]=[71,222,202]
        im=Image.fromarray(canvas.astype('uint8')).resize((plane.shape[1]*5,plane.shape[0]*5),Image.Resampling.NEAREST)
        draw=ImageDraw.Draw(im)
        for segment in (coords*5+2).reshape(-1,4):
            draw.line(tuple(segment),fill='#ffad52',width=2)
        im.save(folder/(name+'.png'))
        report['sections'][name]=dict(height=float(y),segments=len(a)//2,
            extent_model=np.ptp(verts[:,[0,2]],axis=0).tolist(),
            extent_hull=(s*(np.ptp(np.argwhere(plane<0),axis=0)[::-1]+1)).tolist())
    save(folder/'report.json',report)
    return report


def regression(before,after,regions):
    need(before.shape==after.shape and regions,'Invalid comparison')
    changes=np.max(abs(before.astype(float)-after),axis=2)
    data={}
    for k,v in regions.items():
        l,t,r,b=v['box']
        need(0<=l<r<=changes.shape[1] and 0<=t<b<=changes.shape[0] and
             0<=v['pixel_limit']<=255 and 0<=v['fraction_limit']<=1,'Invalid region')
        delta=changes[t:b,l:r]
        fraction=float((delta>v['pixel_limit']).mean())
        data[k]=dict(fraction=fraction,mean=float(delta.mean()),recheck=fraction>v['fraction_limit'])
    return data


def compare(config,folder):
    spec=load(config)
    folder.mkdir(parents=True,exist_ok=False)
    data={'config':sha(config),'views':{}}
    for k,v in spec['views'].items():
        need(k.replace('-','').replace('_','').isalnum(),'Invalid name')
        files=[config.parent/v[a] for a in ('reference_mask','candidate_mask','before','after')]
        ref,model=map(mask,files[:2])
        need(0<v['split']<1 and v['regions'],'Choose a split and named regions')
        test=np.indices(ref.shape)[0]>=int(ref.shape[0]*v['split'])
        result,aligned=solve(ref,model,v['limit_px'],v['zoom'],~test,test)
        output(folder/(k+'.png'),disagreement(ref,aligned,2)[0])
        drift=regression(image(files[2]),image(files[3]),v['regions'])
        data['views'][k]=dict(camera=result,regions=drift,inputs=list(map(sha,files)))
    save(folder/'report.json',data)
    return data


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode',choices=['study','sections','compare'])
    cli.add_argument('config',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    if args.mode=='sections':
        cfg=load(args.config)
        sections(args.config.parent/cfg['field'],args.config.parent/cfg['mesh'],
                 cfg['levels'],cfg['band'],args.output)
    else:
        (study if args.mode=='study' else compare)(args.config,args.output)
