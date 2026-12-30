"""Evidence checks complement the independent recognition review."""
from PIL import Image
import json
from portrait_targets import run
from reconstruct import need,sha


def check_crop(root,source,item):
    x,y,w,h=item['box']
    path=root/item['image']
    with Image.open(source) as im, Image.open(path) as crop:
        need(all(type(n)==int for n in (x,y,w,h)) and w>0 and h>0 and
             0<=x<=im.width-w and 0<=y<=im.height-h and crop.size==(w,h),'Feature box outside portrait')
        need(crop.convert('RGB').tobytes()==im.convert('RGB').crop((x,y,x+w,y+h)).tobytes(),
             'Feature crop differs from source')
    return sha(path)


def verdict(r,revision):
    need(r['verdict']=='PASS' and r['revision']==revision and r['blockers']==[],
         'Failed or stale portrait review')


def check(root,row,views,keys,stage,hashes,library):
    study=row['portrait']
    verdict(study,row['revision'])
    need(set(study['views'])==keys,'Incomplete portrait study')
    ref=stage=='reference'
    seen=set()
    for k,e in study['views'].items():
        if ref:
            config=root/e['config']
            cfg=json.loads(config.read_text())
            result=run(config,root/e['bundle'],True)
            need(result['image']==sha(root/views[k]),'Wrong target portrait')
            if library['state']=='haired':
                need('extension' in result and e['registration'].strip(),'Missing reference hair samples')
            if k==library['front']:
                need(all(any(name in region for region in result['regions'])
                         for name in ('forehead','orbit','cheek','muzzle','jaw','chin')),
                     'Missing primary plane')
            hashes.extend([sha(config),sha(root/e['bundle']/'target.json')])
        else:
            need(e['depth'].strip() and e['normals'].strip() and e['planes'].strip(),
                 'Unreviewed portrait fields')
            if library['state']=='haired':
                from portrait_targets import envelope
                ref_cfg=json.loads((root/study['reference_configs'][k]).read_text())
                rays=ref_cfg['rays']
                need(e['angles']==[a for a,b,c in rays] and e['hair_finding'].strip(),
                     'Unregistered hair comparison')
                ref_ext=envelope([b for a,b,c in rays],[c for a,b,c in rays])
                got=envelope(e['bare_radii'],e['fitted_radii'])
                need(len(got)==len(ref_ext) and e['delta']==[round(a-b,3) for a,b in zip(got,ref_ext)],
                     'Stale projected hair comparison')
        for feature in ('nose','mouth','left_ear','right_ear'):
            item=e[feature]
            if item.get('occluded'):
                required_side = feature.replace('_ear','')
                if feature.endswith('_ear'):
                    need(k not in {'head-'+required_side+suffix for suffix in ('','35','54','72')},
                         'Use the bare angle to recover the near ear')
                need(item['occluded'].strip() and (k!=library['front'] or feature.endswith('_ear')),
                     'Unexplained feature omission')
                continue
            seen.add(feature)
            source=root/views[k]
            if item.get('bare'):
                source=root/(library['views'][k]['bare'] if ref else row['head_review']['views'][k]['bare']['image'])
            from detail import feature as study_image
            study_image(root,source,item,hashes,row['revision'],ref)
    need(len(seen)==4,'Need both ears, nose and mouth')
    if ref:
        return
    for field in ('likeness','technical'):
        r=study[field]
        verdict(r,row['revision'])
        need(r['reviewer'].strip() and r['finding'].strip(),'Missing reviewer or findings')
        hashes.append(sha(root/r['report']))
    need(sha(root/study['likeness']['report'])!=sha(root/study['technical']['report']) and
         study['likeness']['images_only'] is True and
         study['technical']['reviewer']!=study['likeness']['reviewer'] and
         study['technical']['report']!=study['likeness']['report'],'Separate recognition from technical review')
    for key in ('blockout','sections','surface'):
        hashes.append(sha(root/study[key]))
