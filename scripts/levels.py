"""Scale the evidence to the asset. Plan and check standard, light and clip subjects.

Full subjects keep the complete protocol in gate.py. Every level keeps references first,
a work sheet, the four stages, a pass or repair decision, a fresh images-only reviewer and one ledger.
"""
import argparse
import hashlib
import json
from pathlib import Path

import motion
from assembly_index import local
from decisions import note as text
from detail import need, sha

LEVELS = ('standard', 'light', 'clip')
# The lowest level each kind may use. Any asset may be raised.
LOWEST = dict(character='full', base='full', boss='full',
              gear='standard', creature='standard', building='standard',
              scenery='light', clutter='light')
RANK = dict(light=0, standard=1, full=2)
PORTRAIT = {'face', 'facial', 'head', 'body', 'eyes'}
ROUND = ('front', 'left54', 'left', 'back', 'right54', 'right')
SHEETS = dict(
    gear=('front', 'left54', 'left', 'back', 'opening', 'detail', 'play'),
    creature=ROUND + ('top', 'low', 'head-front', 'head-left54', 'action', 'play'),
    building=ROUND + ('top', 'approach', 'entrance', 'join', 'scale', 'play'),
    scenery=('left54', 'back', 'ground', 'repeat', 'play'),
    clutter=('left54', 'back', 'group', 'play'))
WORN = ('front', 'side', 'back', 'move')
TECHNIQUES = ('normal map', 'roughness, metal and occlusion maps', 'procedural noise', 'subsurface scattering',
              'instancing', 'vertex animation', 'emissive', 'bloom')
CORE = ('front', 'left54', 'left', 'back')
ANCHORS = dict(standard=('front', 'left54', 'left', 'back'), light=())
CHECKS = dict(
    gear=('construction', 'attachment', 'neighbours', 'motion', 'both_bodies'),
    creature=('support', 'joints', 'silhouette', 'motion', 'attachments'),
    building=('scale', 'entrance', 'collision', 'joins', 'roof', 'repeats', 'ground'),
    scenery=('scale', 'ground', 'repeats', 'collision', 'readability'),
    clutter=('scale', 'contact', 'repeats', 'collision', 'shared_material'))
PASSES = dict(standard=('normals', 'wireframe', 'ids'), light=('wireframe',))


def both_bodies(label, names, bodies, reason):
    """Human work covers a man and a woman unless the plan explains why only one applies."""
    need(isinstance(names, list) and names and len(set(names)) == len(names), label + ': list bodies')
    need(isinstance(bodies, dict) and set(names) <= set(bodies), label + ': unknown body')
    kinds = set()
    for name in names:
        body = bodies[name]
        need(body.get('kind') in ('male', 'female', 'creature') and text(body.get('file'))
             and text(body.get('skeleton')), f'{label}: give {name} a kind, file and skeleton')
        kinds.add(body['kind'])
    need(not kinds & {'male', 'female'} or {'male', 'female'} <= kinds or text(reason),
         label + ': check male and female bodies, or explain single_body')


def scaled(plan):
    return {k: v for k, v in plan['subjects'].items() if isinstance(v, str) and v != 'sheet'}


def views(plan, subject):
    """All stills required at grey and textured."""
    if plan['subjects'][subject] == 'clip':
        return list(motion.views(plan['clips'][subject]))
    asset = plan['assets'][subject]
    result = list(SHEETS[asset['kind']]) + list(asset.get('extra_views', []))
    if asset['kind'] == 'gear':
        result += [f'{fit}-{view}' for fit in plan['fits'][subject] for view in WORN]
    if asset.get('interior'):
        result.append('interior')
    return result


def passes(plan, subject):
    """Diagnostic pass to the views it covers. Grey itself covers every view."""
    level = plan['subjects'][subject]
    if level == 'clip':
        return {}
    keys = views(plan, subject)
    core = [v for v in CORE if v in keys] if level == 'standard' else ['left54']
    return {name: core for name in PASSES[level]}


