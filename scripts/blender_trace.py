"""Sample named points from an open Blender scene into a motion trace. Never save the scene.

blender -b clip.blend --python-exit-code 1 -P scripts/blender_trace.py -- points.json trace.json \\
  --clip sword-cut --body male --revision r1 --body-file bodies/male.glb --contact 0.42
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('points', type=Path)
    cli.add_argument('output', type=Path)
    for name in ('clip', 'body', 'revision'):
        cli.add_argument('--'+name, required=True)
    cli.add_argument('--body-file', type=Path, required=True)
    cli.add_argument('--contact', type=float, help='Seconds from the first frame, for attacks')
    cli.add_argument('--samples', type=int, default=1, help='Samples per scene frame')
    args = cli.parse_args(sys.argv[sys.argv.index('--')+1:])
    scene = bpy.context.scene
    if args.samples < 1 or scene.frame_end <= scene.frame_start:
        cli.error('Set a frame range and at least one sample per frame')
    if args.output.exists():
        cli.error('Choose a fresh trace file')
    spec = json.loads(args.points.read_text('utf8'))
    metres = scene.unit_settings.scale_length
    fps = scene.render.fps/scene.render.fps_base

    def place(item, graph):
        """Offsets are in the object's or bone's own axes, in Blender units."""
        source = bpy.data.objects[item['object']].evaluated_get(graph)
        matrix, base = source.matrix_world, Vector((0, 0, 0))
        if 'bone' in item:
            bone = source.pose.bones[item['bone']]
            matrix = matrix @ bone.matrix
            if item.get('end') == 'tail':
                base = Vector((0, bone.length, 0))
        return list((matrix @ (base+Vector(item.get('offset', (0, 0, 0)))))*metres)

    times, points = [], {name: [] for name in spec}
    for i in range((scene.frame_end-scene.frame_start)*args.samples+1):
        whole, part = divmod(i, args.samples)
        scene.frame_set(scene.frame_start+whole, subframe=part/args.samples)
        graph = bpy.context.evaluated_depsgraph_get()
        times.append(i/args.samples/fps)
        for name, item in spec.items():
            points[name].append(place(item, graph))
    events = {} if args.contact is None else {'contact': args.contact}
    trace = dict(clip=args.clip, body=args.body, revision=args.revision, source='blender',
                 body_sha256=hashlib.sha256(args.body_file.read_bytes()).hexdigest(),
                 units='m', space='world', up='Z', times=times, events=events, points=points)
    args.output.write_text(json.dumps(trace), encoding='utf8')
    print(args.output, len(times), 'samples')


if __name__ == '__main__':
    main()
