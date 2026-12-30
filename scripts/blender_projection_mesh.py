"""Export evaluated static Blender geometry into the comparison coordinate frame."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Euler


def export(args):
    if args.glb:
        if bpy.data.filepath or args.glb.suffix.lower() != '.glb':
            raise ValueError('Import only a local GLB in a fresh background process')
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(args.glb.resolve()))
    elif not bpy.data.filepath:
        raise ValueError('Open a saved Blender file or provide --glb')
    source = args.glb or Path(bpy.data.filepath)
    origin = np.asarray(args.origin)
    if not (np.isfinite([args.units, *origin, *args.euler]).all() and args.units>0):
        raise ValueError('Specify a finite registration and positive units')
    rotation = np.array(Euler(tuple(np.radians(args.euler)), 'XYZ').to_matrix())
    verts, faces, count = [], [], 0
    graph = bpy.context.evaluated_depsgraph_get()
    if any(item.is_instance for item in graph.object_instances):
        raise ValueError('Realise instances on a comparison copy')
    for obj in bpy.context.scene.objects:
        if obj.type != 'MESH' or obj.hide_render:
            continue
        if obj.hide_get() or obj.hide_viewport or any(m.show_viewport!=m.show_render for m in obj.modifiers):
            raise ValueError('Match render and viewport visibility first')
        e = obj.evaluated_get(graph)
        m = e.data
        m.calc_loop_triangles()
        x = np.empty(len(m.vertices)*3,'f')
        m.vertices.foreach_get('co',x)
        t = np.empty(len(m.loop_triangles)*3,'i')
        m.loop_triangles.foreach_get('vertices',t)
        M = np.asarray(e.matrix_world)
        world = x.reshape(-1,3) @ M[:3,:3].T + M[:3,3]
        verts.append((world-origin) @ rotation.T / args.units)
        faces.append(t.reshape(-1,3)+count)
        count += len(m.vertices)
    if not count or not sum(map(len,faces)):
        raise ValueError('No evaluated triangles')
    xyz = np.concatenate(verts)
    tri = np.concatenate(faces)
    meta = dict(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                blender=bpy.app.version_string,origin=args.origin,euler_xyz=args.euler,units=args.units,
                bounds=[xyz.min(0).tolist(),xyz.max(0).tolist()],triangles=len(tri))
    with args.output.open('xb') as stream:
        np.savez_compressed(stream,xyz=xyz,tri=tri,metadata=json.dumps(meta))
    print(meta)


if __name__ == '__main__':
    if not bpy.app.background:
        raise ValueError('Use background Blender')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--glb',type=Path)
    p.add_argument('--origin',type=float,nargs=3,default=[0,0,0])
    p.add_argument('--euler',type=float,nargs=3,default=[0,0,0],help='XYZ rotation in degrees')
    p.add_argument('--units',type=float,default=1,help='Scene units per registered world unit')
    export(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
