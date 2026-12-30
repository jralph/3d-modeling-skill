"""Revision-bound design decisions and append-only project experience."""
import argparse
import json
from pathlib import Path
from reconstruct import load, need, sha

KINDS={'measured','inferred','generated','artistic'}
STAGES=('reference','grey','textured','lod')


def note(value):
    return isinstance(value,str) and bool(value.strip())


def history(folder,record=None):
    logs=sorted(folder.glob('*.json'))
    entries=[]
    parent=None
    for i,path in enumerate(logs+[None] if record is not None else logs):
        item=load(path) if path else dict(record,parent=parent)
        need(item['parent']==parent and (not path or path.name==f'{i:05}.json'),'Broken history chain')
        need(item['stage'] in STAGES and item['outcome'] in ['PASS','REJECT','BLOCKED','TRIAL']
             and all(note(item[k]) for k in ('subject','revision','method','observation','next','evidence')),
             'Incomplete modelling history')
        source=folder/item['evidence']
        if path is None:
            folder.mkdir(parents=True,exist_ok=True)
            path=folder/f'{i:05}.json'
            item['digest']=sha(source)
            with path.open('x') as out:
                json.dump(item,out,indent=2)
        need(sha(source)==item['digest'],'Changed history evidence')
        parent=sha(path)
        entries.append(item)
    return entries


def check_history(root,row,stage,subject,hashes):
    file=root/row['history']
    need(file.name.endswith('.json') and file.stem.isdigit(),'Use a history entry')
    # Later entries cannot invalidate earlier decisions. Only replay the named prefix.
    parent=None
    need(len(file.stem)==5,'Use a numbered entry')
    for i in range(int(file.stem)+1):
        path=file.parent/f'{i:05}.json'
        item=load(path)
        need(item['parent']==parent and sha(file.parent/item['evidence'])==item['digest'],'Stale history')
        parent=sha(path)
    need(file==path and item['stage']==stage and item['subject']==subject and item['revision']==row['revision']
         and item['outcome']=='PASS' and all(note(item[k]) for k in ('method','observation','next')),
         'Wrong history revision')
    hashes.append(parent)


def reference(root,row,views,hashes):
    study=row['composition']
    config=root/study['config']
    cfg=load(config)
    folder=root/study['bundle']
    rep=load(folder/'report.json')
    keys=set(views)
    need(rep['config']==sha(config) and set(cfg['views'])==set(rep['views'])==keys and
         cfg['canonical'] and set(cfg['canonical'])<=keys,'Missing composition views')
    need(all(note(study[k]) for k in ('authority','invariants','variation','review')),'Incomplete design review')
    hashes.extend([sha(config),sha(folder/'report.json'),sha(root/study['review'])])
    if 'cameras' in cfg:
        cam=config.parent/cfg['cameras']
        need(sha(cam)==rep['cameras'] and set(rep['projections'])==set(load(cam)['views']),
             'Incomplete cross-view study')
        for k,m in rep['projections'].items():
            if 'excluded' in m:
                need(note(m['excluded']),'Explain missing projection')
            else:
                need(sha(folder/'projections'/(k+'.png'))==m['sha256'],'Altered projection')
    else:
        need(note(study.get('projection_limit')),'Explain absence of registered cameras')
    need(set(study['decisions'])==keys,'Review all compositions')
    for k,path in views.items():
        rec=study['decisions'][k]
        need(rec['basis'] in KINDS and rec['result'] in ('match','minor') and note(rec['reason']),
             'Resolve composition conflict '+k)
        item=rep['views'][k]
        a=cfg['views'][k]
        locked=root/row['targets'][k]
        need(sha(config.parent/a['image'])==item['image']==sha(root/path) and
             sha(config.parent/a['mask'])==item['mask']==sha(locked/load(locked/'target.json')['mask']),
             'Wrong composition input')
        need(set(item['layers'])=={'reflectance','lighting','occlusion','depth','normals','material','planes'}
             and all(sha(folder/k/(name+'.png'))==value for name,value in item['layers'].items()),
             'Missing decomposition evidence')


def regions(root,row,hashes):
    review=row['regional_review']
    need(review['revision']==row['revision'] and review['regions'],'Missing regional review')
    hashes.append(sha(root/review['report']))
    need(isinstance(review['regions'],dict) and isinstance(review['retested'],list)
         and set(review['retested'])<=set(review['regions']),'Invalid retests')
    need(set(row.get('components',{}))<=set(review['regions']),'Missing component review')
    for key,part in review['regions'].items():
        need(part['status']=='accepted' and part['basis'] in KINDS and note(part['finding']),
             'Unresolved region '+key)
        need(type(part['changed']) is bool and isinstance(part['neighbours'],list)
             and set(part['neighbours'])<=set(review['regions']),'Unknown neighbour')
        if part['changed']:
            need(set(part['neighbours']+[key])<=set(review['retested']),'Missing regression check')
    for k in ['sections','optimisation']:
        info=review[k]
        if 'report' in info:
            hashes.append(sha(root/info['report']))
        else:
            need(note(info['reason']),'Missing '+k+' assessment')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    cli.add_argument('--append',type=Path)
    args=cli.parse_args()
    print(json.dumps(history(args.folder,load(args.append) if args.append else None),indent=2))
