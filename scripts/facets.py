"""Check designed facet groups on a triangulated evaluated OBJ. Python 3.9+."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def analyse(obj, labels):
    verts, faces = [], []
    with obj.open(encoding='utf8') as stream:
        for line in stream:
            fields = line.split('#')[0].split()
            if fields[:1] == ['v']:
                verts.append([float(v) for v in fields[1:4]])
            elif fields[:1] == ['f']:
                if len(fields) != 4:
                    raise ValueError('Triangulate an evaluated copy first')
                tri = []
                for token in fields[1:]:
                    n = int(token.split('/')[0])
                    i = n-1 if n > 0 else len(verts)+n
                    if not 0 <= i < len(verts):
                        raise ValueError('Bad vertex index')
                    tri.append(i)
                faces.append(tri)
    ids = json.loads(labels.read_text('utf8'))
    if not faces or not isinstance(ids, list) or len(ids) != len(faces):
        raise ValueError('Supply one label per triangle in OBJ face order')
    if any(not isinstance(k, str) or not k.strip() for k in ids):
        raise ValueError('Use non-empty labels or the reserved label smooth')
    triangles = np.asarray(verts)[faces]
    normals = np.cross(triangles[:, 1]-triangles[:, 0], triangles[:, 2]-triangles[:, 0])
    norm = np.linalg.norm(normals, axis=1)
    if not np.all(np.isfinite(norm)) or (norm == 0).any():
        raise ValueError('Repair degenerate or non-finite triangles before facet review')
    normals /= norm[:, None]
    groups, edges = defaultdict(set), defaultdict(list)
    for i, (a,b,c) in enumerate(faces):
        if ids[i] != 'smooth':
            groups[ids[i]].add(i)
        for u,v in ((a,b),(b,c),(c,a)):
            edges[min(u,v), max(u,v)].append(i)
    if not groups:
        raise ValueError('Missing intended visual facets')
    neighbours, peaks, across = defaultdict(set), defaultdict(float), []
    for pair in edges.values():
        if len(pair) != 2:
            continue
        a,b = pair
        angle = float(np.degrees(np.arccos(np.clip(normals[a] @ normals[b], -1, 1))))
        if ids[a] != ids[b]:
            across.append(angle)
        else:
            neighbours[a].add(b)
            neighbours[b].add(a)
            peaks[ids[a]] = max(peaks[ids[a]], angle)
    report = {}
    for label, members in groups.items():
        todo, seen = [next(iter(members))], set()
        while todo:
            face = todo.pop()
            if face not in seen:
                seen.add(face)
                todo.extend(neighbours[face] - seen)
        report[label] = dict(triangles=len(members), connected=members == seen,
                             max_internal_bend_deg=round(peaks[label], 4))
    return dict(obj=digest(obj), labels=digest(labels), triangles=len(ids),
                smooth=ids.count('smooth'), groups=report,
                median_boundary_bend_deg=float(np.median(across)) if across else None)


def check_routes(plan):
    """Optional provisional route. Subjects without an entry keep the original facet rules."""
    routes = plan.get('facet_routes', {})
    if not isinstance(routes, dict) or not set(routes) <= set(plan['subjects']) - set(plan.get('clips', {})):
        raise ValueError('Unknown facet route subject')
    if routes and (plan.get('style') != 'high-res-low-poly' or set(routes.values()) != {'guided-decimate'}):
        raise ValueError('Use the guided-decimate route with the high-res-low-poly style')


def guided(root, record, mesh, hashes):
    """Bind generated planes to the smooth master, the saved layout and the settings that made them."""
    from assembly_index import local
    from decisions import note
    from detail import need, sha
    item = record['guided']
    path = local(root, item['report'])
    run = json.loads(path.read_text('utf8'))
    need(run['version'] == 1 and run['method'] == 'guided-decimate', 'Unknown facet run')
    source, start = local(root, item['source']), local(root, item['start'])
    need(run['source'] == sha(source), 'The smooth master changed. Run the facet step again')
    need(run['obj'] == sha(start), 'Keep the untouched facet output')
    need(sha(start) == sha(mesh) or note(item.get('touch_ups')),
         'Describe hand touch-ups made after the facet step')
    need(run['route'] in ('layout', 'cloth'), 'Unknown facet route')
    if run['route'] == 'layout':
        layout = local(root, item['layout'])
        need(run['layout'] == sha(layout), 'The facet layout changed')
        hashes.append(sha(layout))
    hashes.extend([sha(path), sha(source), sha(start), sha(local(root, item['smooth_review']))])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ('obj','labels','output'):
        p.add_argument(key, type=Path)
    p.add_argument('--direct', action='store_true',
                   help='Planes drawn straight into a standard or light game mesh may be single triangles')
    args = p.parse_args()
    try:
        report = analyse(args.obj, args.labels)
        with args.output.open('x', encoding='utf8') as f:
            json.dump(report, f, indent=2)
        if any((g['triangles'] < 2 and not args.direct) or not g['connected'] for g in report['groups'].values()):
            p.error('REJECT single-triangle or disconnected visual facets. See report.')
    except (ValueError, OSError) as e:
        p.error(str(e))


if __name__ == '__main__':
    main()
