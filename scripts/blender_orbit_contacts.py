"""Compare non-adjacent triangle intersections on a joined head with two eye groups."""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from detail import need, sha


def capture(obj, groups):
    """Use evaluated coordinates in world millimetres and Blender's current tessellation."""
    scene = bpy.context.scene
    need(scene.unit_settings.system != 'NONE', 'Set the scene units first')
    need(obj.type == 'MESH' and not obj.hide_render and not obj.hide_get()
         and not obj.hide_viewport, 'Use a visible mesh')
    for mod in obj.modifiers:
        need(mod.show_viewport == mod.show_render and
             (not mod.show_render or getattr(mod, 'levels', None) == getattr(mod, 'render_levels', None)),
             'Match viewport and render modifiers')
    need(len(groups) == 2 and len(set(groups)) == 2 and all(g in obj.vertex_groups for g in groups),
         'Name two distinct globe groups')
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(graph)
    mesh = ev.to_mesh(preserve_all_data_layers=True, depsgraph=graph)
    try:
        mesh.calc_loop_triangles()
        xyz = np.empty(len(mesh.vertices)*3, dtype='<f4')
        mesh.vertices.foreach_get('co', xyz)
        M = np.asarray(ev.matrix_world)
        xyz = (xyz.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) * (scene.unit_settings.scale_length*1000)
        tri = np.empty(len(mesh.loop_triangles)*3, dtype='<i4')
        mesh.loop_triangles.foreach_get('vertices', tri)
        tri = tri.reshape(-1, 3)
        # Hash polygon loops separately so a changing quad diagonal does not change the cage ID.
        loop = np.empty(len(mesh.loops), dtype='<i4')
        mesh.loops.foreach_get('vertex_index', loop)
        starts = np.empty(len(mesh.polygons), dtype='<i4')
        mesh.polygons.foreach_get('loop_start', starts)
        mapping = {obj.vertex_groups[g].index: i for i, g in enumerate(groups, 1)}
        part = np.zeros(len(xyz), dtype=np.uint8)
        for v in mesh.vertices:
            for link in v.groups:
                if link.group in mapping and link.weight >= .5:
                    need(not part[v.index], 'Overlapping globe groups')
                    part[v.index] = mapping[link.group]
        need(len(tri) and np.isfinite(xyz).all(), 'Missing or invalid surface')
        need((part[tri] == part[tri[:, :1]]).all(), 'A group splits a triangle')
        need(set(part[tri[:, 0]]) == {0, 1, 2}, 'Expected tissue and two complete globe groups')
        topology = hashlib.sha256()
        for data in (part, starts, loop):
            topology.update(len(data).to_bytes(8, 'little'))
            topology.update(data.tobytes())
        return xyz, tri, part, topology.hexdigest()
    finally:
        ev.to_mesh_clear()


def intersections(xyz, tri, part, radius):
    """Report both sides of the test, including contacts far from the eyes."""
    centres = np.array([xyz[part == i].mean(0) for i in (1, 2)])
    need(np.linalg.norm(centres[0]-centres[1]) > 1e-5, 'Coincident eye centres')
    bvh = BVHTree.FromPolygons(xyz.tolist(), tri.tolist(), all_triangles=True, epsilon=0)
    labels = ('tissue', 'left', 'right')
    contacts = []
    for a, b in bvh.overlap(bvh):
        if a >= b or not set(tri[a]).isdisjoint(tri[b]):
            continue
        u, v = sorted((int(part[tri[a, 0]]), int(part[tri[b, 0]])))
        pair = np.sort(tri[[a, b]], axis=1)
        location = xyz[pair].mean((0, 1))
        if v == 0:
            d = np.linalg.norm(centres-location, axis=1)
            zone = labels[1+int(d.argmin())] if d.min() <= radius else 'other'
            kind = 'tissue_self_'+zone
        elif u == 0:
            kind = 'globe_tissue_'+labels[v]
        elif u == v:
            kind = 'globe_self_'+labels[v]
        else:
            kind = 'globe_globe'
        contacts.append(dict(faces=sorted(pair.tolist()), kind=kind,
                             centre_mm=location.round(6).tolist()))
    return sorted(contacts, key=lambda r: r['faces'])


def differences(old, new):
    for key in ('schema', 'topology_sha256', 'groups', 'radius_mm', 'mm_per_unit'):
        need(old[key] == new[key], 'Incompatible baseline for '+key)
    def pairs(report):
        return {tuple(tuple(f) for f in c['faces']): c['kind'] for c in report['contacts']}
    a, b = pairs(old), pairs(new)
    return dict(retained_pairs=len(a.keys() & b.keys()),
                moved_zone=sum(a[k] != b[k] for k in a.keys() & b.keys()),
                added=dict(Counter(b[k] for k in sorted(b.keys()-a.keys()))),
                removed=dict(Counter(a[k] for k in sorted(a.keys()-b.keys()))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--object', required=True)
    parser.add_argument('--groups', nargs=2, required=True, metavar=('LEFT', 'RIGHT'))
    parser.add_argument('--radius-mm', type=float, required=True)
    parser.add_argument('--frame', type=int)
    parser.add_argument('--baseline', type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    need(bpy.app.background and bpy.data.filepath, 'Use a saved file in background Blender')
    need(0 < args.radius_mm < float('inf'), 'Supply a positive finite radius in mm')
    scene = bpy.context.scene
    if args.frame is not None:
        scene.frame_set(args.frame)
    xyz, tri, part, topology = capture(scene.objects[args.object], args.groups)
    rows = intersections(xyz, tri, part, args.radius_mm)
    report = dict(schema=1, decision='REVIEW', source_sha256=sha(Path(bpy.data.filepath)),
                  topology_sha256=topology, triangles_sha256=hashlib.sha256(tri.tobytes()).hexdigest(),
                  surface_sha256=hashlib.sha256(xyz.astype('<f8').tobytes()).hexdigest(),
                  frame=scene.frame_current, object=args.object, groups=args.groups,
                  radius_mm=args.radius_mm, mm_per_unit=scene.unit_settings.scale_length*1000,
                  triangles=len(tri), vertices=len(xyz), total_pairs=len(rows),
                  counts=dict(Counter(r['kind'] for r in rows)), contacts=rows)
    if args.baseline:
        baseline = json.loads(args.baseline.read_text(encoding='utf-8'))
        report['change'] = differences(baseline, report)
        report['baseline_sha256'] = sha(args.baseline)
    with args.output.open('x', encoding='utf-8') as f:
        json.dump(report, f, allow_nan=False, ensure_ascii=False)
    print('REVIEW', report['counts'], report.get('change', {}))


if __name__ == '__main__':
    main()
