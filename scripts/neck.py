"""Compare paired, ordered loops. Inputs are evaluated in common world millimetres."""
import argparse
import json
from pathlib import Path
import numpy as np

POSES = {'bind','left','right','flexion','extension','compression'}


def need(test, message):
    if not test:
        raise ValueError(message)


def samples(ring, key, n, width):
    a = np.asarray(ring[key], dtype=float)
    need(a.shape == (n, width) and np.isfinite(a).all(), 'Invalid '+key)
    return a


def compare(head, body, textured=False):
    n = len(head['ids'])
    need(n >= 3 and head['ids'] == body['ids'] and len(set(head['ids'])) == n,
         'Boundary count, starting point or order changed')
    need(head['bones'] == body['bones'] and head['bones'] and
         len(set(head['bones'])) == len(head['bones']), 'Mismatched bind bones')
    fields = [('xyz_mm',3),('normals',3),('weights',len(head['bones']))]
    if textured:
        fields += [('tangents',4),('uv',2)]
    diff = {}
    for key, width in fields:
        a, b = (samples(o,key,n,width) for o in (head,body))
        if key == 'weights':
            for x in (a,b):
                need(x.min() >= 0 and np.allclose(x.sum(axis=1),1,atol=1e-5), 'Invalid skin weights')
        if key in ('normals','tangents'):
            for x in (a,b):
                need(np.allclose(np.linalg.norm(x[:,:3],axis=1),1,atol=1e-4), 'Invalid direction')
                if key == 'tangents':
                    need((np.abs(x[:,3]) == 1).all(), 'Invalid tangent sign')
        if key == 'xyz_mm':
            for x in (a,b):
                need(np.linalg.matrix_rank(x-x.mean(axis=0)) >= 2 and len(np.unique(x,axis=0)) == n,
                     'Collapsed loop')
        diff[key] = float(np.linalg.norm(a-b,axis=1).max())
        need(diff[key] <= (.01 if key == 'xyz_mm' else .0001), f'{key} mismatch {diff[key]:.6g}')
    return diff


def verify(data, stage, revision, levels):
    need(data['revision']==revision and data['stage']==stage, 'Stale neck review')
    need(data['interface'].strip() and data['verdict']=='PASS' and data['blockers']==[],
         'Neck review blocked')
    need(set(data['levels']) == set(levels) and levels, 'Missing neck LOD')
    results = {}
    for level, records in data['levels'].items():
        need(set(records) == {'source','reimport'}, 'Test source and reimport')
        need(set(records['source'])==set(records['reimport']), 'Changed pose coverage')
        expected = None
        for kind, poses in records.items():
            need(POSES <= set(poses), 'Missing movement test')
            for pose, parts in poses.items():
                h,b = parts['head'],parts['body']
                identity = (h['ids'],h['bones'])
                if expected is None:
                    expected = identity
                need(identity == expected, 'Interface changed between captures')
                results[level+'/'+kind+'/'+pose] = compare(h,b,stage!='grey')
                if kind=='reimport':
                    compare(records['source'][pose]['head'],h,stage!='grey')
                    compare(records['source'][pose]['body'],b,stage!='grey')
                if pose!='bind':
                    need(h['xyz_mm'] != poses['bind']['head']['xyz_mm'], 'Unchanged pose '+pose)
    return results


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('report',type=Path)
    args = p.parse_args()
    data = json.loads(args.report.read_text())
    print(json.dumps(verify(data,data['stage'],data['revision'],list(data['levels'])),indent=2))
