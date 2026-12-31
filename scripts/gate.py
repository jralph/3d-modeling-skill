"""Check a project's review evidence. A file check cannot judge likeness."""
import argparse
import anatomy_start
import hashlib
import json
import levels
from pathlib import Path
import poses
from cameras import HORIZONTAL, VIEWS

DIAGNOSTICS = ('matcap', 'normals', 'ao', 'wireframe', 'depth', 'ids', 'smooth')
STAGES = ('reference', 'grey', 'textured', 'lod')
FOLDERS = dict(reference='reference', grey='grey', textured='engine')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    require(path.is_file() and path.stat().st_size, f'Missing evidence: {path}')
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def check_contrast(root, row, views, stage, label, hashes):
    modes = ('grey', 'red', 'blue', 'green') + DIAGNOSTICS if stage == 'grey' else ('engine',)
    source = root / row['contrast']
    hashes.append(digest(source))
    checks = json.loads(source.read_text('utf8'))
    require(set(checks) == set(modes), label + ': incomplete contrast passes')
    for mode in modes:
        require(set(checks[mode]) == set(views), label + ': incomplete contrast views')
        for key, item in checks[mode].items():
            where = f'{label}/{mode}/{key}'
            require(item['colour'] is True and item['greyscale'] is True
                    and item['coverage'] == 'complete', where + ': lost silhouette')
            require(isinstance(item['backdrop'], str) and item['backdrop'].strip(),
                    where + ': missing background')
            if item['paired'] is True:
                light, dark = (digest(root / item[name]) for name in ('light', 'dark'))
                require(light != dark, where + ': duplicate backdrops')
                hashes.extend([light, dark])
            else:
                require(item['paired'] is False, where + ': invalid backdrop mode')


def inspect_reviews(root, stage, subject, plan, row, views, hashes):
    label = f'{stage}/{subject}'
    check_contrast(root, row, views, stage, label, hashes)
    parts = plan['components'][subject]
    require(isinstance(parts, list) and parts and len(set(parts)) == len(parts)
            and set(parts) == set(row['components']), label + ': component coverage')
    from assembly_index import check as check_assembly
    check_assembly(root, plan, subject, row, stage, hashes)
    reviews = list(row['components'].values()) + [row['assembly']]
    fits = plan.get('fits', {}).get(subject, [])
    checks = row.get('fit_checks', {})
    require(set(checks) == set(fits), label + ': incomplete fit reviews')
    for fit in checks.values():
        require(fit['actual_body'] is True, label + ': proxy fit')
        reviews.append(fit)
    if stage == 'textured':
        final = row['reconstruction']
        require(final['fresh_context'] is True and final['independent'] is True,
                label + ': fresh independent reconstruction review required')
        reviews.append(final)
    if plan['subjects'][subject] == 'sheet':
        require(row['native_engine'] is True, label + ': native engine evidence required')
        hashes.append(digest(root / row['capture_log']))
    for item in reviews:
        require(item['verdict'] == 'PASS' and item['revision'] == row['revision']
                and isinstance(item['reviewer'], str) and item['reviewer'].strip(),
                label + ': failed or stale review')
        hashes.append(digest(root / item['report']))
    require(set(row['analysis']) == set(views), label + ': missing view comparisons')
    require(len(set(row['analysis'].values())) == len(views), label + ': reused comparison folder')
    for key, directory in sorted(row['analysis'].items()):
        folder = root / directory
        files = ['pair.png', 'overlay.png', 'silhouette.png', 'heat.png', 'measurements.json']
        if stage == 'textured':
            files.append('finish.png')
        for name in files:
            hashes.append(digest(folder / name))
        metrics = json.loads((folder / 'measurements.json').read_text('utf8'))
        require(len(metrics['paths']) == 5 and metrics['inputs'] ==
                [digest(folder / path) for path in metrics['paths']],
                f'{label}/{key}: changed comparison inputs')
        require(metrics['finish'] is (stage == 'textured'), label + ': wrong comparison mode')
        base,spec = locked_target(root,subject,key)
        require(metrics['inputs'][:3]==[digest(base/spec['reference']),digest(root/views[key]),
                                       digest(base/spec['mask'])],key+': comparison differs from locked view')
        require(metrics['landmarks'], f'{label}/{key}: missing landmarks')