def check_plan(plan):
    """Return the subjects that keep the complete protocol."""
    subjects = plan['subjects']
    small = scaled(plan)
    for name, level in small.items():
        need(level in LEVELS, name + ': use sheet, a view list, standard, light or clip')
    assets, clips = plan.get('assets', {}), plan.get('clips', {})
    need(isinstance(assets, dict) and set(assets) <= set(subjects), 'Unknown asset record')
    need(isinstance(clips, dict) and set(clips) == {k for k, v in small.items() if v == 'clip'},
         'Plan every clip under clips')
    for name, asset in assets.items():
        need(asset.get('kind') in LOWEST, name + ': unknown asset kind')
        level = small.get(name, 'full')
        need(level != 'clip' and RANK[level] >= RANK[LOWEST[asset['kind']]],
             f'{name}: a {asset["kind"]} needs {LOWEST[asset["kind"]]} evidence or higher')
    portraits = (set(plan.get('pose_pairs', {})) | set(plan.get('pose_pairs', {}).values())
                 | set(plan.get('neck', {})) | set(plan.get('anatomy', {}))
                 | set(plan.get('face_views', {})) | set(plan.get('posture_subjects', [])))
    for name, level in small.items():
        need(name not in portraits, name + ': characters, heads and base bodies need full evidence')
        if level == 'clip':
            motion.check_plan(name, clips[name], plan.get('bodies', {}))
            continue
        asset = assets.get(name)
        need(asset, name + ': record the asset kind and why this level suits it')
        need(text(asset.get('reason')) and text(asset.get('distance')),
             name + ': give the reason for this level and the closest play distance')
        need(type(asset.get('triangles')) is int and asset['triangles'] > 0,
             name + ': set a triangle budget')
        parts = plan['components'].get(name)
        need(isinstance(parts, list) and parts and len(set(parts)) == len(parts),
             name + ': list components')
        creature = asset['kind'] == 'creature'
        need(creature or not PORTRAIT & {p.strip().lower() for p in parts},
             name + ': a human head or body needs full evidence')
        need(not creature or name in plan.get('creatures', []), name + ': list this subject in creatures')
        extra = asset.get('extra_views', [])
        need(isinstance(extra, list) and all(text(v) for v in extra), name + ': name extra views')
        if asset['kind'] == 'gear':
            fits = plan.get('fits', {}).get(name)
            both_bodies(name, fits, plan.get('bodies'), asset.get('single_body'))
            slots = plan.get('slots')
            need(isinstance(slots, list) and len(set(slots)) == len(slots) and asset.get('slot') in slots,
                 name + ': choose one of the project equipment slots')
            touching = asset.get('neighbours')
            need(isinstance(touching, list) and set(touching) <= set(slots)-{asset['slot']}
                 and (touching or text(asset.get('alone'))), name + ': list neighbouring slots or explain alone')
        if asset['kind'] == 'building':
            need(type(asset.get('interior')) is bool, name + ': say whether players can go inside')
        keys = views(plan, name)
        need(len(set(keys)) == len(keys), name + ': repeated view name')
    return {k: v for k, v in subjects.items() if k not in small}


def picture(root, name):
    from PIL import Image
    path = local(root, name)
    result = sha(path)
    with Image.open(path) as im:
        need(im.format in ('PNG', 'JPEG', 'WEBP') and min(im.size) >= 64, 'Invalid image: ' + name)
        rgb = im.convert('RGB')
        pixels = hashlib.sha256(repr(rgb.size).encode()+rgb.tobytes()).hexdigest()
    return result, pixels


def pictures(root, files, expected, label, hashes):
    need(isinstance(files, dict) and set(files) == set(expected),
         f'{label}: images must be exactly ' + ', '.join(sorted(expected)))
    seen, result = {}, {}
    for key in sorted(files):
        result[key], pixels = picture(root, files[key])
        need(pixels not in seen, f'{label}: {key} repeats {seen.get(pixels)}')
        seen[pixels] = key
        hashes.extend([key, result[key]])
    return result


def blind(root, stage, row, current, targets, hashes, label):
    """A fresh critic sees references and candidates only. At reference there is nothing to pair."""
    record = row['blind']
    if record.get('available') is False:
        raise ValueError(label + ': independent review unavailable. Self-review remains provisional')
    need(record['stage'] == stage and record['revision'] == row['revision']
         and all(record[k] is True for k in ('independent', 'fresh_context', 'images_only', 'before_feedback'))
         and record['verdict'] == 'PASS' and record['blockers'] == [] and text(record['reviewer']),
         label + ': missing, rejected or stale blind review')
    need(set(record['views']) == set(current), label + ': incomplete blind review')
    hashes.append(sha(local(root, record['report'])))
    for key, seen in record['views'].items():
        need(seen['verdict'] == 'PASS' and text(seen['finding']) and seen['candidate_sha256'] == current[key],
             f'{label}: blind critic did not accept the current {key}')
        if targets:
            need(seen['reference_sha256'] in targets(key), f'{label}: compare {key} with its frozen reference')


