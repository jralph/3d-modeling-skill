"""Capture neutral pose guides in a background process from a saved orthographic rig."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cameras import ANGLES, HORIZONTAL


def fingerprint(path):
    with path.open('rb') as f:
        h = hashlib.sha256()
        for block in iter(lambda: f.read(1048576), b''):
            h.update(block)
    return h.hexdigest()


def posture_points(scene, path):
    """Read evaluated vertices in world space. Do not infer hidden landmarks from a render."""
    data = json.loads(path.read_text())
    scale = data['mm_per_unit']
    if type(scale) not in (int,float) or not math.isfinite(scale) or scale <= 0:
        raise ValueError('Specify the millimetres per scene unit')
    graph = bpy.context.evaluated_depsgraph_get()
    xyz, mapped = {}, {}
    for name, (obj, index) in data['vertices'].items():
        if obj not in mapped:
            ob = scene.objects[obj]
            if ob.type != 'MESH' or ob.hide_render:
                raise ValueError('Expected a visible mesh for '+name)
            mapped[obj] = ob.evaluated_get(graph)
        ev = mapped[obj]
        if type(index) is not int or not 0 <= index < len(ev.data.vertices):
            raise ValueError('Invalid evaluated vertex for '+name)
        point = ev.matrix_world @ ev.data.vertices[index].co
        xyz[name] = [scale*x for x in point]
    return dict(mm_per_unit=scale, vertices=data['vertices'], points_mm=xyz,
                mapping_sha256=fingerprint(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--pivot', type=float, nargs=3, required=True)
    parser.add_argument('--source', required=True, help='Name and provenance of the independent neutral asset')
    parser.add_argument('--frame', type=int, default=1)
    parser.add_argument('--vertical', action='store_true', help='Add top, down54 and up54 to a whole-subject rig')
    parser.add_argument('--posture', type=Path, help='Optional posture vertex mapping in JSON')
    arg = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not bpy.app.background or not bpy.data.filepath or not arg.source.strip():
        parser.error('Use a saved independent guide asset in background Blender')
    scene = bpy.context.scene
    scene.frame_set(arg.frame)
    bpy.context.view_layer.update()
    initial = scene.camera
    r = scene.render
    if not initial or initial.data.type != 'ORTHO' or r.use_border or r.use_multiview:
        parser.error('Use a single uncropped orthographic camera')
    pivot = Vector(arg.pivot)
    base = initial.matrix_world.copy()
    dst = (base.translation-pivot).length
    if dst < 1e-6 or (base.translation-pivot-Vector((0,-dst,0))).length > 1e-5 or any(
            (base.to_3x3().col[i]-Vector(axis)).length > 1e-5
            for i,axis in enumerate(((1,0,0),(0,0,1),(0,-1,0)))):
        parser.error('Use an upright unit-scale camera looking from -Y at the pivot. World +Z is up.')
    if r.pixel_aspect_x != r.pixel_aspect_y or initial.data.shift_x or initial.data.shift_y:
        parser.error('Use square pixels and centre the camera on the pivot')
    arg.directory.mkdir(parents=True, exist_ok=False)
    cam = bpy.data.objects.new('Independent reference camera', initial.data.copy())
    cam.data.animation_data_clear()
    scene.collection.objects.link(cam)
    for m in scene.timeline_markers:
        m.camera = None
    scene.camera = cam
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.resolution_percentage = 100
    r.use_persistent_data = True
    output = dict(source=arg.source, source_sha256=fingerprint(Path(bpy.data.filepath)),
                  engine=r.engine, frame=arg.frame, pivot=list(pivot), distance=dst,
                  projection='ORTHO', scale=cam.data.ortho_scale,
                  dimensions=[r.resolution_x,r.resolution_y], shots={})
    if arg.posture:
        if cam.data.sensor_fit != 'AUTO':
            parser.error('Use automatic orthographic sensor fit for posture projections')
        output['posture'] = posture_points(scene, arg.posture)
    for name in ANGLES if arg.vertical else HORIZONTAL:
        yaw, elevation = ANGLES[name]
        orbit = Matrix.Rotation(math.radians(-yaw),4,'Z') @ Matrix.Rotation(math.radians(-elevation),4,'X')
        cam.matrix_world = Matrix.Translation(pivot) @ orbit @ Matrix.Translation(-pivot) @ base
        bpy.context.view_layer.update()
        path = arg.directory/(name+'.png')
        r.filepath = str(path.resolve())
        bpy.ops.render.render(write_still=True)
        if (scene.camera != cam or scene.frame_current != arg.frame or cam.data.type != 'ORTHO'
                or cam.data.ortho_scale != output['scale'] or cam.data.shift_x or cam.data.shift_y):
            raise RuntimeError('Camera or time changed during capture')
        if arg.posture and (cam.data.sensor_fit != 'AUTO' or r.use_border or r.use_multiview or
                            r.pixel_aspect_x != r.pixel_aspect_y or r.resolution_percentage != 100 or
                            [r.resolution_x, r.resolution_y] != output['dimensions'] or
                            r.engine != output['engine'] or
                            posture_points(scene, arg.posture) != output['posture']):
            raise RuntimeError('Posture or landmark mapping changed at '+name)
        output['shots'][name] = dict(yaw=yaw,elevation=elevation,image=path.name,
            sha256=fingerprint(path),matrix=[list(row) for row in cam.matrix_world])
    (arg.directory/'guides.json').write_text(json.dumps(output,indent=2,allow_nan=False)+'\n')


if __name__ == '__main__':
    main()