def surface_files(folder, inputs, outputs, hashes):
    source = folder / 'surface.json'
    report = json.loads(source.read_text('utf8'))
    require(report['version'] == 1 and report['inputs'] == inputs,
            f'{source}: surface analysis does not match current inputs')
    require(set(report['outputs']) == outputs, f'{source}: missing diagnostic maps')
    hashes.append(digest(source))
    for name in sorted(outputs):
        path = folder / name
        actual = digest(path)
        require(actual == report['outputs'][name], f'{path}: altered diagnostic')
        if name.endswith('.png'):
            from PIL import Image
            with Image.open(path) as im:
                require(im.format == 'PNG' and list(im.size) == report['size'],
                        f'{path}: unexpected map dimensions or format')
                im.verify()
        hashes.append(actual)


def inspect_surface(root, row, passes, hashes, label):
    review = row['surface']
    require(review['revision'] == row['revision'] and review['verdict'] == 'PASS'
            and review['blockers'] == [], label + ': unresolved surface review')
    require(set(review['views']) == set(passes['grey']), label + ': incomplete line reviews')
    require(review['structure'] == 'PASS' and review['topology'] == 'PASS',
            label + ': structural integrity or topology failed')
    hashes.append(digest(root / review['report']))
    surface_files(root / review['mesh_maps'], {'obj': digest(root / review['obj'])},
                  {'bend.ply', 'alignment.ply'}, hashes)
    modes = ('straight', 'vertical', 'horizontal', 'grid', 'repetition')
    names = {'reference', 'grey', 'smooth', 'matcap', 'normals'}
    outputs = {name + '-' + mode + '.png' for name in names for mode in modes}
    for key, finding in review['views'].items():
        for field in ('relative_lines', 'relative_form'):
            require(isinstance(finding.get(field), str) and finding[field].strip(),
                    f'{label}/{key}: missing {field} review')
        require(finding['verdict'] == 'PASS' and isinstance(finding['observation'], str)
                and finding['observation'].strip(), f'{label}/{key}: line review required')
        folder = root / row['analysis'][key]
        metrics = json.loads((folder / 'measurements.json').read_text('utf8'))
        inputs = {name: digest(root / passes[name][key]) for name in names - {'reference'}}
        require(metrics['inputs'][1] == inputs['grey'], label + ': register to the native grey grid')
        inputs.update(reference=metrics['inputs'][0], ref_mask=metrics['inputs'][2],
                      mask=metrics['inputs'][3])
        surface_files(folder / 'surface', inputs, outputs | {"curvature.png", "relative-lines.png", "relative-form.png"}, hashes)


def sequence(root, steps, expected, revision, label, hashes):
    require(isinstance(steps, list) and [x['step'] for x in steps] == list(expected),
            label + ': incomplete or unordered construction reviews')
    for step in steps:
        require(step['revision'] == revision and step['verdict'] == 'PASS'
                and isinstance(step['observation'], str) and step['observation'].strip()
                and step['blockers'] == [], label + ': failed step ' + step['step'])
        hashes.append(digest(root / step['report']))


def face_views(plan, subject, keys):
    import re
    named = any(re.search(r'(^|[^a-z])(face|head|facial)([^a-z]|$)', part.lower())
                for part in plan['components'][subject])
    extra = plan.get('face_views', {}).get(subject, [])
    require(isinstance(extra, list) and set(extra) <= set(keys), 'Invalid facial view list')
    if plan['subjects'][subject] == 'sheet' and (named or extra):
        return {'head-'+side for side in HORIZONTAL if side != 'back'} | set(extra)
    return set(extra) or (set(keys) if named else set())


def locked_target(root, subject, key):
    row = json.loads((root/'reference.json').read_text())['subjects'][subject]
    folder = root/row['targets'][key]
    return folder,json.loads((folder/'target.json').read_text())


