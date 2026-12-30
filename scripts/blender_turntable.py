"""Render a repeatable, level camera orbit from an open Blender scene. Never save it."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector


def fingerprint(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--revision', required=True)
    parser.add_argument('--pivot', nargs=3, type=float, required=True)
    parser.add_argument('--height', type=int, default=800)
    parser.add_argument('--samples', type=int)
    parser.add_argument('--frame', type=int, default=1)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not bpy.app.background or not bpy.data.filepath:
        parser.error('Use a saved file and background Blender in a disposable process')
    if not args.revision.strip() or args.height < 128 or (args.samples is not None and args.samples < 1):
        parser.error('Check revision, height and samples')
    s = bpy.context.scene
    s.frame_set(args.frame)
    bpy.context.view_layer.update()
    src = s.camera
    if not src or src.data.type not in ('PERSP', 'ORTHO'):
        parser.error('Select a perspective or orthographic front camera')
    if s.render.use_border or s.render.use_multiview:
        parser.error('Use an uncropped single view')
    pivot = Vector(args.pivot)
    base = src.matrix_world.copy()
    if abs((base.translation - pivot).dot(Vector((0, 0, 1)))) > 1e-4 * (base.translation - pivot).length:
        parser.error('Use a level front camera at pivot height')
    if (base.translation - pivot).length < 1e-6 or (base.to_3x3().col[2].normalized() -
            (base.translation - pivot).normalized()).length > 1e-4:
        parser.error('Aim the front camera at the pivot')
    if (base.to_3x3().col[1] - Vector((0, 0, 1))).length > 1e-4 or (
            base.to_3x3().col[0] - base.to_3x3().col[1].cross(base.to_3x3().col[2])).length > 1e-4 or (
            abs(base.to_3x3().col[2].length - 1) > 1e-4):
        parser.error('Use an upright camera with unit scale')
    args.output.mkdir(parents=True, exist_ok=False)
    cam = bpy.data.objects.new('Review orbit', src.data.copy())
    cam.data.animation_data_clear()
    s.collection.objects.link(cam)
    for marker in s.timeline_markers:
        marker.camera = None
    s.camera = cam
    r = s.render
    r.resolution_x = round(args.height*r.resolution_x/r.resolution_y)
    r.resolution_y = args.height
    r.resolution_percentage = 100
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.use_persistent_data = True
    if args.samples:
        if r.engine != 'CYCLES':
            parser.error('--samples requires Cycles')
        s.cycles.samples = args.samples
    frames = []
    result = dict(revision=args.revision, source_sha256=fingerprint(Path(bpy.data.filepath)),
                  projection=cam.data.type, lens=cam.data.lens, ortho_scale=cam.data.ortho_scale,
                  shift=[cam.data.shift_x, cam.data.shift_y], pivot=list(pivot),
                  front=[list(row) for row in base], frame=args.frame,
                  engine=r.engine, dimensions=[r.resolution_x, r.resolution_y],
                  pixel_aspect=[r.pixel_aspect_x, r.pixel_aspect_y], frames=frames)
    import math
    for yaw in range(0, 360, 5):
        cam.matrix_world = (Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
                            @ Matrix.Translation(-pivot) @ base)
        bpy.context.view_layer.update()
        path = args.output / f'{yaw:03}.png'
        r.filepath = str(path.resolve())
        bpy.ops.render.render(write_still=True)
        actual = cam.matrix_world
        if s.camera != cam or (actual.translation - pivot).length < 1e-6:
            raise RuntimeError('Unexpected camera change')
        if (cam.data.type != result['projection'] or cam.data.lens != result['lens'] or
                cam.data.ortho_scale != result['ortho_scale'] or
                [cam.data.shift_x, cam.data.shift_y] != result['shift'] or
                [r.pixel_aspect_x, r.pixel_aspect_y] != result['pixel_aspect'] or
                s.frame_current != args.frame):
            raise RuntimeError('Orbit framing or animation changed')
        frames.append(dict(yaw=yaw, image=path.name, sha256=fingerprint(path),
                           camera=[list(row) for row in actual]))
    (args.output / 'orbit.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    main()
