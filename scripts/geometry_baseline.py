"""Record a verified grey baseline without changing approvals or design authority."""
import argparse
import json
from pathlib import Path

from assembly_index import local
from detail import need, sha
from gate import check


def snapshot(root, subject):
    def read(name):
        return json.loads((root/name).read_text())
    plan = read('scope.json')
    previous = sha(root/'scope.json')
    seals = {}
    for stage in ('reference', 'grey'):
        previous = check(root, stage, plan, previous)
        need((root/(stage+'.approved')).read_text().strip() == previous, 'Unapproved or stale '+stage)
        seals[stage] = previous
    reference = read('reference.json')['subjects'][subject]
    grey = read('grey.json')['subjects'][subject]
    art = reference['identity']['original']
    turns = grey['turntables']
    need(turns, 'Only reviewed anatomical or explicitly scoped subjects can be registered')
    return dict(subject=subject, revision=grey['revision'], seals=seals,
                original=art, original_sha256=sha(local(root, art)),
                geometry={k: dict(source=v['source'], source_sha256=sha(local(root, v['source'])),
                                  manifest_sha256=v['manifest_sha256']) for k,v in turns.items()})


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('project', type=Path)
    p.add_argument('subject')
    p.add_argument('record', type=Path)
    p.add_argument('--verify',action='store_true')
    args = p.parse_args()
    try:
        record = snapshot(args.project,args.subject)
        if args.verify:
            need(json.loads(args.record.read_text()) == record, 'The geometric baseline changed')
        else:
            with args.record.open('x') as dest:
                json.dump(record,dest,indent=2)
        print(record['seals']['grey'])
    except (KeyError, OSError, ValueError, IndexError, TypeError, AttributeError) as exc:
        p.error('BLOCKED: '+str(exc))
