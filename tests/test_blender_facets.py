"""Facet a painted, rigged test head and a skirt in Blender, then reopen the exports."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from facets import analyse

BLENDER = shutil.which('blender') or os.environ.get('BLENDER')
SCENES = '''
import bpy, json, sys, numpy as np
folder = sys.argv[-1]
def head(name, stretch, rings):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.object.armature_add()
    rig = bpy.context.object
    rig.name = 'Rig'
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=rings, radius=.12)
    o = bpy.context.object
    o.name = 'Head'
    for v in o.data.vertices:
        v.co.z *= stretch
        v.co.y -= .02*np.exp(-((v.co.x/.03)**2+(v.co.z/.05)**2))*(v.co.y < 0)
    groups = {k: o.vertex_groups.new(name=k) for k in ('Smooth', 'Detail', 'Bone')}
    for v in o.data.vertices:
        eye = v.co.y < 0 and abs(abs(v.co.x)-.045) < .02 and abs(v.co.z-.03) < .015
        for k, w in (('Smooth', float(eye)), ('Detail', .5), ('Bone', 1.)):
            groups[k].add([v.index], w, 'REPLACE')
    for k in ('Skin', 'Neck'):
        o.data.materials.append(bpy.data.materials.new(k))
    for f in o.data.polygons:
        f.material_index = int(f.center.z < -.08)
    o.shape_key_add(name='Basis')
    smile = o.shape_key_add(name='Smile')
    for v in smile.data:
        v.co.x *= 1.1
    o.modifiers.new('Armature', 'ARMATURE').object = rig
    o.parent = rig
    bpy.ops.wm.save_as_mainfile(filepath=folder+'/'+name+'.blend')
head('other', 1.1, 40)
head('one', 1.25, 48)
# The second face reshapes the first. A new sphere can list the same faces in another order.
for key in bpy.context.object.data.shape_keys.key_blocks:
    for v in key.data:
        v.co.z *= .9
bpy.ops.wm.save_as_mainfile(filepath=folder+'/two.blend')
# A wide smooth area with a thin rim that must survive thinning on both sides.
o = bpy.context.object
whole, rim = o.vertex_groups.new(name='Whole'), []
for v, p in zip(o.data.vertices, o.data.shape_keys.reference_key.data):
    away = np.hypot(abs(p.co.x)-.045, p.co.z-.03)
    if p.co.y < 0 and away < .035:
        o.vertex_groups['Smooth'].add([v.index], 1., 'REPLACE')
        if .01 < away < .028:
            whole.add([v.index], 1., 'REPLACE')
            rim.append(list(p.co))
json.dump(rim, open(folder+'/rim.json', 'w'))
bpy.ops.wm.save_as_mainfile(filepath=folder+'/rim.blend')
o.vertex_groups.remove(o.vertex_groups['Whole'])
bpy.ops.wm.save_as_mainfile(filepath=folder+'/plain.blend')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=.4, radius2=.2, depth=.6, end_fill_type='NOTHING')
o = bpy.context.object
o.name = 'Skirt'
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.subdivide(number_cuts=5)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.wm.save_as_mainfile(filepath=folder+'/skirt.blend')
'''
REOPEN = '''
import bpy, json, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-2])
o = next(o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials)
json.dump(dict(keys=[k.name for k in o.data.shape_keys.key_blocks], groups=[g.name for g in o.vertex_groups],
               rig=[m.type for m in o.modifiers], materials=len({p.material_index for p in o.data.polygons}),
               triangles=len(o.data.polygons)), open(sys.argv[-1], 'w'))
'''


@unittest.skipUnless(BLENDER, 'Blender is optional')
class Facets(unittest.TestCase):
    def test_layout_reuse_cloth_and_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d/'scenes.py').write_text(SCENES)
            (d/'reopen.py').write_text(REOPEN)

            def blender(*args, fail=None):
                done = subprocess.run([BLENDER, '-b', *map(str, args)], capture_output=True, text=True, timeout=120)
                if fail:
                    self.assertNotEqual(done.returncode, 0)
                    self.assertIn(fail, done.stdout+done.stderr)
                else:
                    self.assertEqual(done.returncode, 0, (done.stdout+done.stderr)[-2500:])

            def facet(scene, *args, **kwargs):
                blender(d/(scene+'.blend'), '--python-exit-code', '1', '-P', ROOT/'scripts/blender_facets.py',
                        '--', *args, **kwargs)
            blender('--python-exit-code', '1', '-P', d/'scenes.py', '--', d)
            source = (d/'one.blend').read_bytes()
            facet('one', '--object', 'Head', '--save', d/'layout.npz', '--planes', '300', '--smooth-tris', '0',
                  '--out', d/'one.glb', '--evidence', d/'one')
            self.assertEqual((d/'one.blend').read_bytes(), source)
            facet('two', '--object', 'Head', '--apply', d/'layout.npz', '--evidence', d/'two')
            facet('skirt', '--object', 'Skirt', '--cloth', '.08', '--evidence', d/'skirt')
            facet('other', '--object', 'Head', '--apply', d/'layout.npz', fail='base mesh')
            facet('one', '--object', 'Head', '--save', d/'layout.npz', fail='fresh output')

            with ThreadPoolExecutor(3) as pool:
                jobs = [pool.submit(facet, name, '--object', 'Head', '--save', d/(name+'.npz'), '--planes', '300',
                                    '--smooth-tris', '90', '--evidence', d/name) for name in ('rim', 'plain')]
                jobs.append(pool.submit(facet, 'rim', '--object', 'Head', '--save', d/'few.npz', '--smooth-tris', '20',
                                        fail='Raise --smooth-tris'))
                for job in jobs:
                    job.result()
            rim, left = np.array(json.loads((d/'rim.json').read_text())), {}
            for name in ('rim', 'plain'):
                points = np.array([s.split()[1:] for s in (d/name/'mesh.obj').read_text().splitlines() if s[0] == 'v'],
                                  float)
                left[name] = int((np.linalg.norm(rim[:, None]-points[None], axis=-1).min(1) < 1e-5).sum())
                run = json.loads((d/name/'facets-run.json').read_text())
                self.assertEqual(run['whole'], len(rim) if name == 'rim' else 0)
            self.assertEqual(left['rim'], len(rim))
            self.assertLess(left['plain'], len(rim)/2)

            runs = {k: json.loads((d/k/'facets-run.json').read_text()) for k in ('one', 'two', 'skirt')}
            for name, run in runs.items():
                result = analyse(d/name/'mesh.obj', d/name/'regions.json')
                self.assertTrue(all(g['connected'] for g in result['groups'].values()), name)
                self.assertEqual((len(result['groups']), result['triangles']), (run['planes'], run['triangles']))
                self.assertLess(run['triangles'], run['before']/2)
            faces = [[s for s in (d/k/'mesh.obj').read_text().splitlines() if s[0] == 'f'] for k in ('one', 'two')]
            self.assertEqual(*faces)
            self.assertEqual((d/'one/regions.json').read_text(), (d/'two/regions.json').read_text())
            self.assertIn('smooth', json.loads((d/'one/regions.json').read_text()))
            points = np.array([s.split()[1:] for s in (d/'one/mesh.obj').read_text().splitlines() if s[0] == 'v'], float)
            gap = np.linalg.norm(points[:, None]*[-1, 1, 1]-points[None], axis=-1).min(1)
            self.assertGreater((gap < .001).mean(), .9)
            size = np.sqrt(4*np.pi*.12**2)  # Planes stay on the sculpt, to within a few millimetres.
            self.assertLess(abs(np.abs(points[:, 2]).max()-.15), .01*size)

            blender('--python-exit-code', '1', '-P', d/'reopen.py', '--', d/'one.glb', d/'export.json')
            export = json.loads((d/'export.json').read_text())
            self.assertIn('Smile', export['keys'])
            self.assertEqual((export['rig'], export['materials']), (['ARMATURE'], 2))
            self.assertEqual(export['triangles'], runs['one']['triangles'])
            self.assertFalse({'Smooth', 'Detail'} & set(export['groups']))


if __name__ == '__main__':
    unittest.main()
