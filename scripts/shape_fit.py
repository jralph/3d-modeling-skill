"""Fit bounded 3D deformation modes to relative screen-space anchors. No mesh overwrites."""
import argparse
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

from reconstruct import load, need, save, sha


def normal(p, f):
    a,b,c = p[f].transpose(1,0,2)
    return np.cross(b-a,c-a)


def inspect(p, q, f, caps, limits):
    displacement=np.linalg.norm(q-p,axis=1)
    a,b=normal(p,f),normal(q,f)
    area=np.linalg.norm(a,axis=1)
    changed=(displacement[f]>1e-9).any(axis=1)
    valid=(area>1e-10)&changed
    ratio=np.linalg.norm(b[valid],axis=1)/area[valid]
    dot=(a[valid]*b[valid]).sum(axis=1)
    edges=f[changed][:,[0,1,1,2,2,0]].reshape(-1,2)
    u,v=edges.T
    base=np.linalg.norm(p[u]-p[v],axis=1)
    scale=np.linalg.norm(q[u]-q[v],axis=1)[base>1e-8]/base[base>1e-8]
    result=dict(moved=int((displacement>1e-9).sum()),maximum=float(displacement.max()),
                locked_moved=int(((caps==0)&(displacement>1e-9)).sum()),
                flips=int((dot<=0).sum()),min_area_ratio=float(ratio.min(initial=1)),
                min_edge_ratio=float(scale.min(initial=1)),max_edge_ratio=float(scale.max(initial=1)),
                preexisting_degenerate_touched=int((changed & ~valid).sum()))
    ok=(not result['flips'] and not result['locked_moved'] and np.all(displacement<=caps+1e-8)
        and result['min_area_ratio']>=limits['min_area_ratio']
        and result['min_edge_ratio']>=limits['min_edge_ratio']
        and result['max_edge_ratio']<=limits['max_edge_ratio'])
    return bool(ok),result


