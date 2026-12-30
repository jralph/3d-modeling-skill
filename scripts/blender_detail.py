"""Physical mesh audit for Blender. Run on the file used for review."""
import bpy
import numpy as np
import sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import json
from pathlib import Path


def metrics(mesh, matrix, scale, group=None):
    xyz = np.empty(len(mesh.vertices)*3, dtype=np.float32)
    mesh.vertices.foreach_get('co',xyz)
    transform = np.array(matrix)
    xyz = (xyz.reshape(-1,3) @ transform[:3,:3].T + transform[:3,3])*scale
    edges = np.empty(len(mesh.edges)*2, dtype=np.int32)
    mesh.edges.foreach_get('vertices',edges)
    edges = edges.reshape(-1,2)
    mask = np.ones(len(xyz),dtype=bool)
    if group is not None:
        mask = np.array([any(g.group==group and g.weight>=.5 for g in v.groups) for v in mesh.vertices])
        edges = edges[mask[edges].all(axis=1)]
    if not len(edges):
        raise ValueError('No edges in region '+mesh.name)
    lengths = np.linalg.norm(xyz[edges[:,0]]-xyz[edges[:,1]],axis=1)
    p10,med,p90 = np.percentile(lengths,[10,50,90])
    report = dict(vertices=int(mask.sum()),edges=len(edges),median_mm=med,p10_mm=p10,p90_mm=p90,
                  degenerate=int((lengths<1e-7).sum()))
    return report,xyz,mask


def distances(mesh, xyz, other, mask):
    tree = BVHTree.FromPolygons(xyz.tolist(),[tuple(f.vertices) for f in mesh.polygons])
    sample = other[mask]
    sample = sample[::max(1,len(sample)//4096)]
    d = [tree.find_nearest(Vector(p))[3] for p in sample]
    return dict(samples=len(d),p95_mm=float(np.percentile(d,95)),max_mm=float(max(d)))


def audit(revision, objects=None, group=None):
    scene = bpy.context.scene
    if scene.unit_settings.system=='NONE':
        raise ValueError('Define real scale before auditing')
    scale = scene.unit_settings.scale_length*1000
    graph = bpy.context.evaluated_depsgraph_get()
    rows = []
    for ob in (objects if objects is not None else scene.objects):
        if ob.type!='MESH' or ob.hide_render or (group and group not in ob.vertex_groups):
            continue
        idx = ob.vertex_groups[group].index if group else None
        ev = ob.evaluated_get(graph)
        mesh = ev.to_mesh(preserve_all_data_layers=True,depsgraph=graph)
        try:
            a,x,m = metrics(ob.data,ob.matrix_world,scale,idx)
            b,y,n = metrics(mesh,ev.matrix_world,scale,idx)
            mods = [dict(name=p.name,type=p.type,viewport=p.show_viewport,render=p.show_render,
                         levels=getattr(p,'levels',None),render_levels=getattr(p,'render_levels',None),
                         mode=getattr(p,'subdivision_type',None)) for p in ob.modifiers]
            keys = ob.data.shape_keys
            rows.append(dict(name=ob.name,source=a,evaluated=b,modifiers=mods,
                keys={k.name:k.value for k in keys.key_blocks} if keys else {},
                evaluated_to_basis=distances(ob.data,x,y,n),basis_to_evaluated=distances(mesh,y,x,m)))
        finally:
            ev.to_mesh_clear()
    if not rows:
        raise ValueError('No matching meshes')
    return dict(revision=revision,group=group,evaluation=graph.mode,mm_per_unit=scale,objects=rows)


if __name__=='__main__':
    args = sys.argv[sys.argv.index('--')+1:]
    Path(args[1]).write_text(json.dumps(audit(args[0],group=args[2] if len(args)>2 else None),indent=2))