def planes(root, plan, subject, row, hashes, label):
    """Patches are drawn straight into the game mesh, so one triangle can be a whole plane."""
    asset = plan['assets'][subject]
    record = row['mesh']
    need(record['revision'] == row['revision'], label + ': stale mesh')
    mesh = local(root, record['obj'])
    hashes.append(sha(mesh))
    if plan.get('style') != 'high-res-low-poly':
        with mesh.open(encoding='utf8') as lines:
            count = sum(max(len(line.split('#')[0].split())-3, 0) for line in lines if line.startswith('f '))
    else:
        from facets import analyse, guided
        result = analyse(mesh, local(root, record['labels']))
        saved = local(root, record['measurements'])
        need(json.loads(saved.read_text('utf8')) == result, label + ': stale facet measurements')
        need(all(g['connected'] for g in result['groups'].values()), label + ': disconnected visual facets')
        single = sum(g['triangles'] == 1 for g in result['groups'].values())
        routed = subject in plan.get('facet_routes', {})
        if routed:
            guided(root, record, mesh, hashes)
        need(routed or single*2 <= len(result['groups']) or text(record.get('single_reason')),
             label + ': most planes are single triangles. Design the planes or explain single_reason')
        need(text(record.get('plane_finding')), label + ': describe the designed planes')
        hashes.extend([sha(local(root, record['labels'])), sha(saved)])
        count = result['triangles']
    need(0 < count <= asset['triangles'], f'{label}: {count} triangles, budget {asset["triangles"]}')


def fits(root, plan, subject, row, hashes, label):
    asset = plan['assets'][subject]
    need(set(row['fit_checks']) == set(plan['fits'][subject]), label + ': incomplete fit reviews')
    for name, item in row['fit_checks'].items():
        where = f'{label}/{name}'
        need(item['revision'] == row['revision'] and item['verdict'] == 'PASS' and item['blockers'] == []
             and item['actual_body'] is True and text(item['reviewer']), where + ': unresolved fit')
        body = sha(local(root, plan['bodies'][name]['file']))
        need(item['body_sha256'] == body, where + ': fitted to a different body')
        need(set(item['worn_with']) == set(asset['neighbours'])
             and all(text(v) for v in item['worn_with'].values()), where + ': test every neighbouring slot')
        need(text(item['clips']) and text(item['hidden_skin']) and text(item['widest_gap']),
             where + ': record movement, hidden skin and the widest gap')
        hashes.extend([body, sha(local(root, item['report']))])


