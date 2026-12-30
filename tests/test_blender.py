"""Run a small offline integration test with a local Blender installation."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(os.environ.get("MODEL_SKILL_DIR", Path(__file__).resolve().parents[1]))
BLENDER = shutil.which("blender")
SETUP = """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2, location=(2, 3, 4))
ob = bpy.context.object
ob.modifiers.new('Rounded edges', 'BEVEL').width = 0.2
bpy.ops.mesh.primitive_plane_add(size=2, location=(2, 3, 1))
"""


@unittest.skipUnless(BLENDER, "Blender is optional")
class InspectionTest(unittest.TestCase):

    def test_rigid_globe_and_iris_in_world_units(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = f"""
import sys, bpy, numpy as np
sys.path.insert(0, {str(ROOT/'scripts')!r})
from eye_rigidity import sample, residual
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.scale_length = .01
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.2, location=(3, 1, 0))
globe = bpy.context.object
globe.modifiers.new('Detail', 'SUBSURF').levels = 1
bpy.ops.mesh.primitive_circle_add(radius=.5, location=(0, -1, 0))
iris = bpy.context.object
iris.parent = globe
start = sample(globe, iris)
assert 23 < np.ptp(start[:, 0]) < 25
assert len(start) > len(globe.data.vertices) + len(iris.data.vertices)
globe.rotation_euler.z = .33
globe.location.y += 6
assert residual(start, sample(globe, iris))['within_limits']
iris.location.z += .1
assert not residual(start, sample(globe, iris))['within_limits']
"""
            result = subprocess.run([BLENDER, '-b', '-t', '2', '--factory-startup',
                                     '--disable-autoexec', '--python-exit-code', '1',
                                     '--python-expr', code], cwd=tmp, text=True,
                                    capture_output=True, timeout=120)
            self.assertEqual(result.returncode, 0, result.stdout[-1200:] + result.stderr[-1200:])

    def test_evaluated_pose_and_displaced_attachment(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = SETUP + f"""
import sys
sys.path.insert(0, {str(ROOT / 'scripts')!r})
import numpy as np
from blender_parts import verify_pose, correction
attachment = bpy.context.object
local = np.array([tuple(v.co) for v in attachment.data.vertices])
rest = local + [2, 3, 1]
key = correction(attachment, 'Turn', local + [1, 0, 0], strength=0)
assert verify_pose({{attachment.name: rest}}, 1e-6)[attachment.name] == 0
key.value = 1
verify_pose({{attachment.name: rest + [1, 0, 0]}}, 1e-6)
for name, target in [(attachment.name, rest), (attachment.name, rest[:2]),
                     ('Absent', rest), (attachment.name, rest * np.nan)]:
    try:
        verify_pose({{name: target}}, 1e-6)
    except ValueError:
        continue
    raise AssertionError('Accepted mismatched pose data')
"""
            result = subprocess.run([BLENDER, '-b', '-t', '2', '--factory-startup',
                                     '--disable-autoexec', '--python-exit-code', '1',
                                     '--python-expr', code], cwd=tmp, text=True,
                                    capture_output=True, timeout=120)
            self.assertEqual(result.returncode, 0, result.stdout[-1200:] + result.stderr[-1200:])

    def test_seam_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)/'rig'
            result = subprocess.run([BLENDER,'-b','-t','2','--factory-startup','--disable-autoexec',
                 '--python-exit-code','1','-P',str(ROOT/'scripts'/'neck_fixture.py'),'--',str(dest)],
                cwd=tmp,text=True,capture_output=True,timeout=120)
            self.assertEqual(result.returncode,0,result.stdout[-1000:] + result.stderr[-1000:])
            summary=json.loads((dest/'results.json').read_text())
            self.assertIn('xyz_mm mismatch',summary.pop('deliberate_gap_rejected'))
            self.assertEqual(len(summary),6)
            for pose in summary.values():
                self.assertLessEqual(pose['reimport']['xyz_mm'],.01)

    def test_evaluated_mesh_and_views(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "check"
            result = subprocess.run(
                [BLENDER, "-b", "-t", "2", "--factory-startup", "--disable-autoexec",
                 "--python-exit-code", "1", "--python-expr", SETUP, "--python",
                 str(ROOT / "scripts" / "blender_inspect.py"), "--", "--out", str(folder),
                 "--views", "--pixels", "128"],
                cwd=tmp, text=True, capture_output=True, timeout=120)
            self.assertEqual(result.returncode, 0, result.stdout[-1000:] + result.stderr[-1000:])
            data = json.loads((folder / "metrics.json").read_text(encoding="utf-8"))
            self.assertEqual(data["dimensions"], [2, 2, 4])
            self.assertEqual(data["framing"]["centre"], [2, 3, 3])
            totals = data["totals_including_instances"]
            self.assertGreater(totals["triangles"], 14)
            self.assertEqual(totals["boundary_edges"], 4)
            self.assertEqual(totals["non_manifold_edges_incl_boundary"], 4)
            for name in ("top", "front", "right", "three-quarter"):
                self.assertTrue((folder / (name + ".png")).read_bytes().startswith(b"\x89PNG"))


if __name__ == "__main__":
    unittest.main()
