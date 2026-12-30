import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from seam_visibility import assess, openings, segments, study


def panels(gap=.2, y=0.0):
    # Two flat screens with independent edges at the fold.
    xyz = np.array([(x, y, z) for z in [-2, -gap/2, gap/2, 2] for x in (-2, 2)])
    tri = np.array([[0, 1, 2], [2, 1, 3], [4, 5, 6], [6, 5, 7]])
    return xyz, tri


SPEC = dict(x_mm=[-1, 0, 1], depth_mm=[-1, 1], pivot_y_mm=0,
            band_z_mm=[-1, 1], pitch_deg=[0])


class TestSeam(unittest.TestCase):
    def test_tip_does_not_extrapolate(self):
        for points in [[[-1, -90, 0], [0, -90, 3], [1, -90, 4]],
                       [[0, -90, 0], [0, -90, 3], [1, -90, 4]]]:
            result = segments(np.array([points], float), 1, -100, -70)
            np.testing.assert_allclose(result, [[[-90, 4], [-90, 4]]])

    def test_edge_on_cut_and_winding(self):
        xyz, tri = panels()
        spec = dict(SPEC, x_mm=[-2, 0, 2])
        for faces in (tri, tri[::-1, ::-1], np.roll(tri, 1, axis=1)):
            row = assess(xyz, faces, spec)[0]
            self.assertEqual(row['open'], 3)
            self.assertAlmostEqual(row['widest_mm'], .2)

    def test_subpixel_gap(self):
        row = assess(*panels(.0003), SPEC)[0]
        self.assertEqual(row['open'], 3)
        self.assertAlmostEqual(row['widest_mm'], .0003)

    def test_sight_line_cannot_demonstrate_contact(self):
        for size in (0.0, -.2):
            row = assess(*panels(size), SPEC)[0]
            self.assertEqual(row['blocked'], 3)
            self.assertEqual(row['widest_mm'], 0)

    def test_two_offsets_different_pitches(self):
        xyz, tri = panels(.25)
        xyz[:4, 1], xyz[4:, 1] = -.5, .5
        a, b, c = assess(xyz, tri, dict(SPEC, pitch_deg=[-30, 0, 30]))
        self.assertAlmostEqual(a['widest_mm'], .25 + np.tan(np.pi/6))
        self.assertAlmostEqual(b['widest_mm'], .25)
        self.assertEqual(c['blocked'], 3)

    def test_clipping_and_multiple_gaps(self):
        plane = np.array([[[-1, -2, -2], [1, -2, -2], [0, 2, 2]]], float)
        edges = segments(plane, 0, -.5, .8)
        np.testing.assert_allclose(np.sort(edges[0, :, 1]), [-.5, .8])
        strips = np.array([[[0, -2], [0, -1]], [[0, 1], [0, 2]], [[0, -.5], [0, .75]]])
        self.assertEqual(openings(strips, 0, 0, (-1.5, 1.5)),
                         ('OPEN', [[-1., -.5], [.75, 1.]]))

    def test_invalid_coverage_is_not_a_blocker(self):
        for xy, t in (panels(y=3), panels()):
            row = assess(xy, t, dict(SPEC, x_mm=[3]))[0]
            self.assertEqual(row['unframed'], 1)
            self.assertIsNone(row['widest_mm'])
        for xyz, tri in (panels(y=3), panels()):
            row = assess(xyz, tri[:2], SPEC)[0]
            self.assertEqual(row['unframed'], 3)
            self.assertEqual(row['blocked'], 0)

    def test_coplanar_is_explicit(self):
        xyz, tri = panels()
        xyz[:, 0] = 0
        with self.assertRaisesRegex(ValueError, 'Coplanar'):
            assess(xyz, tri, SPEC)

    def test_invalid_input(self):
        for options in [dict(x_mm=[]), dict(pitch_deg=[90]), dict(x_mm=[1, 1]),
                        dict(depth_mm=[2, 3]), dict(pivot_y_mm=np.nan), dict(band_z_mm=[2, 1]),
                        dict(x_mm=[False]), dict(unknown=True)]:
            with self.assertRaises(ValueError):
                assess(*panels(), dict(SPEC, **options))
        xyz, tri = panels()
        for v, t in [(xyz, tri-1), (xyz, tri.astype(float)), (xyz[:, :2], tri), (xyz*np.nan, tri)]:
            with self.assertRaises(ValueError):
                assess(v, t, SPEC)

    def test_tracks_both_inputs(self):
        with tempfile.TemporaryDirectory() as root:
            mesh, config = Path(root)/'head.npz', Path(root)/'probe.json'
            xyz, tri = panels()
            np.savez(mesh, xyz=xyz, tri=tri)
            config.write_text(json.dumps(SPEC))
            old = study(mesh, config)
            config.write_text(json.dumps(dict(SPEC, pitch_deg=[0, 10])))
            np.savez(mesh, xyz=xyz*1.2, tri=tri)
            new = study(mesh, config)
            self.assertEqual(new['decision'], 'REVIEW')
            for k in ('config_sha256', 'mesh_sha256'):
                self.assertNotEqual(old[k], new[k])