def check(root, stage, plan, subject, row, hashes):
    """Returns the current images, for finding references."""
    level = plan['subjects'][subject]
    label = f'{stage}/{subject}'
    clip = plan['clips'][subject] if level == 'clip' else None
    kind = None if clip else plan['assets'][subject]['kind']
    if stage == 'reference':
        files = row['views']
        needed = set(motion.references(clip) if clip else ANCHORS[level])
        need(isinstance(files, dict) and files and needed <= set(files),
             label + ': missing reference images ' + ', '.join(sorted(needed-set(files or {}))))
        current = pictures(root, files, files, label, hashes)
        hashes.append(sha(local(root, row['work_sheet'])))
        need(set(row['sources']) == set(files) and all(text(v) for v in row['sources'].values()),
             label + ': record where each reference came from')
        if clip:
            source = row['motion_source']
            need(all(text(source.get(k)) for k in ('origin', 'licence', 'uses')),
                 label + ': record the reference clip origin, licence and what it is used for')
            hashes.append(sha(local(root, source['file'])))
        blind(root, stage, row, current, None, hashes, label)
        return current
    library = json.loads((root/'reference.json').read_text('utf8'))['subjects'][subject]['views']
    frozen = {k: sha(local(root, v)) for k, v in library.items()}
    expected = plan['lod_views'][subject] if stage == 'lod' else views(plan, subject)
    need(isinstance(expected, list) and expected, label + ': plan views')
    if stage == 'lod':
        master = json.loads((root/'textured.json').read_text('utf8'))['subjects'][subject]['views']
        frozen.update({'master-'+k: sha(local(root, v)) for k, v in master.items()})
    current = pictures(root, row['views'], expected, label, hashes)
    need(not set(current.values()) & set(frozen.values()), label + ': reference used as a capture')
    pairs = motion.views(clip) if clip else {}

    def targets(key):
        return {frozen[pairs[key]]} if key in pairs and stage != 'lod' else set(frozen.values())
    blind(root, stage, row, current, targets, hashes, label)
    need(row['discrepancies'] == [], label + ': unresolved design differences')
    if stage == 'lod':
        return current
    if stage == 'textured':
        need(row['native_engine'] is True, label + ': capture the finished asset in the game engine')
        hashes.append(sha(local(root, row['capture_log'])))
    if clip:
        motion.check(root, stage, subject, clip, row, hashes, plan)
        return current
    for name in plan['components'][subject]:
        need(text(row['components'].get(name)), f'{label}: record a finding for {name}')
    need(set(row['components']) == set(plan['components'][subject]), label + ': unknown component')
    need(set(row['checks']) == set(CHECKS[kind]) and all(text(v) for v in row['checks'].values()),
         label + ': answer ' + ', '.join(CHECKS[kind]))
    planes(root, plan, subject, row, hashes, label)
    if kind == 'gear':
        fits(root, plan, subject, row, hashes, label)
    if kind == 'creature':
        moved = row['motion_check']
        need(moved['revision'] == row['revision'] and moved['verdict'] == 'PASS', label + ': unresolved motion')
        shots = [moved[k] for k in ('rest', 'extreme', 'restored')]
        need(len(set(shots)) == 3, label + ': capture rest, extreme and restored separately')
        hashes.extend(picture(root, shot)[0] for shot in shots)
        hashes.append(sha(local(root, moved['report'])))
    if stage == 'grey':
        plan_passes = passes(plan, subject)
        need(set(row['passes']) == set(plan_passes), label + ': passes must be ' + ', '.join(plan_passes))
        for name, keys in plan_passes.items():
            extra = pictures(root, row['passes'][name], keys, f'{label}/{name}', hashes)
            need(not set(extra.values()) & set(current.values()), f'{label}: duplicate {name} pass')
    return current


def sheet(plan, subject):
    """A work sheet the modeller fills in. It approves nothing."""
    level = plan['subjects'][subject]
    clip = plan['clips'][subject] if level == 'clip' else None
    lines = [f'# {subject}', '']
    if clip:
        lines += [f'Clip, {clip["type"]}, on {", ".join(clip["bodies"])}.']
        refs = motion.references(clip)
    else:
        asset = plan['assets'][subject]
        lines += [f'{asset["kind"].title()}, {level} level. {asset["reason"]}', '',
                  f'Closest play distance: {asset["distance"]}. Budget: {asset["triangles"]:,} triangles.']
        refs = ANCHORS[level] or ('at least one image',)

    def block(title, items):
        lines.extend(['', '## '+title, ''] + [f'- [ ] {item}' for item in items])
    block('Reference', refs)
    block('Grey and textured images', views(plan, subject))
    if clip:
        block('Measured limits', [f'{k}: {v:g}' for k, v in motion.limits(clip).items()])
        block('Motion notes', motion.NOTES)
    else:
        block('Extra grey passes', [f'{k}: {", ".join(v)}' for k, v in passes(plan, subject).items()])
        block('Components', plan['components'][subject])
        block('Checks', CHECKS[plan['assets'][subject]['kind']])
        block('Techniques: use, later or not needed, and why', TECHNIQUES)
    block('Every stage', ['fresh images-only review', 'three quality decisions and findings',
                          'pass or repair recorded in the ledger'])
    return '\n'.join(lines)+'\n'


def main():
    cli = argparse.ArgumentParser(description='Print the work sheet for one scaled subject')
    cli.add_argument('project', type=Path)
    cli.add_argument('subject')
    args = cli.parse_args()
    try:
        plan = json.loads((args.project/'scope.json').read_text('utf8'))
        check_plan(plan)
        need(args.subject in scaled(plan), 'Full subjects use scripts/sheet.py')
        print(sheet(plan, args.subject), end='')
    except (KeyError, TypeError, ValueError, AttributeError, OSError) as exc:
        cli.error(f'BLOCKED: {exc}')


if __name__ == '__main__':
    main()
