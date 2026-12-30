"""Plan optional Pixal3D reference trials. Never invoke a model or download anything."""
import argparse
import json
from pathlib import Path
import sys

from detail import need, sha
from reference_views import check_bundle


def plan(bundle, root, output, seed=42, resolution=1024):
    cfg = check_bundle(bundle)
    need(cfg['fov_deg']>0, 'Select a reviewed perspective approximation or keep the CPU study')
    need(len(cfg['fit'])>=2, 'Reserve at least two fit cameras for a paired trial')
    need(resolution in (1024,1536) and type(seed) is int and seed>=0,'Check seed and resolution')
    script = root/'inference_mv.py'
    expected = ['--views_dir','--output','--seed','--resolution','--num_views']
    if not script.is_file() or not all(k in script.read_text(encoding='utf-8') for k in expected):
        return dict(status='OPTIONAL_UNAVAILABLE',trials=[],reason='No matching local inference_mv.py interface')
    trials = []
    for views in (1,len(cfg['fit'])):
        dest = (output/f'views-{views}.glb').absolute()
        need(not dest.exists() and not dest.is_symlink(), 'Use a fresh output destination')
        argv = [sys.executable,script.name,'--views_dir',str((bundle/'fit').resolve()),
                '--output',str(dest),'--num_views',str(views),'--resolution',str(resolution),
                '--seed',str(seed)]
        trials.append(dict(argv=argv,views=cfg['fit'][:views]))
    return dict(status='PLAN_ONLY',cwd=str(root.resolve()),script_sha256=sha(script),
                transforms_sha256=cfg['transforms_sha256'],
                images={k:cfg['views'][k]['sha256'] for k in cfg['fit']},trials=trials)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('bundle','checkout','output'):
        p.add_argument(name,type=Path)
    p.add_argument('--seed',type=int,default=42)
    p.add_argument('--resolution',type=int,default=1024)
    a = p.parse_args()
    print(json.dumps(plan(a.bundle,a.checkout,a.output,a.seed,a.resolution),indent=2))
