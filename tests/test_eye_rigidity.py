import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import eye_rigidity as eyes


class RigidEyes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        rng = np.random.default_rng(122)
        xyz = rng.normal(size=(900, 3))
        xyz *= 12 / np.linalg.norm(xyz, axis=1, keepdims=True)
        turn = np.array([[0., -1., 0.], [1., 0., 0.], [0., 0., 1.]])
        self.data = dict(states=['source', 'fitted', 'gaze'],
                         left=np.stack([xyz, xyz + 1, xyz @ turn + 1]) + [32, 0, 0],
                         right=np.stack([xyz, xyz - 1, xyz @ turn.T - 1]) - [32, 0, 0])
        self.rec = dict(capture='grey', eye_rigidity=dict(mode='rigid', samples='points.npz',
                                                         report='eyes.json'))

    def write(self):
        np.savez(self.root / 'points.npz', **self.data)
        result = eyes.analyse(self.root / 'points.npz', 'g1', 'grey')
        (self.root / 'eyes.json').write_text(json.dumps(result))
        return result

    def verify(self, revision='g1'):
        hashes = []
        eyes.verify(self.root, self.rec, revision, hashes)
        return hashes

    def test_rigid_and_stale(self):
        self.assertEqual(self.write()['verdict'], 'PASS')
        self.assertEqual(len(self.verify()), 2)
        with self.assertRaisesRegex(ValueError, 'Stale'):
            self.verify('g2')
        self.rec['capture'] = 'other'
        with self.assertRaisesRegex(ValueError, 'Stale'):
            self.verify()
        self.rec['capture'] = 'grey'
        self.data['right'][1] += 0.1
        np.savez(self.root / 'points.npz', **self.data)
        with self.assertRaisesRegex(ValueError, 'Stale'):
            self.verify()

    def test_one_stretched_globe_forged_report(self):
        self.write()
        self.data['right'][1, :, 0] *= 1.25
        np.savez(self.root / 'points.npz', **self.data)
        with self.assertRaisesRegex(ValueError, 'deformed'):
            self.verify()
        self.assertEqual(self.write()['verdict'], 'REJECT')

    def test_peak_catches_single_attachment(self):
        self.data['left'][2, 0, 2] += .3
        result = self.write()['eyes']['left']['checks']['gaze']
        self.assertLess(result['rms_mm'], eyes.RMS_MM)
        self.assertFalse(result['within_limits'])

    def test_reflection_fails(self):
        self.data['left'][2, :, 2] *= -1
        self.assertEqual(self.write()['verdict'], 'REJECT')

    def test_invalid_data(self):
        original = self.data['right']
        flat = original.copy()
        flat[:, :, 2] = 0
        for right in [flat, original * .001, original[:2], original[:, :4],
                      original * np.nan, self.data['left']]:
            self.data['right'] = right
            with self.assertRaises(ValueError):
                self.write()
        self.data['right'] = original
        self.data['states'] = ['source', 'fitted', 'fitted']
        with self.assertRaises(ValueError):
            self.write()

    def test_alternate_requires_specific_evidence(self):
        self.rec['eye_rigidity'] = dict(mode='alternate', design='Mechanical slit',
             equivalent_test='Blade travel through full closure', reviewer='critic',
             revision='g1', capture='grey', evidence='test.txt', verdict='PASS')
        with self.assertRaises(ValueError):
            self.verify()
        (self.root / 'test.txt').write_text('closure checked')
        self.assertEqual(len(self.verify()), 1)
        with self.assertRaises(ValueError):
            self.verify('g2')
        self.rec.pop('eye_rigidity')
        with self.assertRaises(ValueError):
            self.verify()

    def test_grey_gate_replays_the_captured_pair(self):
        from PIL import Image
        from test_detail import study
        from gate import eye_checks
        d = self.root
        Image.new('L', (8, 8), 128).save(d/'front.png')
        Image.new('L', (8, 8), 32).save(d/'orbit.png')
        (d/'camera.json').write_text('{}')
        (d/'reference.json').write_text(json.dumps(dict(subjects=dict(A=dict(
            head_library=dict(front='front'))))))
        plan = dict(subjects={'A':['front']}, components={'A':['head']})
        cam = dict(image='front.png', camera='camera.json')
        entry = dict(verdict='PASS', finding='aligned', isolated='orbit.png', camera='camera.json')
        for key in ('pair', 'image_left', 'image_right'):
            entry[key] = study(d, 'front.png', key, grey=True)
        np.savez(d/'points.npz', **self.data)
        capture = eyes.sha(d/'front.png')
        report = eyes.analyse(d/'points.npz', 'r', capture)
        (d/'eyes.json').write_text(json.dumps(report))
        (d/'section.txt').write_text('fixture section')
        self.rec.update(capture=capture, eyes=dict(front=entry), eye_section='section.txt')
        row = dict(revision='r', head_review=dict(bare_review=self.rec,
                                                   views=dict(front=dict(bare=cam))))
        def check():
            hashes = []
            eye_checks(d, plan, 'A', row, {'front':'front.png'}, hashes, 'grey')
            self.assertIn(report['samples_sha256'], hashes)
            self.assertIn(eyes.sha(d/'eyes.json'), hashes)
        check()
        self.data['left'][2] *= 1.1
        np.savez(d/'points.npz', **self.data)
        with self.assertRaisesRegex(ValueError, 'deformed'):
            check()
        self.rec.pop('eye_rigidity')
        with self.assertRaisesRegex(ValueError, 'Missing grey eye'):
            check()
