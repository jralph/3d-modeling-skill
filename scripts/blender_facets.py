"""Turn a finished smooth sculpt into designed planes with a guided Decimate. Blender 5.3, no add-ons.

Provisional. Finish and approve the smooth likeness first. Run in background Blender, which leaves the source unchanged.

  Make a layout from a painted head or body:
    blender -b head.blend -P scripts/blender_facets.py -- --object Head --save layout.npz --out head.glb
  Reuse it on another face with the same base mesh. Shape keys and bone weights follow:
    blender -b man.blend -P scripts/blender_facets.py -- --object Head --apply layout.npz --out man.glb
  Clothing and props need no painting. Give the wanted plane size in metres:
    blender -b outfit.blend -P scripts/blender_facets.py -- --object Skirt --cloth 0.045 --out skirt.glb

Vertex groups, painted once per base mesh:
  Smooth  1 on eyes, lids, lips, ears, nostrils and the inside of the mouth. Never faceted,
          but thinned to --smooth-tris.
  Whole   1 on thin rims and folds that must not be thinned either: the edges of the nostrils, eyelids and mouth with
          one ring on each side, and the tight fold above the eye. Optional, and always treated as Smooth.
  Detail  plane size. 1 is about 9 mm, 0.5 is 17 mm and 0.25 is 34 mm.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector, kdtree
from mathutils.bvhtree import BVHTree
import numpy as np

PAINTED = ('Smooth', 'Detail', 'Whole')


def fail(message):
    raise SystemExit('BLOCKED: ' + message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def unit(v):
    return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def fan(faces):
    return np.array([(f[0], f[i], f[i+1]) for f in faces for i in range(1, len(f)-1)])


def face_normals(co, tris):
    n = np.cross(co[tris[:, 1]]-co[tris[:, 0]], co[tris[:, 2]]-co[tris[:, 0]])
    return unit(n), np.linalg.norm(n, axis=1)/2


def vertex_normals(co, tris):
    n, area = face_normals(co, tris)
    total = np.zeros_like(co)
    for k in range(3):
        np.add.at(total, tris[:, k], n*area[:, None])
    return unit(total)


def count(mesh):
    return sum(len(p.vertices)-2 for p in mesh.polygons)


def edge_faces(tris):
    edges = defaultdict(list)
    for i, t in enumerate(tris.tolist()):
        for k in range(3):
            edges[tuple(sorted((t[k], t[(k+1) % 3])))].append(i)
    return edges


def weights(o, name, optional=False):
    group = o.vertex_groups.get(name)
    if not group:
        if optional:
            return np.zeros(len(o.data.vertices))
        fail(f'paint a vertex group called {name}')
    return np.array([sum(g.weight for g in v.groups if g.group == group.index) for v in o.data.vertices])


def collapse(o, group, target, factor, symmetry=True):
    m = o.modifiers.new('Facets', 'DECIMATE')
    m.decimate_type = 'COLLAPSE'
    m.ratio = min(1, target/count(o.data))
    m.use_symmetry, m.symmetry_axis = symmetry, 'X'
    m.vertex_group, m.invert_vertex_group, m.vertex_group_factor = group, True, factor
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=m.name)


def group_planes(points, tris, keep, flat):
    """Join nearly level neighbours, up to three triangles, into one plane. Smooth areas are -1."""
    n, area = face_normals(points, tris)
    pairs = sorted((float(np.degrees(np.arccos(np.clip(n[f[0]] @ n[f[1]], -1, 1)))), *f)
                   for f in edge_faces(tris).values() if len(f) == 2 and not keep[f].any())
    parent = list(range(len(tris)))
    members = {i: [i] for i in parent}

    def root(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for angle, i, j in pairs:
        if angle > flat:
            break
        i, j = root(i), root(j)
        if i == j or len(members[i])+len(members[j]) > 3:
            continue
        joined = members[i]+members[j]
        mean = unit((n[joined]*area[joined][:, None]).sum(0))
        if np.degrees(np.arccos(np.clip(n[joined] @ mean, -1, 1))).max() < flat*.8:
            parent[j] = i
            members[i] = joined
            del members[j]
    planes = np.array([root(i) for i in range(len(tris))])
    planes[keep] = -1
    return planes


def same_points(o, points):
    """Vertices of o that still sit exactly on one of these points."""
    if not len(points):
        return []
    tree = kdtree.KDTree(len(points))
    for i, c in enumerate(points):
        tree.insert(c, i)
    tree.balance()
    return [v.index for v in o.data.vertices if tree.find(v.co)[2] < 1e-6]


def make_layout(co, faces, smooth, detail, whole, planes, smooth_tris, flat):
    tris = fan(faces)
    # Even out left and right so the planes mirror. Vertices without a twin stay put.
    tree = kdtree.KDTree(len(co))
    for i, c in enumerate(co):
        tree.insert(c, i)
    tree.balance()
    twin = np.array([tree.find((-c[0], c[1], c[2]))[1] for c in co])
    here = np.arange(len(co))
    paired = twin[twin] == here
    even = co.copy()
    even[paired] = (co[paired]+co[twin[paired]]*[-1, 1, 1])/2
    even[(twin == here) & paired, 0] = 0
    whole = np.where(paired, np.maximum(whole, whole[twin]), whole) > .5
    smooth = np.where(paired, np.maximum(smooth, smooth[twin]), smooth)
    smooth[whole] = 1
    detail = np.where(paired, (detail+detail[twin])/2, detail)
    protected = int((smooth[tris].mean(1) > .5).sum())
    fixed = int(whole[tris].all(1).sum())
    if smooth_tris and fixed >= smooth_tris:
        fail(f'the Whole areas alone have {fixed} triangles. Raise --smooth-tris or paint less')

    mesh = bpy.data.meshes.new('Facet work')
    mesh.from_pydata([tuple(c) for c in even], [], [tuple(t) for t in faces])
    work = bpy.data.objects.new('Facet work', mesh)
    bpy.context.collection.objects.link(work)
    guard, faceted = (work.vertex_groups.new(name=k) for k in ('protect', 'planes'))
    held = np.maximum(.35*detail, smooth)
    for i in range(len(co)):
        guard.add([i], float(held[i]), 'REPLACE')
        faceted.add([i], 1.-float(smooth[i]), 'REPLACE')
    # Planes first, then thin only the parts kept smooth. The other order gives worse planes.
    collapse(work, 'protect', protected+planes, 1.)
    if smooth_tris:
        # Applying a modifier leaves the old group handle dead, and writing to it does nothing. Fetch it again.
        locked = np.flatnonzero(weights(work, 'planes') > .02).tolist()+same_points(work, even[whole])
        work.vertex_groups['planes'].add(locked, 1., 'REPLACE')
        collapse(work, 'planes', count(work.data)-protected+smooth_tris, 1000.)
    kept = len(same_points(work, even[whole]))
    if kept < whole.sum():
        fail(f'only {kept} of {whole.sum()} Whole points survived')
    points = np.array([v.co[:] for v in work.data.vertices])
    result = fan([tuple(p.vertices) for p in work.data.polygons])
    bpy.data.objects.remove(work)

    # Tie every corner to the smooth mesh, so another face or expression can carry the same planes.
    surface = BVHTree.FromPolygons([tuple(c) for c in even], [tuple(int(j) for j in t) for t in tris])
    normals, _ = face_normals(even, tris)
    corners, share, lift = [], [], []
    for p in points:
        hit, _, i, _ = surface.find_nearest(Vector(p))
        a, b, c = even[tris[i]]
        hit = np.array(hit)
        e, f, r = b-a, c-a, hit-a
        uv = np.linalg.solve(np.array([[e @ e, e @ f], [e @ f, f @ f]])+np.eye(2)*1e-16, [r @ e, r @ f])
        corners.append(tris[i])
        share.append([1-uv.sum(), *uv])
        lift.append((p-hit) @ normals[i])
    corners, share = np.array(corners), np.array(share)
    keep = ((share*smooth[corners]).sum(1)[result] > .45).all(1)
    return dict(tris=result, bi=corners, bw=share, bo=np.array(lift), src=tris, whole=np.array(kept),
                plane=group_planes(points, result, keep, flat))


def wear(layout, co):
    share = layout['bw'][:, :, None]
    points = (co[layout['bi']]*share).sum(1)
    normals = unit((vertex_normals(co, layout['src'])[layout['bi']]*share).sum(1))
    return points+normals*layout['bo'][:, None]


def build(name, layout, co, keys, src):
    tris, planes = layout['tris'], layout['plane']
    points = wear(layout, co)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(p) for p in points], [], [tuple(t) for t in tris.tolist()])
    mesh.polygons.foreach_set('use_smooth', [True]*len(tris))
    edges = edge_faces(tris)

    def hard(edge):
        f = edges[tuple(sorted(edge.vertices))]
        return len(f) == 2 and bool(planes[f[0]] != planes[f[1]])
    mesh.edges.foreach_set('use_edge_sharp', [hard(e) for e in mesh.edges])
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    o.parent, o.parent_type, o.parent_bone = src.parent, src.parent_type, src.parent_bone
    o.matrix_world = src.matrix_world.copy()
    # Alpha 0 stays smooth and 1 is faceted, for an optional shader that blends between them.
    mask = np.ones(len(points))
    mask[np.unique(tris[planes < 0])] = 0
    colour = mesh.color_attributes.new('Facet', 'FLOAT_COLOR', 'POINT')
    colour.data.foreach_set('color', np.stack([np.ones(len(points))]*3+[mask], 1).ravel())
    for material in src.data.materials:
        mesh.materials.append(material)
    if len(src.data.materials) > 1:
        slots = [p.material_index for p in src.data.polygons for _ in range(len(p.vertices)-2)]
        surface = BVHTree.FromPolygons([tuple(c) for c in co], [tuple(t) for t in layout['src'].tolist()])
        mesh.polygons.foreach_set('material_index',
                                  [slots[surface.find_nearest(Vector(c))[2]] for c in points[tris].mean(1)])
    if src.vertex_groups:
        source = np.zeros((len(src.data.vertices), len(src.vertex_groups)))
        for v in src.data.vertices:
            for g in v.groups:
                source[v.index, g.group] = g.weight
        carried = (source[layout['bi']]*layout['bw'][:, :, None]).sum(1)
        for g in src.vertex_groups:
            if g.name in PAINTED:
                continue
            target = o.vertex_groups.new(name=g.name)
            for i in np.flatnonzero(carried[:, g.index] > 1e-4):
                target.add([int(i)], float(carried[i, g.index]), 'REPLACE')
    if keys:
        o.shape_key_add(name='Basis')
        for key, shape in keys.items():
            o.shape_key_add(name=key).data.foreach_set('co', wear(layout, shape).ravel())
    for m in src.modifiers:
        if m.type == 'ARMATURE':
            copy = o.modifiers.new(m.name, 'ARMATURE')
            copy.object = m.object
    return o


def cloth(o, size, merge=1e-5):
    """Hold open, material and hard edges while the rest collapses to the wanted plane size."""
    if o.data.shape_keys:
        fail('apply or remove shape keys before faceting clothing')
    if o.data.users > 1:
        o.data = o.data.copy()
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=merge)
    b.normal_update()
    b.verts.index_update()
    hold = set()
    for e in b.edges:
        f = e.link_faces
        if e.is_boundary or (len(f) == 2 and (f[0].material_index != f[1].material_index
                                              or e.calc_face_angle(0) > np.radians(55))):
            hold.update(v.index for v in e.verts)
    area = sum(f.calc_area() for f in b.faces)
    b.to_mesh(o.data)
    b.free()
    group = o.vertex_groups.new(name='Facet protect')
    name = group.name
    group.add([v.index for v in o.data.vertices], .02, 'REPLACE')
    group.add(list(hold), .5, 'REPLACE')
    shown = {m.name: m.show_viewport for m in o.modifiers}
    for m in o.modifiers:
        m.show_viewport = False
    collapse(o, name, area/(.433*size*size), 1., symmetry=False)
    for key, value in shown.items():
        o.modifiers[key].show_viewport = value
    o.vertex_groups.remove(o.vertex_groups[name])
    if o.data.has_custom_normals:
        bpy.context.view_layer.objects.active = o
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    o.data.polygons.foreach_set('use_smooth', [False]*len(o.data.polygons))
    return o


def evidence(folder, o, planes, args, before, whole):
    """Write the OBJ, plane labels and settings used by the stage checker."""
    folder.mkdir(parents=True)
    points = np.array([v.co[:] for v in o.data.vertices])
    tris = fan([tuple(p.vertices) for p in o.data.polygons])
    if planes is None:
        planes = group_planes(points, tris, np.zeros(len(tris), bool), 1.)
    with (folder/'mesh.obj').open('w', encoding='utf8', newline='\n') as out:
        out.writelines('v %.9g %.9g %.9g\n' % tuple(p) for p in points)
        out.writelines('f %d %d %d\n' % tuple(t+1) for t in tris)
    labels = ['smooth' if p < 0 else f'plane-{p}' for p in planes.tolist()]
    (folder/'regions.json').write_text(json.dumps(labels), encoding='utf8')
    layout = args.save or args.apply
    report = dict(version=1, method='guided-decimate', blender=bpy.app.version_string, object=args.object,
                  route='cloth' if args.cloth else 'layout', source=sha(bpy.data.filepath),
                  layout=sha(layout) if layout else None,
                  settings=dict(cloth=args.cloth) if args.cloth else
                  dict(reused=bool(args.apply)) if args.apply else
                  dict(planes=args.planes, smooth_tris=args.smooth_tris, flat=args.flat),
                  before=before, whole=whole, triangles=len(tris), planes=len(set(planes.tolist())-{-1}),
                  obj=sha(folder/'mesh.obj'), labels=sha(folder/'regions.json'))
    (folder/'facets-run.json').write_text(json.dumps(report, indent=2), encoding='utf8')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--object', required=True)
    route = p.add_mutually_exclusive_group(required=True)
    route.add_argument('--save', type=Path, help='Make a layout from the painted groups and keep it')
    route.add_argument('--apply', type=Path, help='Reuse a saved layout')
    route.add_argument('--cloth', type=float, help='Plane size in metres for clothing and props')
    p.add_argument('--planes', type=int, default=1050)
    p.add_argument('--smooth-tris', type=int, default=4500)
    p.add_argument('--flat', type=float, default=5.)
    p.add_argument('--out', type=Path, help='GLB to export')
    p.add_argument('--blend', type=Path, help='Save the result as a new Blender file')
    p.add_argument('--evidence', type=Path, help='New folder for the stage checker')
    args = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not bpy.app.background or not bpy.data.filepath:
        fail('open a saved file in background Blender')
    if args.save and args.save.suffix != '.npz':
        fail('save the layout as .npz')
    for path in (args.save, args.out, args.blend, args.evidence):
        if path and path.exists():
            fail(f'{path} exists. Choose a fresh output')
    src = bpy.data.objects.get(args.object)
    if not src or src.type != 'MESH':
        fail('no mesh object called ' + args.object)
    scale = np.array(src.matrix_world.to_scale())
    if not np.allclose(scale, 1, atol=1e-4) or abs(bpy.context.scene.unit_settings.scale_length-1) > 1e-6:
        fail('apply the object scale and work in metres')
    if args.cloth is not None and not 0 < args.cloth < 10 or args.planes < 1 or args.smooth_tris < 0 or args.flat <= 0:
        fail('check the plane settings')
    before, planes, kept = count(src.data), None, 0
    if args.cloth:
        o = cloth(src, args.cloth)
    else:
        def shape(data):
            return np.array([v.co[:] for v in data])
        faces = [tuple(f.vertices) for f in src.data.polygons]
        block = src.data.shape_keys
        co = shape(block.reference_key.data if block else src.data.vertices)
        keys = {k.name: shape(k.data) for k in block.key_blocks if k != block.reference_key} if block else {}
        if args.apply:
            with np.load(args.apply) as saved:
                layout = dict(saved)
            if not np.array_equal(fan(faces), layout['src']):
                fail("this mesh does not share the layout's base mesh")
        else:
            layout = make_layout(co, faces, *(weights(src, k, k == 'Whole') for k in PAINTED),
                                 args.planes, args.smooth_tris, args.flat)
            np.savez_compressed(args.save, **layout)
        kept = int(layout.get('whole', 0))
        o, planes = build(args.object+'_facets', layout, co, keys, src), layout['plane']
        print('planes', len(set(planes.tolist())-{-1}), 'smooth triangles', int((planes < 0).sum()),
              'expressions', len(keys), 'whole points kept', kept)
    print(o.name, before, '->', count(o.data), 'triangles')
    if args.evidence:
        evidence(args.evidence, o, planes, args, before, kept)
    if args.blend:
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()), copy=True)
    if args.out:
        bpy.ops.object.select_all(action='DESELECT')
        for item in [o]+[m.object for m in o.modifiers if m.type == 'ARMATURE' and m.object]:
            item.hide_set(False)
            item.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.gltf(filepath=str(args.out.resolve()), export_format='GLB', use_selection=True,
                                  export_morph_normal=True, export_yup=True)


if __name__ == '__main__':
    main()
