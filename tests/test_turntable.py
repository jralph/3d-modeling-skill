import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from turntable import ANGLES, authority, check, inspect_orbit, scopes, sha
from view_fit import fit, project
from geometry_baseline import snapshot


class Turntable(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = self.root = Path(tmp.name)
        self.folder = d = root/'turn'
        d.mkdir()
        self.source = root/'head.blend'
        self.source.write_text('mesh')
        self.manifest = d/'orbit.json'
        self.data = data = dict(revision='v2', source_sha256=sha(self.source), engine='Cycles',frame=1,
            pivot=[1,0,5], projection='ORTHO', lens=50, ortho_scale=3, shift=[0,0],
            pixel_aspect=[1,1], dimensions=[8,10], frames=[])
        for yaw in ANGLES:
            c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
            m = [[c,0,s,1+2*s], [s,0,-c,-2*c], [0,1,0,5], [0,0,0,1]]
            if not yaw:
                data['front'] = m
            path = d/f'{yaw:03}.png'
            im = Image.new('RGB', (8,10))
            im.putpixel((3,1), (128,yaw//5,0))
            im.save(path)
            data['frames'].append(dict(yaw=yaw,image=path.name,camera=m,sha256=sha(path)))
        self.manifest.write_text(json.dumps(data))
        (root/'design').write_text('original')
        (root/'cameras').write_text('uncertain pitch')
        (root/'study').write_text('{"canonical":["front"]}')
        self.part = dict(primary='front',support=['side'],basis='agreement',protected='chin',
                         confidence='high',mode='constraint')
        ident = dict(revision='v1',original='design',camera_review='cameras',invariants='eye pivots',
                     regions={'face':self.part})
        self.ref = dict(revision='v1', identity=ident,composition={'config':'study'})
        (root/'reference.json').write_text(json.dumps({'subjects':{'A':self.ref}}))
        h = sha(self.manifest)
        for name in ['a','b']:
            (root/name).write_text('observations '+name)
        common = dict(verdict='PASS', blockers=[],independent=True, fresh_context=True, images_only=True,
                      before_feedback=True, manifest_sha256=h)
        self.review = dict(stage='grey',revision='v2',source='head.blend',folder='turn',
            review_order=['unaided','matched'],manifest_sha256=h,
            unaided=dict(common,report='a',reviewer='P',references_visible=False,angles=list(ANGLES),
                         continuity='stable',identity='consistent',anatomy='sound',wraparound='clear'),
            matched=dict(common,report='b',reviewer='Q',references_visible=True,
                         regions={'face':'consistent'},camera_fit='locked',artistic_preference='mesh',
                         reference_conflicts='none'))
        self.row = dict(revision='v2',turntables={'head':self.review})
        self.views = ['front','side']

    def validate(self):
        return inspect_orbit(self.folder,'v2',self.source)

    def test_frames(self):
        self.assertEqual(self.validate(),sha(self.manifest))
        self.source.write_text('new')
        with self.assertRaises(ValueError):
            self.validate()

    def test_wrong_geometry_or_order(self):
        for key in ['pivot','label','drift','gap','duplicate','tilt']:
            d = json.loads(json.dumps(self.data))
            frames = d['frames']
            if key=='pivot':
                d['pivot'][0] += 1
            elif key=='label':
                frames[2]['yaw'] = 11
            elif key=='drift':
                frames[11]['camera'][2][3] += .1
            elif key=='gap':
                frames.pop()
            elif key=='duplicate':
                frames[1]['image'] = frames[0]['image']
            else:
                d['front'][1][1] = 1
            self.manifest.write_text(json.dumps(d))
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.validate()

    def test_pixels(self):
        a,b = self.data['frames'][:2]
        (self.folder/b['image']).write_bytes((self.folder/a['image']).read_bytes())
        with self.assertRaisesRegex(ValueError,'Changed'):
            self.validate()
        b['sha256'] = a['sha256']
        self.manifest.write_text(json.dumps(self.data))
        with self.assertRaisesRegex(ValueError,'Repeated'):
            self.validate()

    def test_scope(self):
        plan = dict(components={'A':['box']},creatures=['B'])
        self.assertEqual(scopes(plan,'A',False,False),set())
        self.assertEqual(scopes(plan,'A',True,False),{'head'})
        self.assertEqual(scopes(plan,'A',True,True),{'head','assembly'})
        plan['components']['B'] = ['shell']
        self.assertEqual(scopes(plan,'B',False,False),{'assembly'})
        plan['turntables'] = ['A']
        self.assertEqual(scopes(plan,'A',False,False),{'assembly'})

    def test_baseline_requires_both_current_seals(self):
        (self.root/'scope.json').write_text('{}')
        (self.root/'grey.json').write_text(json.dumps({'subjects':{'A':self.row}}))
        with patch('geometry_baseline.check',side_effect=lambda root,stage,plan,previous: stage+'-seal'):
            with self.assertRaises(FileNotFoundError):
                snapshot(self.root,'A')
            (self.root/'reference.approved').write_text('reference-seal')
            (self.root/'grey.approved').write_text('outdated')
            with self.assertRaises(ValueError):
                snapshot(self.root,'A')
            (self.root/'grey.approved').write_text('grey-seal')
            result = snapshot(self.root,'A')
            self.assertEqual(result['geometry']['head']['source_sha256'],sha(self.source))
            self.assertEqual(result['original_sha256'],sha(self.root/'design'))

    def test_artwork(self):
        authority(self.root,self.ref,self.views,[])
        for change in [dict(primary='side'),dict(confidence='low'),dict(protected=''),
                       dict(support=['absent']),dict(mode='disputed',resolution='')]:
            original = self.part.copy()
            self.part.update(change)
            with self.assertRaises(ValueError):
                authority(self.root,self.ref,self.views,[])
            self.part.update(original)

    def test_review_order_and_independence(self):
        def review(used=None):
            hashes = [sha(self.root/'a')]
            check(self.root,'grey','A',self.row,self.views,{'head'},hashes,used)
            self.assertIn(sha(self.manifest),hashes)
        seen = set()
        review(seen)
        with self.assertRaises(ValueError):
            review(seen)
        for role, change in [
            ('unaided',dict(angles=list(ANGLES[:-1]))),('unaided',dict(references_visible=True)),
            ('matched',dict(reviewer=' p ')), ('matched',dict(verdict='REJECT')),
            ('matched',dict(report='a')),('matched',dict(regions={})),
            ('matched',dict(manifest_sha256='old')),('matched',dict(fresh_context=False)),
            ('unaided',dict(blockers=['collision'])),('unaided',dict(images_only=False))]:
            original=self.review[role]
            self.review[role]=dict(original,**change)
            with self.assertRaises(ValueError):
                review()
            self.review[role]=original
        self.review['review_order'].reverse()
        with self.assertRaises(ValueError):
            review()


class Calibration(unittest.TestCase):
    def test_pose_and_holdout(self):
        xyz=np.random.default_rng(1).normal(0,31,(14,3))
        true=np.array([42.,2.,-1.,2.5,240,320])
        screen=project(xyz,true)
        screen[-1] += [30,40]
        sample=dict(points={str(i):list(p) for i,p in enumerate(np.c_[xyz,screen])},held_out=['13'],
                    nominal=[54,0,0,2.5,240,320],bounds=[20,8,8,.4,32,32])
        result=fit(sample)
        np.testing.assert_allclose(result['pose'],true,atol=1e-5)
        self.assertAlmostEqual(result['fitted_px']['13'],50,places=5)
        self.assertEqual(result['near_bounds'],[])
        with self.assertRaises(ValueError):
            fit(dict(sample,held_out=[]))
        for point in sample['points'].values():
            point[1]=1
        with self.assertRaises(ValueError):
            fit(sample)
