"""Build portable component sheets and bind their source captures to stage review."""
import argparse
import base64
import html
import json
from pathlib import Path

from PIL import Image

from detail import need, sha

ANGLES = ('front', 'side', 'back')


def label(value):
    need(isinstance(value, str) and value.strip(), 'Expected a non-empty label')
    return html.escape(value)


def local(root, name):
    path = (root / name).resolve()
    need(root.resolve() in path.parents, 'Evidence outside project')
    return path


def build(root, record, parts, stage, revision, hashes, moving=False):
    need(record['stage'] == stage and stage in ('grey', 'textured')
         and record['revision'] == revision, 'Stale component index')
    need(set(record['parts']) == set(parts) and len(parts) == len(set(parts)) > 0,
         'Incomplete component index')
    seen = set()

    def panel(filename, title):
        p = local(root, filename)
        need(p not in seen, 'Reused component capture')
        seen.add(p)
        hashes.append(sha(p))
        with Image.open(p) as im:
            need(im.format in ('PNG', 'JPEG', 'WEBP') and min(im.size) >= 64, 'Invalid capture')
            im.load()
            fmt = im.format.lower()
        data = base64.b64encode(p.read_bytes()).decode('ascii')
        return f'<figure><img alt="{title}" src="data:image/{fmt};base64,{data}"><figcaption>{title}</figcaption></figure>'

    body = []
    total = 0
    for part in parts:
        obj = record['parts'][part]
        count = obj['triangles']
        need(type(count) is int and count > 0, 'Expected evaluated triangle count')
        total += count
        anchors = obj['attachment']
        need(set(obj['views']) == set(ANGLES), 'Supply front, side and back')
        body.append(f'<section><div><h2>{label(part)}</h2>{count:,} triangles<p>{label(anchors)}</p></div>')
        for view in ANGLES:
            body.append(panel(obj['views'][view], view.title()))
        body.append('</section>')
    need(total == record['total_triangles'], 'Part counts do not match assembly')
    body.append('<section><h2>Assembly</h2>')
    for view in ANGLES:
        body.append(panel(record['assembled'][view], view.title()))
    body.append('</section>')
    if moving or record.get('motion'):
        motion = record['motion']
        need(motion['revision'] == revision and motion['verdict'] == 'PASS', 'Motion review unresolved')
        hashes.append(sha(local(root, motion['report'])))
        body.append('<section><h2>Motion</h2>')
        for state in ('rest', 'extreme', 'restored'):
            body.append(panel(motion[state], state.title()))
        body.append('</section>')
    style = ('body{max-width:1300px;margin:3% auto;padding:0 2%;background:#10181c;color:#f2e9d6;'
             'font:16px/1.5 system-ui}h1,h2{font-family:Georgia,serif}h2{margin:0}p,small,figcaption{'
             'color:#b0cbc8}section{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));'
             'gap:12px;border-top:1px solid #47535a;align-items:center;padding:18px 0;'
             'overflow-wrap:anywhere}figure{margin:0;text-align:center}img{width:100%}'
             '@media(max-width:740px){section{grid-template-columns:repeat(3,minmax(0,1fr));gap:4px}'
             'section>:first-child{grid-column:1/-1}}')
    return ('<!doctype html><html lang="en-GB"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>Assembly · {label(revision)}</title><style>{style}</style>'
            f'<small>{label(stage)} · {label(revision)}</small><h1>{label(record["subject"])}</h1>'
            f'<p>{len(parts)} components · {total:,} evaluated triangles</p>'+''.join(body)+'</html>')


def check(root, plan, subject, row, stage, hashes):
    parts = plan['components'][subject]
    moving = subject in plan.get('moving', []) or subject in plan.get('creatures', [])
    if len(parts) == 1 and not moving and 'assembly_index' not in row:
        return
    paths = row.get('assembly_index')
    need(isinstance(paths, dict), 'Missing assembly index')
    src, sheet = (local(root, paths[k]) for k in ('manifest', 'sheet'))
    data = json.loads(src.read_text('utf8'))
    need(data['subject'] == subject, 'Wrong assembly subject')
    result = build(root, data, parts, stage, row['revision'], hashes, moving)
    need(sheet.read_text('utf8') == result, 'Stale assembly sheet')
    hashes.extend([sha(src), sha(sheet)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('manifest')
    parser.add_argument('sheet')
    args = parser.parse_args()
    spec = json.loads(local(args.root, args.manifest).read_text('utf8'))
    sheet = build(args.root, spec, list(spec['parts']), spec['stage'], spec['revision'], [])
    output = local(args.root, args.sheet)
    need(output.suffix.lower() == '.html', 'Write a separate HTML sheet')
    output.write_text(sheet, encoding='utf8')


if __name__ == '__main__':
    main()