def target_checks(root, plan, subject, row, views, hashes):
    from form_review import execute
    portraits = face_views(plan,subject,views)
    require(set(row['targets']) == set(views),subject+': incomplete reference targets')
    for key,path in sorted(views.items()):
        folder,spec = locked_target(root,subject,key)
        require(digest(folder/spec['reference'])==digest(root/path),key+': wrong target image')
        require(key not in portraits or 'face' in spec,key+': missing facial targets')
        hashes.append(execute('target',folder,verify=True))


def reconstruction(root, subject, row, views, hashes):
    from reconstruct import cameras, load, evidence
    rec = row['reconstruction_assessment']
    for field in ('registration','coverage','decision'):
        require(isinstance(rec.get(field),str) and rec[field].strip(),subject+': missing '+field)
    mode = rec['mode']
    require(mode in ('2d-only','diagnostic','target'),subject+': reconstruction mode')
    hashes.append(digest(root/rec['report']))
    if mode=='2d-only':
        require(rec.get('reason','').strip(),subject+': justify omission')
        return
    path = root/rec['config']
    folder = root/rec['bundle']
    _,cams = cameras(path)
    report = load(folder/'report.json')
    require(report['kind']=='reference' and report['config']==digest(path)
            and set(report['views'])==set(cams)<=set(views),subject+': changed cameras')
    required = {'field.npz','support.npz','support.ply','gaussians.ply','surface.obj'}
    for key,v in cams.items():
        item = report['views'][key]
        base,spec = locked_target(root,subject,key)
        require(item['image']==v['image']==digest(root/views[key]) and
                item['mask']==v['mask']==digest(base/spec['mask']) and
                item['role']==v['role'] and 0<=item['iou']<=1, key+': unregistered input')
        required.update({key+'-overlap.png',key+'-splat.png'})
    require(required<=set(report['outputs']) and report['outputs']==evidence(folder),
            subject+': changed reconstruction outputs')
    require(rec['holdout_review'].strip() and rec['uncertainty'].strip(),subject+': incomplete review')
    if mode=='target':
        require(rec['verdict']=='PASS' and rec['blockers']==[] and report['irregular_edges']==0,
                subject+': unapproved target')
    else:
        require(rec['verdict']=='REJECT' and rec['blockers'],subject+': explain diagnostic limits')
    hashes.extend([digest(path),digest(folder/'report.json')])


def volumetric(root,subject,row,hashes):
    from reconstruct import load,evidence
    rec = load(root/'reference.json')['subjects'][subject]['reconstruction_assessment']
    if rec['mode']!='target' and 'volume_review' not in row:
        return
    require(rec['mode']!='2d-only',subject+': missing volume target')
    review = row['volume_review']
    folder = root/review['bundle']
    report = load(folder/'report.json')
    required = {'distance.ply','normal_deg.ply','curvature_proxy.ply','samples.npz'}
    require(report['kind']=='review' and report['reference']==digest(root/rec['bundle']/'report.json')
            and report['mesh']==digest(root/row['surface']['obj']) and
            required<=set(report['outputs']) and report['outputs']==evidence(folder),
            subject+': stale volume review')
    require(review['revision']==row['revision'] and review['observation'].strip()
            and review['verdict']=='PASS' and review['blockers']==[],subject+': volume review blocked')
    if rec['mode']=='target':
        require(report['outside_grid']==0 and all(report['metrics'][k]['eligible']>0 for k in
                ('distance','normal_deg','curvature_proxy')),subject+': insufficient volume coverage')
    hashes.extend([digest(folder/'report.json'),digest(root/review['report'])])


