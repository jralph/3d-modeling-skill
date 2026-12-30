"""Check native captures and bind the evidence to its source and revision."""
import hashlib
import json
import math


def need(test, message):
    if not test:
        raise ValueError(message)


def sha(path):
    need(path.is_file() and path.stat().st_size, 'Missing evidence '+str(path))
    with path.open('rb') as f:
        h = hashlib.sha256()
        for chunk in iter(lambda: f.read(1048576), b''):
            h.update(chunk)
    return h.hexdigest()


def native(path, minimum, item):
    from PIL import Image
    with Image.open(path) as im:
        size = list(im.size)
        im.verify()
    need(max(size) >= minimum and item['native_px'] == size and item['resampled'] is False,
         f'{path}: native long edge must be at least {minimum} px')
    need(item['sha256'] == sha(path), f'{path}: stale image')
    return item['sha256']


def generation(root, path, item, hashes, minimum=2048):
    need(item['origin'] == 'generated' and item['prompt'].strip() and item['generator'].strip(),
         'Supply a new generation, not a crop')
    need(item['registration'].strip() and item['finding'].strip(), 'Review identity and framing')
    h = native(path, minimum, item)
    need(h not in hashes, 'Repeated generated panel')
    hashes.append(h)


def feature(root, source, item, hashes, revision, reference):
    """Validate one independent study. A box, if supplied, belongs to the anchor only."""
    need(item['anchor'] == sha(source), 'Feature anchor changed')
    need(item['revision'] == revision and item['verdict'] == 'PASS' and item['blockers'] == [],
         'Stale or rejected detail')
    if reference:
        path = root/item['image']
        need(sha(path) != item['anchor'], 'Portrait reused as detail')
        generation(root, path, item, hashes)
        return
    need(item['origin'] == 'camera' and item['finding'].strip(), 'Need direct renders')
    shots = item['shots']
    need(set(shots) == {'1','2','4','8'}, 'Incomplete zoom series')
    base = shots['1']['span_mm']
    frame = shots['1']['native_px']
    need(math.isfinite(base) and base > 0, 'Invalid camera span')
    for z, shot in shots.items():
        path = root/shot['image']
        h = native(path, 2048, shot)
        need(h != item['anchor'] and h not in hashes, 'Duplicate camera capture')
        need(shot['native_px'] == frame and math.isclose(shot['span_mm']*int(z), base, rel_tol=.001)
             and shot['focus'].strip() and shot['revision'] == revision, 'Wrong camera or revision')
        hashes.append(h)


def library(root, row, views, hashes, sheet, portraits):
    if sheet:
        entries = row['generations']
        need(set(entries) == set(views), 'Missing panel provenance')
        for key, name in views.items():
            full_character = portraits and key.startswith('full-')
            generation(root, root/name, entries[key], hashes, 4096 if full_character else 2048)
    if portraits:
        for key, entry in row['head_library']['views'].items():
            if not sheet:
                generation(root, root/views[key], row['generations'][key], hashes)
            for mode in ('bare','hair'):
                if mode in entry and not (mode == 'bare' and row['head_library']['state']=='bald'
                                          and sha(root/entry[mode]) == sha(root/views[key])):
                    generation(root, root/entry[mode], entry['generations'][mode], hashes)


def construction(root, row, hashes):
    from PIL import Image
    check = row['construction']
    need(check['revision'] == row['revision'] and check['verdict'] == 'PASS'
         and check['blockers'] == [], 'Stale construction review')
    for k in ('macro','meso','micro','filter_log','modifiers','sections','export'):
        hashes.append(sha(root/check[k]))
    for k in ('flat','smooth','styled','geometric_normals','shading_normals','curvature',
              'ao','depth','silhouette','wireframe','light_left','light_right','linear_exr'):
        path = root/check['diagnostics'][k]
        if k == 'linear_exr':
            with path.open('rb') as f:
                need(f.read(4) == b'\x76\x2f\x31\x01', 'Missing EXR')
        else:
            with Image.open(path) as im:
                im.verify()
        hashes.append(sha(path))
    need(sha(root/check['diagnostics']['light_left']) != sha(root/check['diagnostics']['light_right']),
         'Lighting did not move')
    path = root/check['audit']
    data = json.loads(path.read_text())
    need(data['revision'] == row['revision'] and data['objects'], 'Missing construction audit')
    for o in data['objects']:
        for key in ('source','evaluated'):
            edge = o[key]['median_mm']
            need(0 < edge < math.inf and o[key]['edges'] > 0, 'Invalid physical density')
        need(o['name'] in check['findings'] and check['findings'][o['name']].strip(),
             'Explain local density, modifiers and shape change per object')
    hashes.append(sha(path))


def modular(root, plan, subject, row, stage, hashes, portraits):
    import re
    from neck import verify
    character = bool(portraits) and (plan['subjects'][subject]=='sheet' or
        any(re.search(r'\b(torso|body|neck|character)\b', s.lower()) for s in plan['components'][subject]))
    config = plan.get('neck',{}).get(subject)
    if not character and not config:
        return
    need(config and config['interface'].strip() and config['head'] != config['body'],
         'Declare separate head and body and their shared neck')
    need(set([config['head'],config['body']]) <= set(plan['components'][subject]),
         'Missing modular components')
    if stage == 'reference':
        hashes.append(sha(root/row['anatomical_targets']))
        return
    data = json.loads((root/row['neck']).read_text())
    need(data['interface']==config['interface'], 'Wrong neck interface')
    verify(data, stage, row['revision'], config['lods'] if stage=='lod' else ['master'])
    for k in ('uncovered','fitted','landmarks','guard_loops'):
        hashes.append(sha(root/data[k]))
    hashes.append(sha(root/row['neck']))
