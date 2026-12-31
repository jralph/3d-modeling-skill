"""Check stage-specific decisions and carry colour questions across sealed reviews."""
from pathlib import Path

from decisions import note
from reconstruct import load, need, sha

AXES = ('design_fidelity', 'geometric_quality', 'artistic_quality')
RESOLUTIONS = {
    'geometry': 'fixed',
    'shading': 'fixed',
    'texture-dependent': 'verified',
    'reference-inconsistency': 'reconciled',
    'artistic-improvement': 'accepted',
}


def evidence(root, name):
    need(note(name) and not Path(name).is_absolute(), 'Use project-relative finding evidence')
    path = (root / name).resolve()
    need(root.resolve() in path.parents and path.is_file() and path.stat().st_size,
         'Missing or external finding evidence: ' + name)
    return sha(path)


def check(root, stage, subject, row, views, hashes):
    """Called in stage order, after verifying the incoming approval chain."""
    label = f'{stage}/{subject}: '
    review = row.get('visual_review')
    need(isinstance(review, dict) and review.get('revision') == row['revision'],
         label + 'missing or stale visual_review')
    need(review.get('stage') == stage and isinstance(review.get('findings'), list),
         label + 'record this stage and its findings, even when empty')
    pending = {}
    if stage == 'textured':
        grey = load(root / 'grey.json')['subjects'][subject]['visual_review']
        pending = {item['id']: item for item in grey['findings'] if item['status'] == 'deferred'}

    seen = set()
    deferred = False
    for item in review['findings']:
        key = item.get('id')
        need(note(key) and key == key.strip() and key.casefold() not in seen,
             label + 'missing or repeated finding ID')
        seen.add(key.casefold())
        where = label + key + ': '
        kind = item.get('kind')
        need(kind in RESOLUTIONS, where + 'unknown finding kind')
        affected = item.get('views')
        need(isinstance(affected, list) and affected and len(affected) == len(set(affected))
             and set(affected) <= set(views), where + 'invalid affected views')
        need(note(item.get('observation')) and note(item.get('reason')),
             where + 'describe the observation and decision')
        report = evidence(root, item.get('report'))
        hashes.append(report)
        texture = kind == 'texture-dependent'
        waiting = stage == 'grey' and texture
        expected = 'deferred' if waiting else RESOLUTIONS[kind]
        need(item.get('status') == expected, where + 'must be ' + expected)
        if texture:
            need(note(item.get('test')), where + 'specify the appearance test')
            if waiting:
                deferred = True
                form = evidence(root, item.get('form_evidence'))
                need(form != report, where + 'show separate support for the form assessment')
                hashes.append(form)
            else:
                need(note(item.get('result')), where + 'record the observed result')
        if kind == 'reference-inconsistency':
            source = row if stage == 'reference' else load(root / 'reference.json')['subjects'][subject]
            canonical = (load(root / source['composition']['config'])['canonical']
                         if 'composition' in source else source['views'])
            need(item.get('authority') in canonical and note(item.get('conflict')),
                 where + 'identify conflicting cues and a locked canonical view')
        if kind == 'artistic-improvement':
            need(item.get('identity_preserved') is True and note(item.get('benefit'))
                 and note(item.get('tradeoff')), where + 'justify the improvement and preserved design')
        if key in pending:
            old = pending.pop(key)
            need(texture and set(old['views']) <= set(affected) and old['test'] == item['test'],
                 where + 'keep the deferred classification, views and test')
            need(report not in (evidence(root, old['report']), evidence(root, old['form_evidence'])),
                 where + 'supply fresh textured evidence')

    need(not pending, label + 'missing texture retests: ' + ', '.join(sorted(pending)))
    for axis in AXES:
        expected = 'PENDING' if deferred and axis == 'artistic_quality' else 'PASS'
        need(review.get(axis) == expected and note(review.get('reasons', {}).get(axis)),
             label + axis + ' needs an explanation and ' + expected)