def eye_checks(root,plan,subject,row,views,hashes,stage):
    """Verify standalone eye studies and isolated assemblies across visible angles."""
    from PIL import Image
    keys=face_views(plan,subject,views)
    if not keys:
        return
    reference=stage=='reference'
    record=row['head_library'] if reference else row['head_review']['bare_review']
    front=record['front'] if reference else json.loads((root/'reference.json').read_text())['subjects'][subject]['head_library']['front']
    entries=record['eyes']
    require(set(entries)==keys,'Missing eye angle or unexpected view')
    for k,e in entries.items():
        require(e['finding'].strip() and e['verdict']=='PASS','Unresolved eye review')
        if e.get('occluded'):
            require(k!=front and e['occluded'].strip(),'Explain eye occlusion')
            continue
        src=views[k] if reference else row['head_review']['views'][k]['bare']['image']
        with Image.open(root/src) as im:
            size=im.size
            for name in (('pair','image_left','image_right') if k==front else ('visible',)):
                item=e[name]
                from detail import feature
                feature(root,root/src,item,hashes,row['revision'],reference)
        if not reference:
            shot=row['head_review']['views'][k]['bare']
            with Image.open(root/e['isolated']) as iso:
                require(iso.size==size and digest(root/e['isolated'])!=digest(root/src),
                        'Missing isolated eye assembly')
            require(json.loads((root/e['camera']).read_text())==json.loads((root/shot['camera']).read_text()),
                    'Eye assembly camera mismatch')
            hashes.extend(digest(root/e[n]) for n in ('isolated','camera'))
    if not reference:
        hashes.append(digest(root/record['eye_section']))
        from eye_rigidity import verify
        verify(root, record, row['revision'], hashes)


def anatomy_checks(root,plan,subject,row,views,hashes,stage):
    from head_width import compare
    from PIL import Image
    keys=face_views(plan,subject,views)
    if not keys:
        return
    sheet=plan['subjects'][subject]=='sheet'
    if sheet:
        keys.update(k for k in VIEWS if k.startswith('head-'))
    if stage=='reference':
        lib=row['head_library']
        require(lib['state'] in ('haired','bald') and set(lib['views'])==keys,
                'Incomplete head libraries')
        require(lib['revision']==row['revision'] and lib['verdict']=='PASS'
                and lib['blockers']==[],'Unresolved reference identity')
        hashes.append(digest(root/lib['report']))
        seen=set()
        for k,entry in lib['views'].items():
            source=digest(root/views[k])
            require(entry['source']==source and entry['identity'].strip()
                    and entry['registration'].strip(),'Missing source or identity finding')
            states=['bare','hair'] if lib['state']=='haired' else ['bare']
            for state in states:
                path=root/entry[state]
                with Image.open(path) as im:
                    im.verify()
                h=digest(path)
                require(h not in seen and (lib['state']=='bald' or h!=source),
                        'Repeated or unseparated head reference')
                seen.add(h)
                hashes.append(h)
        with Image.open(root/lib['width_mask']) as im:
            im.verify()
        hashes.append(digest(root/lib['width_mask']))
        require(lib['front'] in keys and (not sheet or lib['front']=='head-front'),
                'Missing frontal width reference')
        return
    lib=json.loads((root/'reference.json').read_text())['subjects'][subject]['head_library']
    review=row['head_review']
    check=review['bare_review']
    require(review['state']==lib['state'] and check['revision']==row['revision']
            and check['verdict']=='PASS' and check['blockers']==[],'Bare head unresolved')
    for field in ('globes','lid_contact','corners','width_finding','reviewer'):
        require(check[field].strip(),'Missing bare review finding '+field)
    hashes.append(digest(root/check['report']))
    front=review['views'][lib['front']]['bare']['image']
    require(check['capture']==digest(root/front),'Stale bare capture')
    with Image.open(root/front) as im, Image.open(root/check['mask']) as mask:
        require(im.size==mask.size,'Width mask framing changed')
    report,heat=compare(root/lib['width_mask'],root/check['mask'],
                        *[lib[k] for k in ('top','bottom','tolerance','scale')])
    require(report==json.loads((root/check['measurements']).read_text()),'Stale width profile')
    with Image.open(root/check['heatmap']) as saved:
        require(saved.size==heat.size and saved.convert('RGB').tobytes()==heat.tobytes(),
                'Stale width heatmap')
    if report['rows_over']:
        require(check.get('exceptions','').strip(),'Explain every outlying width band')
    hashes.extend(digest(root/check[k]) for k in ('mask','measurements','heatmap'))


