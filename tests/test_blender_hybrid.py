"""Run small synthetic construction cases on the installed Blender."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

BLENDER = shutil.which("blender")
ROOT = Path(os.environ.get("MODEL_SKILL_DIR", Path(__file__).resolve().parents[1]))

@unittest.skipUnless(BLENDER, "Blender is optional")
class Construction(unittest.TestCase):
    def test_corner_data_projection_shape_and_motion(self):
        with tempfile.TemporaryDirectory() as work:
            script = Path(work)/"fixture.py"
            script.write_text("import sys\nsys.path.insert(0, %r)\n" % str(ROOT/'scripts') + CASE, encoding='utf8')
            result = subprocess.run([BLENDER, "-b", "-Y", "--factory-startup", "-t", "1",
                                     "--python-exit-code", "1", "-P", str(script)],
                                    cwd=work, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


CASE = r"""
import bpy
import numpy as np
from math import radians, sqrt
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from blender_uv_mesh import corner_arrays
from uv_audit import analyse

bpy.ops.wm.read_factory_settings(use_empty=True)

def build(name, verts, faces):
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new(name, m)
    bpy.context.collection.objects.link(obj)
    return obj

def geometry(obj):
    bpy.context.view_layer.update()
    obj = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [obj.matrix_world @ v.co for v in obj.data.vertices]

def tree(obj):
    return BVHTree.FromPolygons(geometry(obj), [p.vertices[:] for p in obj.data.polygons])

plate = build("plate", [(0,0,0),(2,0,0),(2,1,0),(0,1,0)], [(0,1,2),(0,2,3)])
plate.scale = (.1,)*3
plate.location = (.5,.2,-.43)
layer = plate.data.uv_layers.new(name='Paint')
for loop, point in zip(layer.data, [(.1,.1),(.35,.1),(.35,.35),(.55,.1),(.8,.35),(.55,.35)]):
    loop.uv = point
bpy.context.view_layer.update()
p, u = corner_arrays(plate, 'Paint')
assert np.array_equal(p[0,0], p[1,0]) and not np.array_equal(u[0,0], u[1,0])
r = analyse(p, u, [2048,1024])
assert np.isclose(r['texels_per_unit_p10_p50_p90'][1], 2560)

bpy.ops.object.empty_add()
pivot = bpy.context.object
bpy.ops.mesh.primitive_cylinder_add(radius=.006, depth=.01, vertices=48, location=(.16,0,0))
pin = bpy.context.object
pin.parent = pivot
bpy.ops.mesh.primitive_cylinder_add(radius=.006, depth=.01, vertices=48,
                                   location=(.16/sqrt(2)+.003,.16/sqrt(2)+.003,.002))
stud = tree(bpy.context.object)
initial = geometry(pin)
hits = []
for angle in (0,45,90,0):
    pivot.rotation_euler.z = radians(angle)
    hits.append(len(tree(pin).overlap(stud)))
assert hits[0] == hits[2] == hits[3] == 0 and hits[1] > 0
assert np.allclose(initial, geometry(pin))

bpy.ops.mesh.primitive_cube_add(size=1)
block = bpy.context.object
block.dimensions = (.2,.1,.008)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
def size():
    return np.ptp(geometry(block), axis=0)

start = size()
sub = block.modifiers.new('Compare', 'SUBSURF')
sub.levels = 2
sub.subdivision_type = 'SIMPLE'
assert np.allclose(size(), start)
sub.subdivision_type = 'CATMULL_CLARK'
assert (size() < start).all()
block.modifiers.remove(sub)
bev = block.modifiers.new('Support', 'BEVEL')
bev.width = .001
bev.segments = 3
assert np.allclose(size(), start)

walls = build('fold', [(x,y,z) for z in [0,.0008] for x,y in [(0,0),(.02,0),(.02,.01),(0,.01)]],
              [(0,1,2,3),(7,6,5,4)])
origin = Vector((.01,.005,.0005))
mesh = tree(walls)
assert mesh.find_nearest(origin)[2] == 1 and mesh.ray_cast(origin,(0,0,-1),.001)[2] == 0
"""
