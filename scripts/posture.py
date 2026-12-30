"""Check head placement at fixed scale before detailing and replay it on the grey master."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from assembly_index import local
from cameras import HORIZONTAL
from decisions import note
from detail import need, sha
from reconcile import inspect_rig

HEAD = ('crown', 'chin', 'nose', 'eye_l', 'eye_r', 'ear_l', 'ear_r')
SHOULDERS = ('shoulder_l', 'shoulder_r')
POINTS = HEAD + SHOULDERS
LIMITS = {'placement', 'shape', 'shoulders'}


def limits(values):
    need(set(values) == LIMITS and all(type(x) in (float,int) and np.isfinite(x) and x >= 0
                                       for x in values.values()), 'Missing or invalid posture limits in mm')
    return values


def read(path):
    return json.loads(path.read_text())


def projection(points, matrix, size, scale, units):
    """Return native pixels. Positive X points to image right and positive Y down."""
    camera = np.asarray(matrix, float)
    dims = np.asarray(size, float)
    local_xyz = (points / units - camera[:3,3]) @ camera[:3,:3]
    need((local_xyz[:,2] < 0).all(), 'Landmark behind the camera')
    xy = dims/2 + local_xyz[:,:2] * [1,-1] * max(dims)/scale
    need((xy >= 1).all() and (xy < dims-1).all(), 'Clipped head or shoulder landmark')
    return xy


def capture(root, spec):
    source = local(root,spec['source'])
    rig, digest, _ = inspect_rig(local(root,spec['folder']), source)
    need('posture' in rig, 'Capture with --posture and the evaluated vertex mapping')
    need(len(rig['dimensions']) == 2 and all(type(n) is int and n > 2 for n in rig['dimensions']),
         'Use valid native dimensions')
    m = rig['posture']
    mapping = local(root,spec['mapping'])
    units = m['mm_per_unit']
    need(type(units) in (float,int) and np.isfinite(units) and units > 0
         and sha(mapping) == m['mapping_sha256']
         and read(mapping) == dict(mm_per_unit=units,vertices=m['vertices']),
         'Stale posture mapping or unit scale')
    need(set(m['vertices']) == set(m['points_mm']) == set(POINTS)
         and all(note(name) and type(i) is int and i >= 0 for name,i in m['vertices'].values())
         and len(set(map(tuple,m['vertices'].values()))) == len(POINTS), 'Invalid posture landmarks')
    xyz = np.array([m['points_mm'][p] for p in POINTS], float)
    need(xyz.shape == (len(POINTS),3) and np.isfinite(xyz).all()
         and len(np.unique(xyz,axis=0)) == len(POINTS), 'Missing or coincident posture points')
    p = dict(zip(POINTS,xyz))
    mid = (p['shoulder_l'] + p['shoulder_r'])/2
    eyes = (p['eye_l'] + p['eye_r'])/2
    ears = (p['ear_l'] + p['ear_r'])/2
    need(p['crown'][2] > eyes[2] > p['chin'][2] and p['nose'][1] < ears[1]
         and all(p[k+'_l'][0] > p[k+'_r'][0] for k in ('shoulder','eye','ear')),
         'Check anatomical sides, forward axis and eye line')
    measured = dict(crown_to_eye=p['crown'][2]-eyes[2], eye_to_chin=eyes[2]-p['chin'][2],
                    chin_above_shoulders=p['chin'][2]-mid[2],
                    ear_forward_of_shoulders=mid[1]-ears[1],
                    chin_forward_of_shoulders=mid[1]-p['chin'][1],
                    shoulder_width=np.linalg.norm(p['shoulder_l']-p['shoulder_r']))
    views = {}
    for key in HORIZONTAL:
        xy = projection(xyz,rig['shots'][key]['matrix'],rig['dimensions'],rig['scale'],units)
        views[key] = dict(zip(POINTS,xy.round(4).tolist()))
    report = dict(rig_sha256=digest,source_sha256=rig['source_sha256'],mapping_sha256=sha(mapping),
                  measurements_mm={k:round(float(v),5) for k,v in measured.items()}, projected_px=views)
    return rig, xyz, report


def analyse(config):
    record = read(config)
    need(note(record['revision']), 'Name the subject revision')
    bound = limits(record['limits_mm'])
    need(isinstance(record['translation_mm'],list) and
         all(type(v) in (float,int) for v in record['translation_mm']), 'Use numeric movement in mm')
    delta = np.array(record['translation_mm'],float)
    need(delta.shape==(3,) and np.isfinite(delta).all(), 'Declare the intended X, Y, Z translation')
    a, x, before = capture(config.parent,record['before'])
    b, y, after = capture(config.parent,record['after'])
    need(all(a[k] == b[k] for k in ('projection','engine','dimensions','frame'))
         and a['posture']['mm_per_unit'] == b['posture']['mm_per_unit']
         and all(np.allclose(a[k], b[k], rtol=0, atol=1e-7) for k in ('scale','distance','pivot'))
         and all(np.allclose(a['shots'][k]['matrix'], b['shots'][k]['matrix'],rtol=0,atol=2e-6)
                 for k in HORIZONTAL), 'Posture cameras, frame, scale or units changed')
    diff = y-x
    head = diff[:len(HEAD)]
    shift = np.median(head,axis=0)
    errors = dict(placement=np.linalg.norm(shift-delta),
                  shape=np.linalg.norm(head-shift,axis=1).max(),
                  shoulders=np.linalg.norm(diff[len(HEAD):],axis=1).max())
    failed = sorted(k for k,v in errors.items() if v > bound[k])
    return dict(revision=record['revision'],config_sha256=sha(config),
                before=before,after=after,translation_mm=delta.tolist(),
                measured_mm=shift.round(6).tolist(),limits_mm=bound,
                errors_mm={k:float(v) for k,v in errors.items()},
                decision='REJECT' if failed else 'REVIEW',blockers=failed)


def passed(item,revision,fields):
    need(item['revision']==revision and item['verdict']=='PASS' and item['blockers']==[]
         and all(note(item[k]) for k in fields), 'Incomplete or unresolved posture review')


def reference(root, row, hashes):
    item = row['posture']
    passed(item,row['revision'],('camera','shoulders','neck','crown','forward','uncertainty','authority'))
    hashes.append(sha(local(root,item['report'])))


def review(root, item, revision, hashes):
    passed(item,revision,('camera','shoulders','neck','crown','forward','retest'))
    config = local(root,item['config'])
    report = local(root,item['result'])
    result = analyse(config)
    need(result == read(report) and result['decision']=='REVIEW' and result['revision']==revision,
         'Rejected, changed or unrelated posture evidence')
    hashes.extend([sha(config),sha(report)])
    people, files = set(), set()
    for role in ('unaided','matched'):
        v = item[role]
        need(v['verdict']=='PASS' and v['blockers']==[] and note(v['reviewer'])
             and v['independent'] is True and v['fresh_context'] is True
             and v['before_feedback'] is True and v['images_only'] is True
             and v['references_visible'] is (role=='matched')
             and v['rig_sha256']==result['after']['rig_sha256'], 'Unresolved posture critic')
        people.add(v['reviewer'].strip().casefold())
        digest = sha(local(root,v['report']))
        files.add(digest)
        hashes.append(digest)
    need(len(people)==len(files)==2,'Use separate unaided and design-matched posture critics')
    return result


def checkpoint(root, subject, row, parent, write=False):
    """Bind the initial approval to the sealed reference and the exact accepted blockout."""
    item = row['posture']['blockout']
    limits(item['recheck_limits_mm'])
    inputs = [parent,subject,row['revision'],item]
    result = review(root,item,row['revision'],inputs)
    token = hashlib.sha256(json.dumps(inputs,sort_keys=True,allow_nan=False).encode()).hexdigest()
    seal = local(root,'posture-'+token+'.approved')
    if write and not seal.exists():
        with seal.open('x',encoding='ascii') as stream:
            stream.write(token+'\n')
    need(seal.is_file() and seal.read_text('ascii').strip()==token,
         'Approve this posture before facial detail and repeat affected work')
    return token,result


def final(root, subject, row, parent, hashes):
    token, initial = checkpoint(root,subject,row,parent)
    steps = row['face_steps']
    need(len(steps)>1 and steps[0]['step']=='skull' and steps[1]['step']=='forehead_sockets'
         and steps[1]['posture_seal']==token,'Bind the first facial refinement to its posture approval')
    hashes.append(token)
    current = row['posture']['recheck']
    previous = row['posture']['blockout']
    result = review(root,current,row['revision'],hashes)
    need(len({sha(local(root,item[role]['report'])) for item in (previous,current)
              for role in ('unaided','matched')}) == 4, 'Repeat both critiques on the current master')
    need(result['before']==initial['after'] and result['translation_mm']==[0.,0.,0.]
         and result['limits_mm']==row['posture']['blockout']['recheck_limits_mm']
         and result['after']['source_sha256']==sha(local(root,row['turntables']['head']['source'])),
         'Recheck the accepted blockout against the current grey head at unchanged placement')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    result = analyse(args.config)
    with args.output.open('x') as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
        stream.write('\n')
    print(result['decision'],result['errors_mm'])
    if result['blockers']:
        raise SystemExit(1)
