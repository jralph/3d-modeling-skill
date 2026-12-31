import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from wearable_fit import evaluate, offsets, section


def ring(r):
    corners = [[-r, -r], [r, -r], [r, r], [-r, r]]
    faces = []
    for p, q in zip(corners, corners[1:]+corners[:1]):
        a, b, c, d = p+[-3], q+[-3], q+[3], p+[3]
        faces.extend([[a, b, c], [a, c, d]])
    return np.array(faces, float)


class WearableFit(unittest.TestCase):
    def test_inherited_shift(self):
        pts = {'hip': [[23, 60], [27, 70]], 'pouch': [[19, 68], [23, 78]]}
        self.assertEqual(offsets(pts, 'hip', 'pouch')['distance_px'], 0)
        pts['pouch'][1][0] -= 4
        self.assertEqual(offsets(pts, 'hip', 'pouch')['relative_px'], [-4, 0])

    def test_nested(self):
        r = section(ring(10), ring(12), [0]*3, [0, 0, 1], [1, 0, 0])
        self.assertEqual((r['valid'], r['negative']), (72, 0))
        self.assertAlmostEqual(r['minimum_mm'], 2)

    def test_slip(self):
        r = section(ring(10), ring(12)+[3, 0, 0], [0]*3, [0, 0, 1], [1, 0, 0])
        self.assertGreater(r['negative'], 0)
        self.assertAlmostEqual(r['minimum_mm'], -np.sqrt(2))
        self.assertAlmostEqual(r['samples'][36]['clearance_mm'], -1)

    def test_open_and_layers(self):
        r = section(ring(10), np.vstack((ring(12)[2:], ring(13)[2:])),
                    [0]*3, [0, 0, 1], [1, 0, 0])
        self.assertTrue(r['multiple'] and r['missing'])
        self.assertIsNone(r['minimum_mm'])

    def test_bad_geometry(self):
        with self.assertRaises(ValueError):
            section(ring(2), ring(3), [0]*3, [0, 0, 1], [0, 0, 2])
        with self.assertRaises(ValueError):
            section(ring(2), ring(3)*np.nan, [0]*3, [0, 0, 1], [1, 0, 0])
        with self.assertRaises(ValueError):
            offsets({'a': [[0, 0], [1, 1]]}, 'a', 'a')
        with self.assertRaises(ValueError):
            evaluate({})

