"""Small offline fixtures for the optional Blender eye contact report."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BLENDER = shutil.which('blender')


@unittest.skipUnless(BLENDER, 'Blender is optional')
class OrbitContactTests(unittest.TestCase):
    def run_case(self, body):
        code = f"""
import sys, bpy, numpy as np
sys.path.insert(0, {str(ROOT/'scripts')!r})
from blender_orbit_contacts import intersections, differences, capture
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.scene.unit_settings.scale_length=.001
# A crossing eye, an isolated eye and a self-intersection.
def flat(d): return [(d-2,-2,0),(d+2,-2,0),(d,2,0)]
def edge(d): return [(d,-1,-1),(d,1,-1),(d,0,1)]
points = flat(0) + edge(0) + flat(30) + edge(30) + flat(70) + edge(70)
mesh=bpy.data.meshes.new('fixture')
mesh.from_pydata(points, [], [[i, i+1, i+2] for i in range(0, len(points), 3)])
obj=bpy.data.objects.new('head', mesh)
bpy.context.collection.objects.link(obj)
obj.vertex_groups.new(name='L').add([0,1,2],1.,'REPLACE')
obj.vertex_groups.new(name='R').add([6,7,8],1.,'REPLACE')
groups=['L','R']
"""
        with tempfile.TemporaryDirectory() as d:
            proc = subprocess.run([BLENDER, '-b', '-Y', '-t', '2', '--factory-startup',
                                   '--python-exit-code', '1', '--python-expr', code+body],
                                  cwd=d, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_intersections_and_pair_identity(self):
        self.run_case("""
x,t,p,h=capture(obj,groups)
assert np.allclose(x,points)
rows=intersections(x,t,p,9)
assert [r['kind'] for r in rows]==['globe_tissue_left','globe_tissue_right','tissue_self_other']
x[:3,2]+=4
new=intersections(x,t[::-1,::-1],p,9)
a=dict(schema=1,topology_sha256=h,groups=groups,radius_mm=9,mm_per_unit=1,contacts=rows)
b=dict(a, contacts=new)
delta=differences(a,b)
assert delta==dict(retained_pairs=2,moved_zone=0,removed={'globe_tissue_left':1},added={}),delta
x[:3,2]-=4
p[3:6]=1
assert intersections(x,t,p,9)[0]['kind']=='globe_self_left'
p[:6]=0
p[12:]=1
assert intersections(x,t,p,9)[0]['kind']=='tissue_self_other'
for key,val in [('topology_sha256','different'),('groups',groups[::-1]),('radius_mm',25),('mm_per_unit',.01)]:
    try: differences(a,dict(b,**{key:val}))
    except ValueError: pass
    else: raise AssertionError(key)
""")

    def test_reject_incomplete_or_ambiguous_groups(self):
        self.run_case("""
for groups in (['L','L'],['missing','R'],['L','R']):
    if groups==['L','R']: obj.vertex_groups['R'].add([2],1.,'REPLACE')
    try: capture(obj,groups)
    except ValueError: pass
    else: raise AssertionError(groups)
obj.vertex_groups['R'].remove([2,7])
try: capture(obj,groups)
except ValueError: pass
else: raise AssertionError('incomplete group')
""")
