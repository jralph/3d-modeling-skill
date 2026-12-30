"""Orthographic silhouette reconstruction. All coordinates use the supplied world units."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')


def load(path):
    return json.loads(path.read_text())


def cameras(path):
    spec = load(path)
    views = {}
    for key, item in spec['views'].items():
        need(key.replace('-','').replace('_','').isalnum(), 'Invalid camera ID')
        image, mask = [path.parent/item[k] for k in ('image','mask')]
        rgb = np.asarray(Image.open(image).convert('RGB'))
        fg = np.asarray(Image.open(mask).convert('L')) >= 128
        need(fg.shape == rgb.shape[:2] and fg.any() and not fg.all(), 'Invalid mask '+key)
        yaw = np.radians(item['yaw'])
        c,s = np.cos(yaw),np.sin(yaw)
        # Rows are image right, image up, towards camera. Positive yaw looks from -X.
        basis = np.array([[c,0,s],[0,1,0],[-s,0,c]])
        centre = np.asarray(item['centre_px'],float)
        scale = float(item['pixels_per_unit'])
        need(centre.shape==(2,) and np.isfinite(centre).all() and np.isfinite(yaw)
             and np.isfinite(scale) and scale>0 and item['role'] in ('fit','holdout'), 'Camera '+key)
        views[key] = dict(basis=basis, centre=centre, scale=scale, fg=fg, rgb=rgb,
                          role=item['role'], image=sha(image), mask=sha(mask))
    fit = [v for v in views.values() if v['role']=='fit']
    need(len(fit)>=2 and len(fit)<len(views),'Need fit views and a holdout')
    need(np.linalg.matrix_rank([v['basis'][0] for v in fit],tol=.15)>=2,'Insufficient baseline')
    for v in views.values():
        if v['role']=='holdout':
            need(all(v['image']!=a['image'] and v['mask']!=a['mask'] and
                     np.dot(v['basis'][2],a['basis'][2])<.999 for a in fit),'Repeated holdout')
    return spec,views


def project(p, v):
    uvw = p @ v['basis'].T
    uv = uvw[...,:2]*[v['scale'],-v['scale']]+v['centre']
    return uv,uvw[...,2]


def indices(p, v):
    uv,z = project(p,v)
    x,y = np.rint(uv).astype(int).T
    h,w = v['fg'].shape
    return x.clip(0,w-1),y.clip(0,h-1),z,(x>=0)&(x<w)&(y>=0)&(y<h)


def hull(spec, views):
    box = np.array(spec['bounds'],float)
    step = float(spec['spacing'])
    need(box.shape==(2,3) and np.isfinite(box).all() and (box[1]>box[0]).all()
         and np.isfinite(step) and step>0 and spec['units'].strip(),'Bad grid')
    size = np.ceil((box[1]-box[0])/step)+1
    need(size.prod()<=16000000 and min(size)>=4,'Use a smaller bounded grid')
    shape = tuple(size.astype(int))
    occupied = np.ones(shape,bool)
    fit = [v for v in views.values() if v['role']=='fit']
    for i in range(shape[0]):
        yz = np.indices(shape[1:]).reshape(2,-1).T
        xyz = np.column_stack((np.full(len(yz),i),yz))*step+box[0]
        for v in fit:
            x,y,_,ok = indices(xyz,v)
            occupied[i] &= (ok & v['fg'][y,x]).reshape(shape[1:])
    need(occupied.any(),'Empty hull. Check registration')
    for a in range(3):
        need(not occupied.take([0,-1],axis=a).any(),'Clipped hull. Expand bounds or check masks')
    # Half-cell boundary correction to the sampled Euclidean distance transform.
    d = nd.distance_transform_edt(~occupied)-nd.distance_transform_edt(occupied)
    return (d-.5*np.sign(d)).astype('f')*step,box[0],step


def extract(d, origin, step):
    """Consistent six-tetrahedron subdivision. Share every crossing by grid edge."""
    from itertools import permutations
    need(not (d==0).any(),'Shift exact zero samples off grid vertices')
    inside = d<0
    need(all(not inside.take([0,-1],axis=i).any() for i in range(3)),'Open boundary')
    active = np.argwhere(nd.maximum_filter(inside,2,origin=-1) != nd.minimum_filter(inside,2,origin=-1))
    need(len(active)>0,'No isosurface')
    strides = np.array([d.shape[1]*d.shape[2],d.shape[2],1])
    offsets = np.eye(3,dtype=int)
    flat = d.ravel()
    faces = []
    for perm in permutations(range(3)):
        corner = np.vstack(([0,0,0],offsets[list(perm)].cumsum(0)))
        ids = (active@strides)[:,None]+corner@strides
        codes = (flat[ids]<0)@np.array([1,2,4,8])
        for code in range(1,15):
            rows = ids[codes==code]
            if not len(rows):
                continue
            neg = [i for i in range(4) if code>>i&1]
            pos = [i for i in range(4) if i not in neg]
            edges = [(i,j) for i in neg for j in pos]
            # Boundary order for a two-by-two crossing.
            if len(edges)==4:
                edges[2],edges[3]=edges[3],edges[2]
            mid = corner[edges].mean(1)
            outward = corner[pos].mean(0)-corner[neg].mean(0)
            if np.dot(np.cross(mid[1]-mid[0],mid[2]-mid[0]),outward)<0:
                edges.reverse()
            order = [0,1,2] if len(edges)==3 else [0,1,2,0,2,3]
            faces.append(rows[:,np.array(edges)[order]].reshape(-1,2))
    keys = np.concatenate(faces)
    unique,inv = np.unique(keys[:,0]*np.int64(d.size)+keys[:,1],return_inverse=True)
    a,b = np.divmod(unique,d.size)
    p = np.stack(np.unravel_index(a,d.shape),axis=1)
    q = np.stack(np.unravel_index(b,d.shape),axis=1)
    t = flat[a]/(flat[a]-flat[b])
    return origin+step*(p+(q-p)*t[:,None]),inv.reshape(-1,3)


def unit(a):
    return a/np.maximum(1e-10,np.linalg.norm(a,axis=-1,keepdims=True))


def sample(grid, xyz, origin, step):
    return nd.map_coordinates(grid,((xyz-origin)/step).T,order=1,mode='nearest')


def differential(d,xyz,origin,step):
    smooth = nd.gaussian_filter(d,1.25)
    g = np.gradient(smooth,step)
    mag = np.maximum(1e-6,np.sqrt(sum(x*x for x in g)))
    n = [x/mag for x in g]
    curvature = sum(np.gradient(x,step,axis=i) for i,x in enumerate(n))
    return unit(np.stack([sample(x,xyz,origin,step) for x in n],axis=1)),sample(curvature,xyz,origin,step)


def colours(p,n,views,step):
    colour = np.zeros_like(p)
    weight = np.zeros(len(p))
    support = np.zeros(len(p),int)
    for v in views.values():
        if v['role']!='fit':
            continue
        x,y,z,ok = indices(p,v)
        depth = np.full(v['fg'].shape,-np.inf)
        np.maximum.at(depth,(y[ok],x[ok]),z[ok])
        closest = nd.maximum_filter(depth,size=max(3,2*round(step*v['scale'])+1))
        cosine = n@v['basis'][2]
        see = ok & v['fg'][y,x] & (cosine>.12) & (z>=closest[y,x]-3*step)
        weights = np.maximum(cosine,0)**5*see
        support += see
        colour += v['rgb'][y,x]*weights[:,None]
        weight += weights
    rgb = np.full_like(p,127.)
    np.divide(colour,weight[:,None],out=rgb,where=weight[:,None]>0)
    return rgb.clip(0,255).round().astype('uint8'),support


def obj(path,p,f):
    with path.open('w') as out:
        np.savetxt(out,p,'v %.9g %.9g %.9g')
        np.savetxt(out,f+1,'f %d %d %d')


def read_obj(path):
    p,f = [],[]
    with path.open() as stream:
        for line in stream:
            parts = line.split()
            if parts[:1]==['v']:
                p.append(list(map(float,parts[1:4])))
            if parts[:1]==['f']:
                need(len(parts)==4,'Triangulate the evaluated OBJ first')
                f.append([int(x.split('/')[0])-1 for x in parts[1:]])
    p,f = np.asarray(p),np.asarray(f)
    need(p.ndim==2 and p.shape[1]==3 and np.isfinite(p).all() and f.size and
         f.min()>=0 and f.max()<len(p),'Invalid OBJ')
    return p,f


def ply(path,p,rgb,f=None):
    with path.open('wb') as out:
        header = ('ply\nformat binary_little_endian 1.0\nelement vertex %d\n'%len(p)+
                  ''.join('property float '+k+'\n' for k in 'xyz')+
                  ''.join('property uchar '+k+'\n' for k in ['red','green','blue']))
        if f is not None:
            header += 'element face %d\nproperty list uchar int vertex_indices\n'%len(f)
        out.write((header+'end_header\n').encode())
        records = np.empty(len(p),dtype=[('p','<f4',3),('c','u1',3)])
        records['p'],records['c'] = p,rgb
        records.tofile(out)
        if f is not None:
            rows = np.empty(len(f),dtype=[('n','u1'),('f','<i4',3)])
            rows['n'],rows['f'] = 3,f
            rows.tofile(out)


FIELDS = 'x y z nx ny nz f_dc_0 f_dc_1 f_dc_2 opacity scale_0 scale_1 scale_2 rot_0 rot_1 rot_2 rot_3'.split()


def gaussian(path,p,rgb,sigma):
    # Degree-zero 3DGS. Isotropic kernels need no learned rotation.
    a = np.zeros((len(p),17),'<f4')
    a[:,:3],a[:,6:9] = p,(rgb/255-.5)/.28209479177387814
    a[:,9],a[:,10:13],a[:,13] = np.log(4),np.log(sigma),1
    with path.open('wb') as out:
        header = 'ply\nformat binary_little_endian 1.0\nelement vertex %d\n'%len(p)
        out.write((header+''.join('property float '+k+'\n' for k in FIELDS)+'end_header\n').encode())
        a.tofile(out)


def read_gaussian(path):
    with path.open('rb') as src:
        need(src.readline()==b'ply\n' and src.readline()==b'format binary_little_endian 1.0\n','Format')
        count = int(src.readline().split()[-1])
        for key in FIELDS:
            need(src.readline().decode().strip()=='property float '+key,'Unexpected Gaussian schema')
        need(src.readline()==b'end_header\n','Invalid header')
        a = np.fromfile(src,'<f4').reshape(count,17)
    need(count>0 and np.isfinite(a).all() and np.all(a[:,10:13]==a[:,10:11]),'Expected isotropic splats')
    return a[:,:3],((a[:,6:9]*.28209479177387814+.5)*255).clip(0,255),np.exp(a[:,10]),1/(1+np.exp(-a[:,9]))


def render(splats,v):
    """Front-to-back alpha compositing, truncated to three standard deviations."""
    p,rgb,sigma,opacity = splats
    uv,z = project(p,v)
    h,w = v['fg'].shape
    sigma = sigma*v['scale']
    r = int(np.ceil(sigma.max()*3))
    need(0<r<=32,'Adjust pixel footprint')
    out = np.zeros((h*w,3))
    trans = np.ones(h*w)
    offsets = np.indices((2*r+1,2*r+1)).reshape(2,-1).T-r
    order = np.argsort(-z,kind='stable')
    for start in range(0,len(p),1024):
        ids = order[start:start+1024]
        pts = uv[ids,None,:]
        pixel = np.rint(pts).astype(int)+offsets
        x,y = pixel.transpose(2,0,1)
        dist = ((pixel-pts)**2).sum(2)/sigma[ids,None]**2
        valid = (dist<=9)&(x>=0)&(x<w)&(y>=0)&(y<h)
        i,j = np.nonzero(valid)
        if not len(i):
            continue
        idx = (y*w+x)[i,j]
        sort = np.argsort(idx,kind='stable')
        idx,i,j = idx[sort],i[sort],j[sort]
        alpha = opacity[ids[i]]*np.exp(-.5*dist[i,j])
        first = np.r_[0,np.flatnonzero(np.diff(idx))+1]
        prefix = np.r_[0,np.cumsum(np.log1p(-alpha))]
        run = np.repeat(prefix[first],np.diff(np.r_[first,len(i)]))
        weights = alpha*np.exp(prefix[:-1]-run)
        pixels = idx[first]
        out[pixels] += trans[pixels,None]*np.add.reduceat(rgb[ids[i]]*weights[:,None],first,axis=0)
        trans[pixels] *= np.exp(np.diff(prefix[np.r_[first,len(i)]]))
    return (out+trans[:,None]*[19,25,34]).reshape(h,w,3).clip(0,255).astype('uint8'),1-trans.reshape(h,w)


def evidence(folder):
    return {p.name:sha(p) for p in sorted(folder.iterdir()) if p.is_file() and p.name!='report.json'}


def build(path,folder):
    spec,views = cameras(path)
    d,o,s = hull(spec,views)
    folder.mkdir(parents=True,exist_ok=False)
    np.savez_compressed(folder/'field.npz',distance=d,origin=o,spacing=s,units=spec['units'])
    p,f = extract(d,o,s)
    obj(folder/'surface.obj',p,f)
    p2,f2 = read_obj(folder/'surface.obj')
    need(np.array_equal(f,f2) and np.allclose(p,p2),'OBJ round trip')
    n,_ = differential(d,p,o,s)
    rgb,support = colours(p,n,views,s)
    # Keep one splat per local bin to avoid oversampling tetrahedron diagonals.
    _,chosen = np.unique(np.rint((p-o)/s).astype(int),axis=0,return_index=True)
    gaussian(folder/'gaussians.ply',p[chosen],rgb[chosen],s*.65)
    splats = read_gaussian(folder/'gaussians.ply')
    need(np.allclose(p[chosen],splats[0],atol=1e-6) and np.allclose(rgb[chosen],splats[1],atol=.01),'PLY round trip')
    edges = np.sort(f[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1)
    counts = np.unique(edges,axis=0,return_counts=True)[1]
    report = dict(kind='reference',method='silhouette hull and projected DC Gaussian splats',
                  config=sha(path),views={},units=spec['units'],spacing=s,vertices=len(p),triangles=len(f),splats=len(chosen),
                  irregular_edges=int((counts!=2).sum()),uncoloured_fraction=float((support==0).mean()),
                  p95_abs_zero_error=float(np.percentile(abs(sample(d,p2,o,s)),95)),
                  splat_position_max_error=float(np.linalg.norm(p[chosen]-splats[0],axis=1).max()))
    conflicts = np.zeros(len(p),bool)
    for k,v in views.items():
        im,alpha = render(splats,v)
        pred,actual = alpha>=.5,v['fg']
        both = pred&actual
        delta = np.abs(im.astype(float)-v['rgb'])
        m = float(both.sum()/(pred|actual).sum())
        report['views'][k] = dict(role=v['role'],image=v['image'],mask=v['mask'],iou=m,
                                   mae_rgb=float(delta[both].mean()) if both.any() else None)
        diff = np.zeros_like(im)
        diff[both],diff[pred&~actual],diff[actual&~pred] = [65,146,124],[246,80,48],[57,142,255]
        Image.fromarray(im).save(folder/(k+'-splat.png'))
        Image.fromarray(diff).save(folder/(k+'-overlap.png'))
        if v['role']=='holdout':
            x,y,_,ok = indices(p,v)
            conflicts |= ~ok | ~actual[y,x]
    # Held-out evidence only labels uncertainty. It must never reshape or colour the reconstruction.
    confidence = np.where(conflicts,0,np.minimum(support,2))
    ply(folder/'support.ply',p,np.array([[115,115,125],[235,176,52],[53,193,163]])[confidence],f)
    np.savez_compressed(folder/'support.npz',points=p,confidence=confidence,conflicts=conflicts)
    report['support_counts'] = np.bincount(confidence,minlength=3).tolist()
    report['outputs'] = evidence(folder)
    save(folder/'report.json',report)
    return report


def signed_colours(delta,scale,good):
    t = np.clip(delta/scale,-1,1)
    a = np.array([[126,45,200],[50,137,255],[54,197,122],[255,166,43],[245,48,49]])
    rgb = np.stack([np.interp(t,np.linspace(-1,1,5),channel) for channel in a.T],axis=1)
    rgb[~good] = [117,122,133]
    return rgb.astype('uint8')


def mesh_differential(p,f):
    a,b,c = p[f].transpose(1,0,2)
    normal = np.cross(b-a,c-a)
    n = np.zeros_like(p)
    for idx in f.T:
        np.add.at(n,idx,normal)
    n = unit(n)
    edges = f[:,[0,1,1,2,2,0]].reshape(-1,2)
    i,j = edges.T
    num = np.sum((n[j]-n[i])*(p[j]-p[i]),axis=1)
    den = np.sum((p[j]-p[i])**2,axis=1)
    def total(vals):
        return sum(np.bincount(idx,vals,minlength=len(p)) for idx in (i,j))
    return n,2*total(num)/np.maximum(total(den),1e-12)


def review(folder,mesh,out):
    from scipy.spatial import cKDTree
    base = load(folder/'report.json')
    need(base['outputs']==evidence(folder),'Changed reference reconstruction')
    p,f = read_obj(mesh)
    with np.load(folder/'field.npz') as field:
        d,o,s = field['distance'],field['origin'],float(field['spacing'])
    with np.load(folder/'support.npz') as record:
        _,ids = cKDTree(record['points']).query(p)
        confidence = record['confidence'][ids]
    inside = ((p>=o)&(p<=o+(np.array(d.shape)-1)*s)).all(1)
    distance = sample(d,p,o,s)
    target_n,target_c = differential(d,p,o,s)
    n,c = mesh_differential(p,f)
    normal = np.degrees(np.arccos(np.sum(n*target_n,axis=1).clip(-1,1)))
    curvature = c-target_c
    good = inside & (confidence>=2)
    local = good & (abs(distance)<=3*s) & (np.linalg.norm(n,axis=1)>.9) & (np.linalg.norm(target_n,axis=1)>.9)
    out.mkdir(parents=True,exist_ok=False)
    report = dict(kind='review',reference=sha(folder/'report.json'),mesh=sha(mesh),
                  units=base['units'],vertices=len(p),outside_grid=int((~inside).sum()),metrics={})
    for key,val,scale,keep in [('distance',distance,5*s,good),('normal_deg',normal,90,local),
                               ('curvature_proxy',curvature,1/s,local)]:
        ply(out/(key+'.ply'),p,signed_colours(val,scale,keep),f)
        report['metrics'][key]=dict(eligible=int(keep.sum()),colour_limit=scale,
            p95_absolute=float(np.percentile(abs(val[keep]),95)) if keep.any() else None)
    np.savez_compressed(out/'samples.npz',distance=distance,normal_deg=normal,curvature_proxy=curvature,
                        distance_valid=good,differential_valid=local)
    report['outputs']=evidence(out)
    save(out/'report.json',report)
    return report


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest='cmd',required=True)
    for name,args in [('build',['config','output']),('review',['target','obj','output'])]:
        cmd = cmds.add_parser(name)
        for arg in args:
            cmd.add_argument(arg,type=Path)
    a = parser.parse_args()
    try:
        res = build(a.config,a.output) if a.cmd=='build' else review(a.target,a.obj,a.output)
        print(json.dumps({k:v for k,v in res.items() if k!='outputs'},indent=2))
    except (ValueError,OSError,KeyError,TypeError) as error:
        parser.error(str(error))
