"""Pair character pose panels across clothing states and verify pose review evidence."""
import argparse
import json
import hashlib
from pathlib import Path
from html import escape
from urllib.parse import quote
from detail import need, sha

POSES = {'full-a-pose': ('A-pose',54), 'full-t-pose': ('T-pose',0)}


def states(plan):
    pairs=plan.get('pose_pairs',{})
    need(isinstance(pairs,dict),'Map each equipped state to its base')
    equipped,base=set(pairs),set(pairs.values())
    need(not equipped & base, 'Keep the base and equipped state separate')
    character={k for k in plan.get('neck',{}) if plan['subjects'].get(k)=='sheet'}
    need(equipped | base == character, 'Pair every character with its base and outfit')
    return {**dict.fromkeys(base,'base'),**dict.fromkeys(equipped,'equipped')}


def distinct(paths):
    from PIL import Image
    seen=set()
    for path in paths:
        with Image.open(path) as im:
            rgb=im.convert('RGB')
            key=(rgb.size,hashlib.sha256(rgb.tobytes()).digest())
            need(key not in seen,'Repeated front, pose or clothing image '+str(path))
            seen.add(key)


def check(root, scope, rows, stage, directory, hashes):
    kinds=states(scope)
    for subject,state in kinds.items():
        entry=rows[subject]['pose_review']
        need(entry['state']==state and entry['revision']==rows[subject]['revision'] and
             entry['verdict']=='PASS' and entry['blockers']==[], 'Missing or stale pose review')
        need(entry['framing'].strip() and entry['body_id'].strip(), 'Identify shared body and camera')
        checks=entry['poses']
        need(set(checks)==set(POSES), 'Missing pose observation')
        for key in POSES:
            need(all(checks[key][x].strip() for x in ('coverage','shoulders','neck','fit')),
                 'Check coverage, shoulders, neck and fit')
        hashes.append(sha(root/entry['report']))
    if not kinds:
        return
    for clothed,base in scope['pose_pairs'].items():
        a,b=[rows[k]['pose_review'] for k in (base,clothed)]
        need(all(a[k]==b[k] for k in ('framing','body_id')), 'Mismatched body or framing')
        need(scope['neck'][base]['interface']==scope['neck'][clothed]['interface'],
             'Neck pairing changed')
        if stage!='reference':
            original=json.loads((root/'reference.json').read_text())['subjects'][base]['pose_review']
            need(all(a[k]==original[k] for k in ('framing','body_id')), 'Pose targets changed')
        distinct(root/k/directory/(view+'.png') for k in (base,clothed) for view in ('full-front',*POSES))


def build(root,plan,subject,stage):
    import os
    need(states(plan).get(subject)=='equipped','Select the equipped subject')
    base=plan['pose_pairs'][subject]
    dest=root/subject/stage/'poses.html'
    files=[root/k/stage/(v+'.png') for k in (base,subject) for v in POSES]
    distinct(files)
    parts=['<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">',
           '<title>Full-body poses</title><style>body{background:#172633;color:#fff;font:16px system-ui;margin:3%}',
           'section{display:grid;grid-template-columns:1fr 1fr;gap:1em}figure{margin:0}img{width:100%;display:block}',
           'figcaption{margin:10px 0}a{color:inherit}</style>',
           '<h1>'+escape(subject)+' · '+escape(stage)+'</h1><section>']
    for key,(pose,_) in POSES.items():
        for state,name in [('Base · modesty underwear',base),('Clothed',subject)]:
            path=root/name/stage/(key+'.png')
            url=quote(Path(os.path.relpath(path,dest.parent)).as_posix())
            label=state+' · '+pose
            parts.append(f'<figure><a href="{url}"><img src="{url}" alt="{label}"></a><figcaption>{label}</figcaption></figure>')
    dest.write_text(''.join(parts)+'</section>')
    return dest


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('project',type=Path)
    p.add_argument('equipped')
    from sheet import diagnostics
    p.add_argument('stage',choices=['reference','grey','red','green','blue',*diagnostics,'engine'])
    args=p.parse_args()
    print(build(args.project,json.loads((args.project/'scope.json').read_text()),args.equipped,args.stage))
