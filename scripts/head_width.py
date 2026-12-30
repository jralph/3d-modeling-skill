"""Compare aligned, isolated head masks row by row, without rescaling either contour."""
from pathlib import Path
import argparse
import numpy as np
from PIL import Image
from reconstruct import need,save,sha


def compare(reference,candidate,top,bottom,tolerance,scale):
    need(0<=tolerance<scale,'Invalid tolerance or heat range')
    def read(path):
        with Image.open(path) as im:
            need(im.format=='PNG' and im.mode=='L','Expected greyscale PNG mask')
            a=np.array(im)
            need(set(np.unique(a))<={0,255},'Expected binary masks')
            return a>0
    a,b=map(read,(reference,candidate))
    need(a.shape==b.shape and 0<=top<bottom<=len(a),'Unmatched masks or invalid row range')
    heat=np.zeros((*a.shape,3),dtype=np.uint8)
    heat[a|b]=[28,37,47]
    rows=[]
    for y in range(top,bottom):
        x,z=np.flatnonzero(a[y]),np.flatnonzero(b[y])
        need(len(x)>0 and len(z)>0,'Missing contour at row '+str(y))
        l,r=int(x[0]-z[0]),int(z[-1]-x[-1])
        rows.append(dict(y=y,left=l,right=r,width_delta=l+r,
                         reference=int(x[-1]-x[0]+1),candidate=int(z[-1]-z[0]+1)))
        for start,end,delta in [(x[0],z[0],l),(x[-1],z[-1],r)]:
            if delta:
                f=min(1,abs(delta)/scale)
                heat[y,min(start,end):max(start,end)+1]=([85+170*f,39+210*f,16+90*f]
                    if delta>0 else [18+125*f,52+200*f,98+157*f])
    errors=np.array([abs(v['width_delta']) for v in rows])
    return dict(reference=sha(reference),candidate=sha(candidate),top=top,bottom=bottom,
                tolerance=tolerance,scale=scale,mean_absolute_width_px=float(errors.mean()),
                max_absolute_width_px=int(errors.max()),rows_over=int((errors>tolerance).sum()),
                rows=rows),Image.fromarray(heat)


def opposed(report):
    """Feasibility of fitting both registered masks with one orthographic width."""
    delta = [abs(row['width_delta']) for row in report['rows']]
    return dict(assumption='Opposite horizontal orthographic views with common scale, pose and row registration',
                minimum_pair_mean_error_px=sum(delta)/(2*len(delta)),
                incompatible_rows=[row['y'] for row, diff in zip(report['rows'], delta)
                                   if diff > 2*report['tolerance']])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('reference','candidate','output'):
        p.add_argument(k,type=Path)
    for k in ('top','bottom','tolerance','scale'):
        p.add_argument('--'+k,type=int,required=True)
    p.add_argument('--opposed', action='store_true',
                   help='Check paired spans for opposite horizontal orthographic views')
    a=p.parse_args()
    report,image=compare(a.reference,a.candidate,a.top,a.bottom,a.tolerance,a.scale)
    if a.opposed:
        report['opposed'] = opposed(report)
    a.output.mkdir(parents=True,exist_ok=False)
    save(a.output/'width.json',report)
    image.save(a.output/'width.png')
