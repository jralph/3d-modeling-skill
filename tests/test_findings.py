import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from findings import AXES, check


class Findings(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.views = ['front', 'left54', 'left']
        for name in ['clay', 'normal', 'engine']:
            (self.root / name).write_text(name + ' observation')
        (self.root / 'config.json').write_text(json.dumps({'canonical': ['front']}))
        self.save('reference', self.row('reference'))
        self.question = dict(id='iris', kind='texture-dependent', views=['front', 'left54'],
                             observation='Absent pigment', reason='The aperture agrees',
                             test='Compare pupil contrast', status='deferred',
                             report='clay', form_evidence='normal')
        self.answer = dict(self.question, status='verified', result='Pupil stays distinct', report='engine')
        self.grey = self.row('grey', self.question)
        self.save('grey', self.grey)

    def row(self, stage, *items):
        review = dict(stage=stage, revision='r1', findings=list(items),
                      reasons={axis: 'Observed ' + axis for axis in AXES},
                      **dict.fromkeys(AXES, 'PASS'))
        if any(x.get('status') == 'deferred' for x in items) and stage == 'grey':
            review['artistic_quality'] = 'PENDING'
        return dict(revision='r1', visual_review=review, composition={'config': 'config.json'})

    def save(self, stage, row):
        (self.root / (stage + '.json')).write_text(json.dumps({'subjects': {'head': row}}))

    def run_check(self, stage, row):
        hashes = []
        check(self.root, stage, 'head', row, self.views, hashes)
        return hashes

    def reject(self, stage, row):
        with self.assertRaises(ValueError):
            self.run_check(stage, row)

    def test_explicit_coverage_and_revision(self):
        for stage in ('reference', 'grey', 'lod'):
            row = self.row(stage)
            self.assertEqual(self.run_check(stage, row), [])
            for change in [dict(revision='old'), dict(stage='trial'), dict(findings=None),
                           dict(reasons={}), dict(artistic_quality='PENDING')]:
                self.reject(stage, dict(row, visual_review=dict(row['visual_review'], **change)))
            for key in AXES:
                for value in ['REJECT', 'BLOCKED', 'PENDING']:
                    self.reject(stage, dict(row, visual_review=dict(row['visual_review'], **{key:value})))

    def test_appearance_only(self):
        hashes = self.run_check('grey', self.grey)
        self.assertEqual(len(hashes), 2)
        (self.root / 'normal').write_text('new normal evidence')
        self.assertNotEqual(self.run_check('grey', self.grey), hashes)
        for change in [dict(kind='geometry'), dict(kind='shading'), dict(kind='misc'),
                       dict(test=' '), dict(form_evidence=''), dict(form_evidence='clay'), dict(report='../clay'),
                       dict(views=['missing']), dict(views=[]), dict(views=['front']*2)]:
            self.reject('grey', self.row('grey', dict(self.question, **change)))
        for k in ['geometry', 'shading']:
            self.run_check('grey', self.row('grey', dict(self.question, kind=k, status='fixed')))
        self.reject('grey', self.row('grey', self.question, dict(self.question, id='IRIS')))

    def test_art_and_source_need_support(self):
        conflict = dict(self.question, kind='reference-inconsistency', status='reconciled',
                        authority='front', conflict='Profile angle varies')
        gain = dict(self.question, kind='artistic-improvement', status='accepted', id='trim',
                    benefit='Clear at gameplay size', tradeoff='Less ornament', identity_preserved=True)
        self.run_check('reference', self.row('reference', conflict))
        self.run_check('grey', self.row('grey', conflict, gain))
        for item in [dict(conflict, authority='left'), dict(conflict, conflict=''),
                     dict(gain, identity_preserved=False), dict(gain, benefit=''), dict(gain, tradeoff='')]:
            self.reject('grey', self.row('grey', item))

    def test_all_deferred_items_must_close(self):
        self.run_check('textured', self.row('textured', self.answer))
        self.run_check('textured', self.row('textured', dict(self.answer, views=self.views)))
        self.reject('textured', self.row('textured'))
        for change in [dict(kind='shading', status='fixed'), dict(id='other'), dict(test='New test'),
                       dict(views=['front']), dict(result=''), dict(status='deferred'),
                       dict(report='normal'), dict(report='clay')]:
            self.reject('textured', self.row('textured', dict(self.answer, **change)))
        (self.root / 'engine').write_bytes((self.root / 'clay').read_bytes())
        self.reject('textured', self.row('textured', self.answer))

    def test_no_late_deferral(self):
        for stage in ['reference', 'textured', 'lod']:
            self.reject(stage, self.row(stage, self.question))
        row = copy.deepcopy(self.grey)
        row['visual_review']['artistic_quality'] = 'PASS'
        self.reject('grey', row)
