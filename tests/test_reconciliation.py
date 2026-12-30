import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import bilateral
import reconcile
from cameras import ANGLES, HORIZONTAL
from detail import sha
from gate import face_views, VIEWS


class ReferenceReview(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for f in ('asset','candidate','notes','A','B','source-policy'):
            (self.root/f).write_text(f)
        rig = self.root/'rig'
        rig.mkdir()
        self.m = dict(projection='ORTHO',engine='CYCLES',scale=5,frame=1,distance=3,
                      dimensions=[24,32],pivot=[0,0,0],source='independent',
                      source_sha256=sha(self.root/'asset'),shots={})
        for n,(k,(y,e)) in enumerate(ANGLES.items()):
            img = rig/(k+'.png')
            self.image(img,n)
            self.m['shots'][k] = dict(yaw=y,elevation=e,image=img.name,sha256=sha(img),
                                      matrix=reconcile.matrix(y,e,np.zeros(3),3).tolist())
        self.save()
        for i,name in enumerate(('design','old','new')):
            self.image(self.root/(name+'.png'),25+i,2048)
        h = {n:sha(self.root/(n+'.png')) for n in ('design','old','new')}
        flags = dict(blockers=[],verdict='PASS')
        entry = dict(camera='far eye visible',anatomy='overlap correct',decision='retain',
            context={'front':h['old']},rig='head',shot='front',guide_sha256=self.m['shots']['front']['sha256'],
            design_sha256=h['design'],selected='second',second='new.png',generator='test',
            prompt='one portrait',resampled=False,**flags)
        review = dict(independent=True,fresh_context=True,images_only=True,before_feedback=True,
                      candidate_hidden=True,views={'front':dict(first=h['old'],second=h['new'])},**flags)
        self.rec = dict(revision='r1',original='design.png',discrepancies='notes',mode='guided',
                        first=dict(front='old.png'),rigs=dict(head=dict(folder='rig',source='asset',
                            independent=True,provenance='stock')),views=dict(front=entry),
                        candidate_hidden=True,withheld=['candidate'],
                        blind=dict(reviewer='Alpha',report='A',design_visible=False,**review),
                        matched=dict(reviewer='Beta',report='B',design_visible=True,**review),**flags)
        self.row = dict(revision='r1',identity={'original':'design.png'},reconciliation='rec.json')

    @staticmethod
    def image(path, n, height=32):
        im = Image.new('RGB', (24,height), (n,12,13))
        im.putpixel((10,10),(20,30,40))
        im.save(path)

    def save(self):
        (self.root/'rig/guides.json').write_text(json.dumps(self.m))

    def run_gate(self, selected='new.png'):
        (self.root/'rec.json').write_text(json.dumps(self.rec))
        reconcile.check(self.root,self.row,dict(front=selected),[])

    def test_selection(self):
        self.run_gate()
        with self.assertRaises(ValueError):
            self.run_gate('old.png')
        self.rec['views']['front']['selected']='first'
        self.run_gate('old.png')
        self.rec['views']['front']['context']={}
        with self.assertRaises(ValueError):
            self.run_gate('old.png')

    def test_fixed_requires_authority(self):
        self.rec.update(mode='fixed',authority='source-policy',reason='Existing locked artwork')
        self.rec['views']['front']={'selected':'first','blockers':[],'verdict':'PASS',
                                    'camera':'level','anatomy':'coherent','decision':'retain'}
        self.rec['blind']['views']['front'].pop('second')
        self.run_gate('old.png')
        self.rec['reason']=' '
        with self.assertRaises(ValueError):
            self.run_gate('old.png')

    def test_exclude_own_model_and_wrong_review(self):
        self.rec['withheld'].append('asset')
        with self.assertRaises(ValueError):
            self.run_gate()
        self.rec['withheld']=[]
        self.rec['matched']['reviewer']=' alpha '
        with self.assertRaises(ValueError):
            self.run_gate()
        self.rec['matched']['reviewer']='Beta'
        self.image(self.root/'new.png',33,2048)
        with self.assertRaises(ValueError):
            self.run_gate()

    def test_camera_axes_and_missing_shot(self):
        self.assertTrue(np.allclose(np.array(self.m['shots']['left']['matrix'])[:3,3],[3,0,0]))
        self.assertTrue(np.allclose(np.array(self.m['shots']['top']['matrix'])[:3,3],[0,0,3]))
        self.m['shots']['left35']['matrix'][0][3] += .01
        self.save()
        with self.assertRaises(ValueError):
            self.run_gate()
        del self.m['shots']['left35']
        self.save()
        with self.assertRaises(ValueError):
            self.run_gate()

    def test_stale_reused_or_small(self):
        for h,n in ((2048,26),(1448,29)):
            self.image(self.root/'new.png',n,h)
            with self.assertRaises(ValueError):
                self.run_gate()
        self.image(self.root/'rig/left72.png',128)
        with self.assertRaises(ValueError):
            reconcile.inspect_rig(self.root/'rig')

    def test_mask_bands_and_face_keys(self):
        model=dict(components={'c':['face']},subjects={'c':'sheet'})
        self.assertEqual(face_views(model,'c',VIEWS),{'head-'+s for s in HORIZONTAL if s!='back'})
        a=np.zeros((201,200),bool)
        a[:,20:166]=True
        x=bilateral.outline(a,0,200)
        b=a[:,::-1].copy()
        y=bilateral.outline(b,0,200,True)
        self.assertEqual(bilateral.measure(x,y)['bands']['vault']['mean_outline_pct'],0)
        b[12:76,30:34]=True
        z=bilateral.outline(b,0,200,True)
        self.assertAlmostEqual(bilateral.measure(x,z)['bands']['vault']['mean_span_pct'],2)
        b[12,0]=True
        with self.assertRaises(ValueError):
            bilateral.outline(b,0,200,True)

    def test_measurement_evidence(self):
        config, images, findings = {}, {}, {}
        for angle, pair in bilateral.PAIRS.items():
            findings[angle] = dict(verdict='PASS', blockers=[], camera='level', vault='continuous',
                                   jaw='stable', asymmetry='small local mark', decision='keep')
            for v in pair:
                image = v+'.png'
                images[v] = image
                a = np.zeros((200,180),dtype=np.uint8)
                a[12:190,36:142] = 250
                a[52,60] = len(config)
                Image.fromarray(a).save(self.root/image)
                config[v] = dict(image=image,mask=image,crown=12,chin=189)
        p = self.root/'pairs.json'
        p.write_text(json.dumps(config))
        d = bilateral.run(p)
        record = dict(config=p.name, report='report.json', findings=findings)
        report = self.root/'report.json'
        report.write_text(json.dumps(d))
        bilateral.check(self.root,record,images,[])
        d['pairs']['72']['relative_size_gap_pct']=100
        report.write_text(json.dumps(d))
        with self.assertRaises(ValueError):
            bilateral.check(self.root,record,images,[])