def solve(config,folder):
    cfg=load(config)
    src=config.parent/cfg['mesh']
    with np.load(src,allow_pickle=False) as mesh:
        p,f,modes,caps=[mesh[k] for k in ('positions','triangles','modes','caps')]
    names=list(cfg['bounds'])
    bounds=np.array(list(cfg['bounds'].values()),float)
    need(len(names)>0 and bounds.shape==(len(names),2) and np.isfinite(bounds).all() and
         (bounds[:,0]<=0).all() and (bounds[:,1]>=0).all() and (bounds[:,0]<bounds[:,1]).all(),'Bounds must contain zero')
    need(p.ndim==2 and p.shape[1]==3 and len(p)>0 and f.ndim==2 and f.shape[1]==3 and
         f.dtype.kind in 'iu' and f.size and f.min()>=0 and f.max()<len(p) and
         modes.shape==(len(names),*p.shape) and caps.shape==(len(p),) and (caps>=0).all()
         and all(np.isfinite(a).all() for a in (p,modes,caps)),'Invalid displacement basis')
    need(not np.any(modes[:,caps==0]),'A deformation touches a protected vertex')
    limits=cfg['limits']
    need(0<limits['min_area_ratio']<=1 and 0<limits['min_edge_ratio']<=1<=limits['max_edge_ratio']
         and cfg['regularisation']>0 and cfg['holdout_slack_px']>=0,'Invalid limits')
    views=cfg['views']
    labels,base,rows,targets,tol,weights,train=[],[],[],[],[],[],[]
    directions={"fit":[], "test":[]}
    def anchor(key):
        ids=np.asarray(cfg['anchors'][key])
        need(ids.ndim==1 and ids.dtype.kind in 'iu' and len(ids)>0 and ids.min()>=0 and ids.max()<len(p),'Invalid anchor')
        return p[ids].mean(0),modes[:,ids].mean(1)
    for obs in cfg['observations']:
        v=views[obs['view']]
        proj=np.asarray(v['projection'],float)
        need(v['role'] in ('fit','test') and proj.shape==(2,3) and np.isfinite(proj).all()
             and np.linalg.matrix_rank(proj)==2,'Invalid affine camera')
        optical=np.cross(*proj)
        directions[v['role']].append(optical/np.linalg.norm(optical))
        direction=proj[{'x':0,'y':1}[obs['axis']]]
        a,da=anchor(obs['a'])
        b,db=anchor(obs['b'])
        base.append(float((a-b)@direction))
        rows.append((da-db)@direction)
        labels.append(obs['name'])
        train.append(v['role']=='fit')
        targets.append(obs['target_px'])
        tol.append(obs['tolerance_px'])
        weights.append(obs.get('weight',1.))
    train=np.array(train,bool)
    base,rows,targets,tol,weights=map(lambda x:np.array(x,float),(base,rows,targets,tol,weights))
    need(train.any() and (~train).any() and len(set(labels))==len(labels) and
         np.isfinite(targets).all() and (tol>=0).all() and np.isfinite(tol).all() and
         (weights>0).all() and np.isfinite(weights).all(),'Need valid fitting and withheld observations')
    need(all(not np.allclose(a,b) for a in directions['fit'] for b in directions['test']),
         'Validation requires a distinct camera direction')
    need(np.all(np.linalg.norm(rows[train],axis=0)>1e-10),'Unconstrained control')
    def errors(params):
        delta=base+rows@params-targets
        return np.sign(delta)*np.maximum(abs(delta)-tol,0)
    span=np.max(abs(bounds),axis=1)
    def residual(params):
        return np.r_[errors(params)[train]*np.sqrt(weights[train]),params/span*cfg['regularisation']]
    zero=np.zeros(len(names))
    fit=least_squares(residual,zero,bounds=tuple(bounds.T),loss='soft_l1',f_scale=2)
    need(fit.success,'Fit failed')
    old=errors(zero)
    reasons=[]
    for step in range(13):
        values=fit.x*(.5**step)
        proposal=p+np.tensordot(values,modes,axes=1)
        ok,quality=inspect(p,proposal,f,caps,limits)
        if ok:
            break
    if not ok:
        values=zero
        proposal=p.copy()
        reasons.append('No geometrically safe step')
        _,quality=inspect(p,proposal,f,caps,limits)
    new=errors(values)
    if np.linalg.norm(new[train]*np.sqrt(weights[train]))>=np.linalg.norm(old[train]*np.sqrt(weights[train]))-1e-6:
        reasons.append('No fitting improvement')
    if (abs(new[~train])>abs(old[~train])+cfg['holdout_slack_px']).any():
        reasons.append('Withheld landmark regression')
    bound_hits=[k for k,x,(lo,hi) in zip(names,values,bounds) if min(x-lo,hi-x)<1e-5*(hi-lo)]
    if bound_hits:
        reasons.append('Parameter at limit')
    if quality['preexisting_degenerate_touched']:
        reasons.append('Degenerate source triangles affected')
    metrics={}
    for key,subset in [('fit',train),('test',~train)]:
        metrics[key]=dict(before=float(abs(old[subset]).mean()),after=float(abs(new[subset]).mean()))
    folder.mkdir(parents=True,exist_ok=False)
    np.savez_compressed(folder/'proposal.npz',positions=proposal,triangles=f)
    result=dict(status='REJECT' if reasons else 'REVIEW',reasons=reasons,config=sha(config),
        source=sha(src),output=sha(folder/'proposal.npz'),units=cfg['units'],backtracks=step,
        parameters=dict(zip(names,values.tolist())),limits_hit=bound_hits,quality=quality,
        mean_excess_px=metrics,observations={name:dict(before=float(a),after=float(b),
        target=float(t),tolerance=float(m),role='fit' if flag else 'test') for name,a,b,t,m,flag in
        zip(labels,base,base+rows@values,targets,tol,train)})
    save(folder/'report.json',result)
    return result


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('config',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    try:
        result=solve(args.config,args.output)
    except (ValueError,KeyError,OSError,TypeError) as exc:
        cli.error(str(exc))
    print(result['status'],*result['reasons'])
    if result['status']=='REJECT':
        raise SystemExit(2)


def verify(config,folder):
    """Replay from the recorded mesh and compare numeric content, not ZIP metadata."""
    from tempfile import TemporaryDirectory
    original=load(folder/'report.json')
    need(original['output']==sha(folder/'proposal.npz') and original['status']=='REVIEW',
         'Rejected or changed proposal')
    with TemporaryDirectory() as tmp:
        base=Path(tmp)/'replay'
        result=solve(config,base)
        for report in (original,result):
            report.pop('output')
        need(result==original,'Stale fit or changed observations')
        with np.load(base/'proposal.npz') as actual,np.load(folder/'proposal.npz') as saved:
            need(all(np.array_equal(actual[k],saved[k]) for k in ['positions','triangles']),
                 'Incorrect proposed geometry')
