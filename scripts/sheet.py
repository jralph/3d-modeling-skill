"""Plan or assemble a single matched reference, geometry or engine sheet. Python 3.9+."""
import argparse
import json
from html import escape
from pathlib import Path
from urllib.parse import quote

diagnostics = dict(smooth='same master and neutral grey lighting with smooth shading',
                   matcap='procedural curvature shading', normals='view-space unit normal RGB',
                   ao='geometry-only ambient occlusion', wireframe='visible topology on clay',
                   depth='linear camera depth, fixed range per group', ids='flat stable component IDs')
angles = dict(front=(0, 0), left54=(-54, 0), right54=(54, 0),
              left=(-90, 0), right=(90, 0), back=(180, 0),
              top=(0, 90), down54=(0, 54), up54=(0, -54))
regions = ['full', 'shins-feet', 'legs', 'torso', 'head']
overview = ['head-front', 'head-left', 'full-front', 'full-left54',
            'full-back', 'torso-front']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('stage', choices=['reference', 'grey', 'red', 'blue', 'green', 'engine', *diagnostics])
    parser.add_argument('title')
    parser.add_argument('--state',choices=['base','equipped','equipment'],
                        help='Choose base or equipped for character sheets. Bare equipment retains 33 views.')
    parser.add_argument('--build', action='store_true')
    parser.add_argument('--link', type=Path, action='append', default=[])
    parser.add_argument('--details', nargs=4, default=regions[1:])
    args = parser.parse_args()
    labels = dict(zip(regions, ['full'] + args.details))
    root = args.directory / args.stage
    root.mkdir(exist_ok=True, parents=True)
    shots = {}
    for region in regions:
        for view, (yaw, elevation) in angles.items():
            if region != 'full' and elevation:
                continue
            key = f'{region}-{view}'
            shots[key] = dict(file=key+'.png', region=region, view=view,
                              yaw=yaw, elevation=elevation)
    plan = dict(title=args.title, stage=args.stage, labels=labels, shots=shots)
    for project in (args.directory.resolve(), *args.directory.resolve().parents):
        if not (project/'scope.json').is_file():
            continue
        scope = json.loads((project/'scope.json').read_text())
        subject = args.directory.resolve().relative_to(project).as_posix()
        if scope.get('subjects',{}).get(subject)=='sheet':
            from poses import states
            expected=states(scope).get(subject,'equipment')
            if args.state and args.state!=expected:
                parser.error('State differs from project pose pairs')
            args.state=expected
        break
    if args.state in ('base','equipped'):
        from poses import POSES
        plan['state']=args.state
        labels['poses']='Full-body poses · '+('modesty underwear' if args.state=='base' else 'clothed')
        for key,(name,tilt) in POSES.items():
            shots[key]=dict(file=key+'.png',region='poses',view=name,yaw=0,elevation=0,
                            arms_below_horizontal=tilt,framing='shared-full-span',
                            projection='orthographic',state=args.state,minimum_reference_px=4096)
    keys = dict(grey='studio', red='grazing left', blue='grazing right', green='overhead')
    if args.stage in keys:
        plan['capture'] = dict(source='in-engine', mesh='original-full-resolution',
                               lod_switching=False, simplification=False, textures=False,
                               material='uniform matte ' + args.stage, vertex_colours=False,
                               camera_relative_key=keys[args.stage], fill='soft')
    if args.stage in diagnostics:
        plan['capture'] = dict(source='in-engine', mesh='original-full-resolution',
                               lod_switching=False, simplification=False, textures=False,
                               diagnostic=diagnostics[args.stage])
    if args.stage == 'engine':
        plan['capture'] = dict(source='in-engine', mesh='original-full-resolution',
                               lod_switching=False, simplification=False, textures=True)
    if 'capture' in plan:
        plan['capture']['background'] = dict(
            check='local edge contrast in colour and greyscale',
            fallback='matched light and dark pair',
            preserve_raw=args.stage in diagnostics,
            affects_lighting=False)
    path = root / 'plan.json'
    if path.exists() and json.loads(path.read_text('utf8')) != plan:
        parser.error('Different sheet already here. Use a fresh directory.')
    path.write_text(json.dumps(plan, indent=2), encoding='utf8')
    if not args.build:
        print(path)
        return
    from PIL import Image
    import os
    issues = []
    for shot in shots.values():
        try:
            with Image.open(root / shot['file']) as im:
                if im.format != 'PNG':
                    issues.append(shot['file']+' requires PNG')
                im.load()
        except OSError as err:
            issues.append(str(err))
    if issues:
        parser.error('\n'.join(issues))
    if 'poses' in labels:
        from poses import POSES,distinct
        distinct(root/shots[k]['file'] for k in ('full-front',*POSES))
    title = escape(args.title) + ' · ' + args.stage.upper()
    parts = [f'<!doctype html><meta charset=utf-8><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>',
             """<style>
body{margin:0;background:#abb6c0;color:#101820;font:15px system-ui}
article{background:radial-gradient(ellipse,#dfe6ea,#95a1ae);padding:2vw;break-inside:avoid}
h1,h2{margin:0 0 1rem;text-transform:uppercase;letter-spacing:.04em}
section{display:grid;grid-template-columns:repeat(6,1fr);gap:1vw}
article:last-of-type:has(figure:nth-child(2):last-child) section{grid-template-columns:1fr 1fr}figure{margin:0;text-align:center;text-transform:uppercase;font-size:clamp(10px,1vw,18px)}
img{width:100%;aspect-ratio:2/3;object-fit:contain;display:block;margin-bottom:.6em}
a{color:inherit;display:inline-block;margin:1em}
figure a{margin:0;display:block}
@media screen and (max-width:850px){section{grid-template-columns:repeat(2,1fr);gap:14px}}
@page{size:landscape;margin:6mm}
@media print{article{break-before:page;padding:1vw}article:first-of-type{break-before:auto}
img{height:25vh}article:first-of-type img{height:55vh}}
</style>"""]
    for name, keys in [('Overview', overview)] + [
            (escape(labels[r]), [k for k, s in shots.items() if s['region'] == r]) for r in labels]:
        parts.append(f'<article><h1>{title}</h1><h2>{name}</h2><section>')
        for key in keys:
            src = shots[key]['file']
            shot = shots[key]
            label = escape(labels[shot['region']]) + ' ' + shot['view'].replace('54', ' 54°')
            parts.append(f'<figure><a href="{src}"><img src="{src}" alt="{label}"></a><figcaption>{label}</figcaption></figure>')
        parts.append('</section></article>')
    for link in args.link:
        href = quote(Path(os.path.relpath(link, root)).as_posix())
        parts.append(f'<a href="{href}">{escape(str(link))}</a>')
    out = root / 'index.html'
    out.write_text('\n'.join(parts), encoding='utf8')
    print(out, len(shots), 'images checked')


if __name__ == '__main__':
    main()
