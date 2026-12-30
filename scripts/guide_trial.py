"""Compare an independent spatial guide with its stock control on unseen drawings."""
import argparse
import json
from pathlib import Path

import numpy as np

from assembly_index import local
from bilateral import extract, measure
from cameras import HORIZONTAL
from detail import need, sha
from reconcile import inspect_rig, pixels


def evaluate(reference, projection):
    paired = measure(reference, projection)
    delta = np.array(reference['edges_pct'])[6:96]-np.array(projection['edges_pct'])[6:96]
    return dict(outline_pct=float(np.abs(delta).mean()), bands=paired['bands'],
                frame_gap_pct=paired['relative_size_gap_pct'])


def trial(config, excluded=()):
    root = config.parent
    spec = json.loads(config.read_text())
    need(isinstance(spec['revision'], str) and spec['revision'].strip(), 'Identify this guide revision')
    fit, holdout = spec['fit'], spec['held_out']
    need(isinstance(fit, list) and isinstance(holdout, list) and 'front' in fit
         and ('left' in fit or 'right' in fit) and holdout and
         len(set(fit+holdout)) == len(fit)+len(holdout)
         and set(fit+holdout) == set(spec['views']) <= set(HORIZONTAL) - {'back'},
         'Fit front and at least one profile. Reserve distinct named views.')
    slack = spec['max_regression_pct']
    need(np.isfinite(slack) and slack >= 0, 'Specify a finite non-negative regression allowance')
    rigs, hashes, seen = {}, {}, set()
    for key in ('stock','fitted'):
        rigs[key], hashes[key], signatures = inspect_rig(local(root, spec[key]), excluded=excluded)
        seen.update(signatures)
    a,b = rigs['stock'], rigs['fitted']
    need(a['source_sha256'] != b['source_sha256'], 'Use a separate saved guide revision')
    need(all(a[k] == b[k] for k in ('engine','projection','frame','dimensions'))
         and all(np.allclose(a[k],b[k],rtol=0,atol=1e-6) for k in ('pivot','distance','scale')),
         'Match cameras, framing and render settings')
    scores, inputs = {}, {}
    for name, views in spec['views'].items():
        need(set(views) == {'reference','stock','fitted'}, 'Supply a drawing and two captures')
        samples = {role:extract(root, item, name.startswith('right')) for role,item in views.items()}
        h = samples['reference']['image_sha256']
        sig = pixels(local(root, views['reference']['image']))
        need(sig not in seen and h not in excluded, 'Use distinct original drawings for each view')
        seen.add(sig)
        inputs[name] = {k:{f:v for f,v in s.items() if f.endswith('_sha256')} for k,s in samples.items()}
        out = {}
        for role, rig in rigs.items():
            image = samples[role]['image_sha256']
            need(image == rig['shots'][name]['sha256'] and image != h, 'Capture differs from rig or drawing')
            out[role] = evaluate(samples['reference'], samples[role])
        out['change_pct'] = out['fitted']['outline_pct']-out['stock']['outline_pct']
        scores[name] = out

    means = {role:{key:float(np.mean([scores[k][key]['outline_pct'] for k in keys]))
                   for key in rigs} for role,keys in [('fit',fit),('held_out',holdout)]}
    regressions = [k for k in fit+holdout if scores[k]['change_pct'] > slack]
    reasons = ['regression at '+name for name in regressions]
    for role, pair in means.items():
        if pair['fitted'] >= pair['stock']:
            reasons.append('no mean improvement on '+role)
    controls = sha(local(root,spec['controls']))
    need(controls not in excluded, 'Cannot use a withheld file as controls')
    return dict(revision=spec['revision'],config=sha(config),controls=controls,
                rigs=hashes,inputs=inputs,means=means,views=scores,
                decision='REJECT' if reasons else 'REVIEW',reasons=reasons)


def check(root, spec, manifest, hashes, excluded, first):
    config, report = (local(root, spec[k]) for k in ('config','report'))
    data = trial(config, excluded)
    need(json.loads(report.read_text()) == data and data['decision'] == 'REVIEW'
         and data['rigs']['fitted'] == manifest and data['revision'] == spec['revision'], 'Stale, rejected or unrelated guide trial')
    stock = local(root, spec['stock_source'])
    inspect_rig(local(config.parent, json.loads(config.read_text())['stock']), stock, excluded)
    prefix = spec.get('prefix', '')
    need(all(items['reference']['image_sha256'] == first.get(prefix+k)
             for k,items in data['inputs'].items()),
         'Use the archived first-pass drawings for the trial')
    need(all(isinstance(spec[k],str) and spec[k].strip() for k in ('landmarks','uncertainty','retest'))
         and spec['verdict']=='PASS' and spec['blockers']==[], 'Unresolved volume review')
    hashes.extend([sha(config),sha(report),sha(stock),sha(local(root,spec['review']))])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--exclude', type=Path, action='append', default=[])
    args = parser.parse_args()
    result = trial(args.config, {sha(p) for p in args.exclude})
    with args.output.open('x') as out:
        json.dump(result, out, indent=2, allow_nan=False)
        out.write('\n')
    print(result['decision'], result['means'], result['reasons'])
    if result['decision'] == 'REJECT':
        raise SystemExit(1)