def head_checks(root,plan,subject,row,views,hashes):
    """Identical framing across independent bare, hair-only and fitted captures."""
    import re
    from PIL import Image
    portraits=face_views(plan,subject,views)
    hair=any(re.search(r'(^|[^a-z])(hair|hairstyle|braid|plait|wig|scalp)([^a-z]|$)',k.lower())
             for k in plan['components'][subject])
    if not (portraits or hair):
        return
    record=row['head_review']
    require(record['revision']==row['revision'] and record['verdict']=='PASS'
            and record['blockers']==[] and record['state'] in ('bald','haired'),
            'Missing or stale head review')
    require(not hair or record['state']=='haired','Hair component requires isolated captures')
    hashes.append(digest(root/record['report']))
    if plan['subjects'][subject]=='sheet':
        portraits.update(k for k in VIEWS if k.startswith('head-'))
    if not portraits:
        portraits=set(views)
    require(set(record['views'])==portraits,'Incomplete bare head review')
    modes=['bare','hair','fitted'] if record['state']=='haired' else ['bare']
    for k,shot in record['views'].items():
        require(shot['finding'].strip() and shot['verdict']=='PASS','Missing head finding')
        seen=set()
        for mode in modes:
            entry=shot[mode]
            path=root/entry['image']
            camera=root/entry['camera']
            with Image.open(path) as im:
                require(im.format=='PNG','Use PNG head evidence')
                pixels=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
                require(pixels not in seen,'Duplicate head state')
                seen.add(pixels)
                signature=(im.size,json.loads(camera.read_text()))
                require(signature[1] and (mode=='bare' or signature==original),'Unmatched head camera')
                if mode=='bare':
                    original=signature
            hashes.extend([digest(path),digest(camera)])
        require(digest(path)==digest(root/views[k]),'Use actual grey capture as final head state')


def shape_checks(root,plan,subject,row,hashes):
    from shape_fit import verify
    if subject not in plan.get('shape_fit',[]) and 'shape_fit' not in row:
        return
    review=row['shape_fit']
    require(review['revision']==row['revision'] and review['verdict']=='PASS' and
            review['blockers']==[] and review['reviewer'].strip() and review['retest'].strip(),
            'Unresolved shape fit')
    require(review['evaluated_obj']==digest(root/row['surface']['obj']),'Stale fitted master')
    hashes.append(digest(root/review['report']))
    config=root/review['config']
    folder=root/review['bundle']
    verify(config,folder)
    hashes.append(digest(folder/'report.json'))


def specialist_checks(root, plan, subject, row, views, hashes):
    from form_review import execute, STYLE_STEPS, FACE_STEPS
    portraits = face_views(plan, subject, views)
    if portraits:
        sequence(root,row['face_steps'],FACE_STEPS,row['revision'],subject,hashes)
    style = plan.get('style') == 'high-res-low-poly'
    if style:
        sequence(root,row['style_steps'],STYLE_STEPS,row['revision'],subject,hashes)
        hashes.append(digest(root / row['foundation_source']))
    for key in sorted(views):
        folder = root / row['analysis'][key]
        finding = row['surface']['views'][key]
        for kind, required in [('face',key in portraits), ('distribution',style)]:
            if required:
                note = finding.get(kind)
                require(isinstance(note,str) and note.strip(), subject+'/'+key+': missing '+kind+' review')
                hashes.append(execute(kind,folder,verify=True))
                _,spec = locked_target(root,subject,key)
                study = json.loads((folder/(kind+'.json')).read_text())
                if kind == 'distribution':
                    require(study['regions']==spec['regions'],key+': changed target regions')
                else:
                    original = spec['face']
                    require(original['points']=={k:v[0] for k,v in study['points'].items()}
                            and original.get('hidden',{})==study.get('hidden',{})
                            and original['scale_px']==study['scale_px'],key+': changed facial targets')


def posture_scope(plan, states):
    explicit = plan.get('posture_subjects', [])
    require(isinstance(explicit,list) and set(explicit) <= set(plan['subjects']),
            'Unknown posture subject')
    return set(states) | set(explicit)


