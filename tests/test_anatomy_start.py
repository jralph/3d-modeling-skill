import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import anatomy_start as start


class AnatomyStart(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.head = dict(route='neutral', source='library', version='2', object='Head',
                         sha256='a' * 64, allowed_use='study', verified_neutral=True, control='fit 3')
        self.body = dict(route='direct', exception='unavailable', reason='no body source found',
                         checked='project and authorised art library', suitable_available=False,
                         control='original drawings, first fit')
        self.regions = dict(head=self.head, body=self.body)
        self.plan = dict(character=True, subjects={'base': 'sheet', 'coat': 'sheet'},
                         components={'base': ['face', 'body'], 'coat': ['collar']},
                         fits={'base': [], 'coat': ['adult']}, unfitted={'base': 'undressed'},
                         anatomy={'base': self.regions})
        item = dict(working_object='head', comparison='review.png', verdict='PASS',
                    regression=False, findings='profile checked in the matched views')
        self.row = dict(anatomy_review=dict(head=dict(item, source_sha256=self.head['sha256']),
                                            body=dict(item, working_object='body')))
        Image.new('RGB', (8, 8), 'grey').save(self.root / 'review.png')

    def test_independent_regions_and_gear(self):
        start.check_plan(self.plan)
        start.check_plan(dict(subjects={'coat': 'sheet'}, fits={'coat': ['adult']},
                              components={'coat': ['collar']}))
        start.check_plan(dict(subjects={'part': ['front']}, components={'part': ['body']}))
        self.regions.pop('head')
        with self.assertRaisesRegex(ValueError, 'head'):
            start.check_plan(self.plan)

    def test_base_in_pair_requires_both_regions(self):
        self.plan['pose_pairs'] = {'dressed': 'base'}
        self.plan['subjects']['dressed'] = 'sheet'
        self.plan['components']['base'] = ['custom labels']
        self.plan.pop('anatomy')
        with self.assertRaisesRegex(ValueError, 'body, head'):
            start.check_plan(self.plan)

    def test_unverified_or_fitted_source(self):
        for override in [dict(verified_neutral=False), dict(object=''), dict(sha256='x'),
                         dict(route='repair', repair_scope='old head', rebuild=True)]:
            with self.subTest(override=override), self.assertRaises(ValueError):
                start.decision(dict(self.head, **override), 'head')
        start.decision(dict(self.head, route='repair', repair_scope='fix lid', rebuild=False), 'head')

    def test_fresh_alone_never_justifies_a_direct_route(self):
        for override in [dict(exception='fresh'), dict(suitable_available=True),
                         dict(reason=''), dict(checked=''), dict(exception='opt-out'),
                         dict(exception='opt-out', instruction='rebuild from scratch')]:
            with self.subTest(override=override), self.assertRaises(ValueError):
                start.decision(dict(self.body, **override), 'head')
        start.decision(dict(route='direct', exception='opt-out', reason='brief',
                            instruction='Only use primitives, no bases', explicit_no_base=True,
                            control='first study'), 'head')
        for exception in ('incompatible', 'unavailable', 'rights'):
            start.decision(dict(self.body, exception=exception), 'body')

    def test_recorded_review_and_source_change(self):
        for stage in ('grey', 'textured'):
            hashes = []
            start.check_review(self.root, self.plan, 'base', self.row, stage, hashes)
            self.assertEqual(len(hashes), 2)
            for change in [dict(verdict='REJECT'), dict(regression=True), dict(source_sha256='b' * 64),
                           dict(comparison='missing.png'), dict(working_object=''), dict(findings='')]:
                reviews = self.row['anatomy_review'].copy()
                reviews['head'] = dict(reviews['head'], **change)
                with self.subTest(stage=stage, change=change), self.assertRaises(ValueError):
                    start.check_review(self.root, self.plan, 'base', dict(anatomy_review=reviews), stage, [])
            with self.assertRaises(ValueError):
                start.check_review(self.root, self.plan, 'base', {}, stage, [])

    def test_before_fit_and_full_gate(self):
        def write(name, data):
            (self.root / name).write_text(json.dumps(data), encoding='utf8')

        def run(script, *args):
            return subprocess.run([sys.executable, ROOT / 'scripts' / script, self.root, *args],
                                  capture_output=True, text=True)

        write('scope.json', self.plan)
        write('grey.json', dict(parent='approved', subjects={'base': self.row}))
        (self.root / 'reference.approved').write_text('approved')
        result = run('anatomy_start.py', 'base')
        self.assertEqual(result.returncode, 0, result.stderr)
        (self.root / 'reference.approved').write_text('changed')
        self.assertIn('Stale reference', run('anatomy_start.py', 'base').stderr)
        self.regions.pop('head')
        write('scope.json', self.plan)
        self.assertIn('missing anatomy decision for head', run('gate.py', 'reference').stderr)


if __name__ == '__main__':
    unittest.main()
