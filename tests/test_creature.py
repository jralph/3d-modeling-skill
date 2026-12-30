import json
import tempfile
import unittest
from pathlib import Path
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import assembly_index as index
from landmark_confidence import assess, write_map
from sculpt import Surface


class Workflow(unittest.TestCase):
    def test_surface_and_lock(self):
        v = [[x, y, z] for z in (0., .001) for y in range(3) for x in range(3)]
        f = [k for j in (0, 1, 3, 4, 9, 10, 12, 13)
             for k in ([j, j+1, j+4], [j, j+4, j+3])]
        surface = Surface(v, f)
        mask = np.ones(18)
        mask[3] = 0
        record = surface.stroke('inflate', 4, 2, .15, mask, 'lip')
        self.assertGreater(record['moved'], 3)
        self.assertAlmostEqual(surface.p[4, 2], .15)
        np.testing.assert_array_equal(surface.p[9:], v[9:])
        np.testing.assert_array_equal(surface.p[3], v[3])
        old = surface.p.copy()
        for anchor, radius, power in [(3, 5, 1), (4, .1, .2), (4, 1.6, 5)]:
            with self.assertRaises(ValueError):
                surface.stroke('grab', anchor, radius, power, mask, 'lip', [1, 0, 0])
        np.testing.assert_array_equal(surface.p, old)
        for brush in ['flatten', 'smooth', 'pinch']:
            surface.stroke(brush, 4, 2, .05, mask, 'lip')
        self.assertEqual(surface.log[1]['before'], record['after'])

    def test_visibility_and_instability(self):
        xy = np.zeros((3, 4, 2))
        xy[2, 3] = 4
        s = np.ones((3, 4))
        s[0, 1] = 5
        v = np.ones_like(s, dtype=bool)
        v[1, 2] = False
        r = assess(xy, s, v, 100, .03)
        self.assertEqual(r['eligible'], [True, False, False, False])
        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / 'map.svg'
            write_map(r, (99, 100), p)
            self.assertEqual(p.read_text().count('<circle'), 4)
        for bad in [-1, np.nan]:
            s[2, 0] = bad
            with self.assertRaises(ValueError):
                assess(xy, s, v, 100, .03)

    def test_motion_and_seal(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            def frame(name):
                Image.new('RGB', (90, 90), 'grey').save(root / (name+'.png'))
                return name+'.png'
            def shots(name):
                return {v: frame(name+v) for v in index.ANGLES}
            parts = {'a': dict(attachment='root', triangles=20, views=shots('a')),
                     'b': dict(attachment='a socket', triangles=26, views=shots('b'))}
            rec = dict(subject='crab', stage='grey', revision='one', parts=parts,
                       assembled=shots('body'), total_triangles=46)
            plan = dict(creatures=['crab'], components={'crab': list(parts)})
            row = dict(revision='one', assembly_index=dict(manifest='index.json', sheet='index.html'))
            def check():
                (root/'index.json').write_text(json.dumps(rec))
                return index.check(root, plan, 'crab', row, 'grey', [])
            (root/'index.html').write_text(index.build(root, rec, list(parts), 'grey', 'one', []))
            with self.assertRaises((KeyError, ValueError)):
                check()
            rec['motion'] = dict(revision='one', verdict='PASS', report='motion.md',
                                 rest=frame('idle'), extreme=frame('bend'), restored=frame('end'))
            (root/'motion.md').write_text('Claw clears the leg')
            (root/'index.html').write_text(index.build(root, rec, list(parts), 'grey', 'one', []))
            check()
            for key, value in [('revision', 'two'), ('total_triangles', 61), ('stage', 'textured')]:
                prev, rec[key] = rec[key], value
                with self.assertRaises(ValueError):
                    check()
                rec[key] = prev
            Image.new('RGB', (90, 90), 'red').save(root/'afront.png')
            with self.assertRaisesRegex(ValueError, 'Stale'):
                check()
            rec['parts']['a']['views']['side'] = 'afront.png'
            with self.assertRaisesRegex(ValueError, 'Reused'):
                check()

    def test_relax_preserves_source_and_pins(self):
        v = np.array([[0., 0., 0.], [1., 0., 0.], [1., 1., .1], [0., 1., 0.]])
        surface = Surface(v, [[0, 1, 2], [0, 2, 3]])
        with self.assertRaises(ValueError):
            surface.relax_displacement(v, 4, 'cheek')
        surface.p[0, 2] += .2
        surface.p[1, 2] += .1
        surface.relax_displacement(v, 2, 'cheek')
        self.assertTrue(0 < surface.p[0, 2] < .2)
        np.testing.assert_array_equal(surface.p[2:], v[2:])
        np.testing.assert_array_equal(v[0], [0, 0, 0])
        with self.assertRaises(ValueError):
            surface.relax_displacement(v, -1, 'cheek')