def check(root, stage, plan, previous):
    report = root / (stage + '.json')
    review = json.loads(report.read_text('utf8'))
    require(review['parent'] == previous, f'{stage}: stale parent revision')
    require(set(review['subjects']) == set(plan['subjects']), f'{stage}: incomplete scope')
    hashes = [previous, digest(report)]
    used = set()
    states = poses.states(plan)
    if stage!='lod':
        poses.check(root,plan,review['subjects'],stage,FOLDERS[stage],hashes)
    for subject, views in plan['subjects'].items():
        row = review['subjects'][subject]
        label = f'{stage}/{subject}'
        require(row['verdict'] == 'PASS' and row['blockers'] == [], label + ': unresolved')
        for field in ('revision', 'reviewer', 'comparison', 'retest'):
            require(isinstance(row[field], str) and row[field].strip(), label + ': missing ' + field)
        evidence = row['evidence']
        require(isinstance(evidence, list) and evidence, label + ': no evidence')
        if subject in levels.scaled(plan):
            hashes.extend(digest(root / file) for file in evidence)
            current = levels.check(root, stage, plan, subject, row, hashes)
            if 'history' in row:
                from decisions import check_history
                check_history(root,row,stage,subject,hashes)
            import findings
            findings.check(root, stage, subject, row, current, hashes)
            if stage == 'lod':
                import plane_match
                plane_match.check(root, plan, subject, row, hashes)
            continue
        if stage == 'reference':
            require(row.get('form_study'), label + ': missing annotated form study')
            hashes.append(digest(root / row['form_study']))
        hashes.extend(digest(root / file) for file in evidence)
        anatomy_start.check_review(root, plan, subject, row, stage, hashes)
        if stage == 'lod':
            views = plan['lod_views'][subject]
        elif views == 'sheet':
            names=VIEWS+list(poses.POSES) if subject in states else VIEWS
            views = {key: f'{subject}/{FOLDERS[stage]}/{key}.png' for key in names}
        else:
            require(isinstance(views, list), label + ': expected view IDs or sheet')
        if stage == 'lod':
            require(isinstance(views, list), label + ': expected LOD view IDs')
        if isinstance(views, list):
            require(views and set(row['views']) == set(views), label + ': incomplete views')
            views = row['views']
        require(isinstance(views, dict) and views, label + ': missing view list')
        import detail as evidence_detail
        faces=face_views(plan,subject,views) if stage!='lod' else face_views(plan,subject,
              VIEWS if plan['subjects'][subject]=='sheet' else plan['subjects'][subject])
        sheet=plan['subjects'][subject]=='sheet'
        if subject in posture_scope(plan,states) and stage in ('reference','grey'):
            import posture
            require(faces, 'A posture subject needs declared facial views')
            if stage == 'reference':
                posture.reference(root,row,hashes)
            else:
                posture.final(root,subject,row,previous,hashes)
        if faces and stage in ('reference','grey'):
            import bilateral
            names = {v: ('head-' if sheet else '') + v for pair in bilateral.PAIRS.values() for v in pair}
            if sheet or set(names.values()) <= set(faces):
                if stage == 'reference':
                    bare = {v: row['head_library']['views'][key]['bare'] for v,key in names.items()}
                else:
                    bare = {v: row['head_review']['views'][key]['bare']['image'] for v,key in names.items()}
                bilateral.check(root, row['bilateral'], bare, hashes)
        evidence_detail.modular(root,plan,subject,row,stage,hashes,faces)
        if stage=='grey' and (sheet or faces or plan.get('construction_audit')):
            evidence_detail.construction(root,row,hashes)
        if stage in ("reference","grey"):
            captures=[]
            if stage=='reference':
                evidence_detail.library(root,row,views,captures,sheet,faces)
            anatomy_checks(root,plan,subject,row,views,hashes,stage)
            eye_checks(root,plan,subject,row,views,captures,stage)
            detail=face_views(plan,subject,views)
            if detail:
                from portrait_review import check as portrait_check
                source=row if stage=='reference' else json.loads((root/'reference.json').read_text())['subjects'][subject]
                if plan['subjects'][subject]=='sheet':
                    detail.add('head-back')
                if stage=='grey' and source['head_library']['state']=='haired':
                    require(row['portrait']['reference_configs']=={k:source['portrait']['views'][k]['config'] for k in detail},
                            'Changed hair target configuration')
                portrait_check(root,row,views,detail,stage,captures,source['head_library'])
            hashes.extend(captures)
        if stage == 'reference':
            target_checks(root,plan,subject,row,views,hashes)
            reconstruction(root,subject,row,views,hashes)
            from decisions import reference
            reference(root,row,views,hashes)
        from decisions import check_history, regions
        check_history(root,row,stage,subject,hashes)
        if stage != 'reference':
            regions(root,row,hashes)
        if stage in ('grey', 'textured'):
            for directory in row['analysis'].values():
                resolved = (root / directory).resolve()
                require(resolved not in used, label + ': reused comparison folder')
                used.add(resolved)
            inspect_reviews(root, stage, subject, plan, row, views, hashes)
            matches = row.get('matches')
            require(isinstance(matches, dict) and set(matches) == set(views)
                    and all(value == '1:1' for value in matches.values()),
                    label + ': every view requires 1:1 review')
            require(row.get('discrepancies') == [], label + ': unresolved design differences')
            hashes.append(digest(root / row['comparisons']))
        import turntable
        required = turntable.scopes(plan, subject, faces, subject in states)
        if stage == 'reference' and (required or sheet or 'reconciliation' in row):
            import reconcile
            reconcile.check(root, row, views, hashes, subject in states)
        turntable.check(root, stage, subject, row, views, required, hashes, used)
        import findings
        findings.check(root, stage, subject, row, views, hashes)
        from review import check_blind
        check_blind(root,stage,subject,row,views,sheet,hashes)
        if stage == 'grey':
            from PIL import Image
            passes = {'grey': views}
            for colour in ('red', 'blue', 'green') + DIAGNOSTICS:
                extra = ({key: f'{subject}/{colour}/{key}.png' for key in views}
                         if plan['subjects'][subject] == 'sheet' else row['passes'][colour])
                require(isinstance(extra, dict) and set(extra) == set(views),
                        label + ': incomplete ' + colour)
                passes[colour] = extra
            inspect_surface(root, row, passes, hashes, label)
            if plan.get('style') == 'high-res-low-poly':
                from facets import analyse
                check = row['facets']
                require(check['verdict'] == 'PASS' and check['revision'] == row['revision']
                        and check['blockers'] == [], label + ': unresolved facet review')
                hashes.extend(digest(root / check[k]) for k in ('labels','measurements','report'))
                result = json.loads((root / check['measurements']).read_text('utf8'))
                computed = analyse(root / row['surface']['obj'], root / check['labels'])
                require(result == computed, label + ': stale facet measurements')
                routed = subject in plan.get('facet_routes', {})
                if routed:
                    from facets import guided
                    guided(root, check, root / row['surface']['obj'], hashes)
                require(all(g['connected'] and (routed or g['triangles'] > 1) for g in result['groups'].values()),
                        label + ': single-triangle or disconnected visual facets')
            specialist_checks(root, plan, subject, row, views, hashes)
            volumetric(root,subject,row,hashes)
            head_checks(root,plan,subject,row,views,hashes)
            shape_checks(root,plan,subject,row,hashes)
            for key in sorted(views):
                size, seen = None, set()
                for colour, files in passes.items():
                    path = root / files[key]
                    hashes.extend([key, colour, digest(path)])
                    with Image.open(path) as im:
                        require(im.format == 'PNG' and size in (None, im.size),
                                f'{label}/{key}: inconsistent image dimensions or format')
                        size = im.size
                        pixels = hashlib.sha256(im.convert('RGB').tobytes()).digest()
                        if colour == 'smooth' and pixels == grey_pixels:
                            reason = row['surface']['views'][key].get('identical_reason')
                            require(isinstance(reason, str) and reason.strip(),
                                    label + ': explain identical smooth and grey renders')
                        else:
                            require(pixels not in seen, f'{label}/{key}: duplicate {colour} pass')
                        if colour == 'grey':
                            grey_pixels = pixels
                        seen.add(pixels)
            continue
        if stage == 'lod' and subject in plan.get('plane_views', {}):
            import plane_match
            plane_match.check(root, plan, subject, row, hashes)
        for key, file in sorted(views.items()):
            if plan['subjects'][subject] == 'sheet' and stage != 'lod':
                from PIL import Image
                with Image.open(root / file) as image:
                    require(image.format == 'PNG', label + ': expected PNG')
                    image.load()
            hashes.extend([key, digest(root / file)])
    return hashlib.sha256(json.dumps(hashes).encode()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('project', type=Path)
    p.add_argument('stage', choices=STAGES)
    p.add_argument('--pass-review', action='store_true',
                   help='Validate the current stage too and print its fingerprint')
    p.add_argument('--posture',metavar='SUBJECT',
                   help='Seal the reviewed head placement during grey, before facial refinement')
    args = p.parse_args()
    try:
        source = args.project / 'scope.json'
        plan = json.loads(source.read_text('utf8'))
        require(isinstance(plan['subjects'], dict) and plan['subjects'], 'Empty scope')
        full = levels.check_plan(plan)
        if 'facet_routes' in plan:
            from facets import check_routes
            check_routes(plan)
        if 'sheet' in full.values() or plan.get('character'):
            require(all(v == 'sheet' for v in full.values()),
                    'Use complete character and equipment sheets. Keep generic assets separate.')
            require(set(plan['fits']) - set(levels.scaled(plan)) == set(full), 'Declare fits for every subject')
            for name in full:
                fits = plan['fits'][name]
                require(isinstance(fits, list) and (fits or name in plan.get('unfitted', {})),
                        name + ': specify body fits or justify non-wearable status')
        require(set(plan.get('components', {})) == set(plan['subjects']) - set(plan.get('clips', {})), 'Plan components for every subject')
        anatomy_start.check_plan(plan)
        require(isinstance(plan.get('shape_fit',[]),list) and
                set(plan.get('shape_fit',[]))<=set(plan['subjects']),'Unknown shape fitting subject')
        require(set(plan.get('face_views', {})) <= set(plan['subjects']), 'Unknown facial subject')
        for family in ('moving', 'creatures', 'turntables'):
            require(isinstance(plan.get(family, []), list) and
                    set(plan.get(family, [])) <= set(plan['subjects']), 'Unknown ' + family + ' subject')
        states=poses.states(plan)
        posture_subjects=posture_scope(plan,states)
        if args.posture is not None:
            require(args.posture in posture_subjects and args.stage=='grey' and not args.pass_review,
                    'Use grey --posture SUBJECT for a declared posture subject')
        for subject, keys in full.items():
            facial=face_views(plan, subject, VIEWS if keys == 'sheet' else keys)
            require(subject not in posture_subjects or facial,'Declare facial views for posture review')
            if keys=='sheet':
                require(bool(facial)==(subject in states),subject+': declare full character and pose pair')
        if args.stage == 'lod':
            require(set(plan['lod_views']) == set(plan['subjects']) and
                    all(isinstance(v, list) and v for v in plan['lod_views'].values()),
                    'Plan all LOD views before reduction')
            import plane_match
            plane_match.check_plan(plan)
        previous = digest(source)
        for stage in STAGES[:STAGES.index(args.stage) + int(args.pass_review)]:
            previous = check(args.project, stage, plan, previous)
            seal = args.project / (stage + '.approved')
            if stage == args.stage and args.pass_review:
                seal.write_text(previous, encoding='ascii')
            else:
                require(seal.read_text('ascii').strip() == previous, stage + ': evidence changed since approval')
        if args.posture is not None:
            import posture
            grey=json.loads((args.project/'grey.json').read_text())
            require(grey['parent']==previous,'Stale reference for posture review')
            previous=posture.checkpoint(args.project,args.posture,grey['subjects'][args.posture],
                                        previous,write=True)[0]
        print(previous)
    except (KeyError, OSError, TypeError, ValueError, IndexError, AttributeError) as exc:
        p.error(f'BLOCKED: {exc}')


if __name__ == '__main__':
    main()
