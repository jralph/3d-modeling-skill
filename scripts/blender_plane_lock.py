"""Record the evaluated surface used by a single-mesh lighting study."""
import hashlib
import json
import sys
from pathlib import Path

import bpy
import numpy as np


def surface(scene):
    scene.frame_set(1)
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    meshes = [o for o in scene.objects if o.type == 'MESH' and not o.hide_render]
    if len(meshes) != 1 or any(x.is_instance for x in graph.object_instances):
        raise ValueError('Use a single visible mesh without instances')
    obj = meshes[0]
    if any(m.show_viewport != m.show_render for m in obj.modifiers):
        raise ValueError('Match viewport and render modifiers')
    evaluated = obj.evaluated_get(graph)
    m = evaluated.data
    m.calc_loop_triangles()
    if not len(m.loop_triangles):
        raise ValueError('No surface')
    digest = hashlib.sha256()

    def add(seq, name, count, dtype):
        data = np.empty(len(seq)*count, dtype=dtype)
        seq.foreach_get(name, data)
        if not np.isfinite(data).all():
            raise ValueError('Non-finite surface data')
        digest.update(len(seq).to_bytes(8, 'little'))
        digest.update(data.tobytes())

    digest.update(np.asarray(evaluated.matrix_world, dtype='<f4').tobytes())
    add(m.vertices, 'co', 3, '<f4')
    add(m.loop_triangles, 'vertices', 3, '<i4')
    add(m.corner_normals, 'vector', 3, '<f4')
    return dict(source_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
                surface_sha256=digest.hexdigest(), frame=scene.frame_current,
                vertices=len(m.vertices), triangles=len(m.loop_triangles))


if __name__ == '__main__':
    output = Path(sys.argv[sys.argv.index('--')+1])
    result = surface(bpy.context.scene)
    with output.open('x') as stream:
        json.dump(result, stream, indent=2)
