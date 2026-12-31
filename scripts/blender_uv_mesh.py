"""Export evaluated triangle corners from a Blender scene for uv_audit.py."""
import argparse
from pathlib import Path
import sys

import bpy
import numpy as np


def corner_arrays(obj, uv_name=None):
    e = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = e.data
    m.calc_loop_triangles()
    layer = m.uv_layers.get(uv_name) if uv_name else m.uv_layers.active
    if not layer or not m.loop_triangles:
        raise ValueError('Missing UV layer or faces on ' + obj.name)
    coords = np.empty((len(m.vertices), 3), 'f')
    corners = np.empty((len(m.loops), 2), 'f')
    vi = np.empty((len(m.loop_triangles), 3), 'i')
    li = np.empty_like(vi)
    m.vertices.foreach_get('co', coords.ravel())
    layer.data.foreach_get('uv', corners.ravel())
    m.loop_triangles.foreach_get('vertices', vi.ravel())
    m.loop_triangles.foreach_get('loops', li.ravel())
    mat = np.asarray(e.matrix_world)
    xyz = coords @ mat[:3, :3].T + mat[:3, 3]
    return xyz[vi], corners[li]


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output', type=Path)
    p.add_argument('--object', action='append', required=True)
    p.add_argument('--uv')
    p.add_argument('--frame', type=int)
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    if len(set(a.object)) != len(a.object):
        p.error('Each object must be listed once')
    sc = bpy.context.scene
    if a.frame is not None:
        sc.frame_set(a.frame)
    objects = [sc.objects[k] for k in a.object]
    if any(o.type != 'MESH' for o in objects):
        p.error('Use evaluated mesh objects only')
    if a.output.suffix != '.npz':
        p.error('Use .npz output')
    rows = [corner_arrays(obj, a.uv) for obj in objects]
    with a.output.open('xb') as out:
        np.savez_compressed(out, xyz=np.concatenate([r[0] for r in rows]),
                            uv=np.concatenate([r[1] for r in rows]), objects=a.object,
                            counts=[len(r[0]) for r in rows], frame=sc.frame_current)
