import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import guide_trial
import guide_volume
import reconcile
from cameras import HORIZONTAL
from detail import sha


class Warp(unittest.TestCase):
    def setUp(self):
        self.mesh = np.array([[0.,0,0],[5,0,0],[0,5,0],[5,5,0],[5,0,-20]])
        self.tri = [[0,1,2],[2,1,3],[1,4,3]]
        self.ctrl = dict(units='millimetres', neck_fade_z=[-15,-10], orbit_radii=[1,2],
                         regularisation=.05, area_limits=[.6,1.4],eyes={},
                         anchors=[dict(source=[0,0,0],target=[1,None,None],radius=3.)])

    def test_partial_constraints_and_rigid_neighbourhood(self):
        y,stats=guide_volume.fit(self.mesh,self.tri,self.ctrl)
        np.testing.assert_array_equal(y[:,1:],self.mesh[:,1:])
        np.testing.assert_array_equal(y[-1],self.mesh[-1])
        self.assertGreater(y[0,0]-self.mesh[0,0],y[1,0]-self.mesh[1,0])
        self.assertEqual(stats['triangles'],3)
        self.ctrl['eyes']['A']=dict(centre=[0,0,0],translation=[0,.1,.2])
        z,_=guide_volume.fit(self.mesh,self.tri,self.ctrl)
        np.testing.assert_array_equal(z[0],[0,.1,.2])
        self.ctrl['eyes']['B']=self.ctrl['eyes']['A']
        with self.assertRaises(ValueError):
            guide_volume.fit(self.mesh,self.tri,self.ctrl)

    def test_unsafe_warp(self):
        for update in [dict(radius=0),dict(target=[None]*3),dict(target=[12,None,None])]:
            with self.subTest(update=update), self.assertRaises(ValueError):
                c=dict(self.ctrl,anchors=[dict(self.ctrl['anchors'][0],**update)])
                guide_volume.fit(self.mesh,self.tri,c)
        with self.assertRaises(ValueError):
            guide_volume.fit(self.mesh,[[1,1,3]],self.ctrl)


class Trial(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.config=self.root/'trial.json'
        self.spec=dict(revision='v1', controls='controls',fit=['front','left'],held_out=['right','left54'],
                       stock='control',fitted='test',views={},max_regression_pct=.2)
        for file in ('stock','fit','controls','notes','original','critique','blind','matched'):
            (self.root/file).write_text(file)
        self.first={}
        for i,k in enumerate(self.spec['fit']+self.spec['held_out']):
            name=k+'.png'
            self.image(self.root/name,i+1,30)
            self.first[k]=sha(self.root/name)
            self.spec['views'][k]={r:dict(image=prefix+name,method='red',threshold=100,crown=8,chin=128)
                                   for r,prefix in [('reference',''),('stock','control/'),('fitted','test/')]}
        self.rig('control','stock',{})
        self.rig('test','fit',{},default=31)
        self.review=dict(config='trial.json',report='report.json',revision='v1',stock_source='stock',
                         landmarks='front and left',uncertainty='ear root',retest='right',review='critique',
                         verdict='PASS',blockers=[])
        self.save()

    @staticmethod
    def image(path,shade,w):
        x=np.zeros((144,140,3),np.uint8)
        x[8:129,70-w:71+w,0]=255
        x[0,0,1]=shade
        Image.fromarray(x).save(path)

    def rig(self,name,source,overrides,default=35,scale=2):
        folder=self.root/name
        folder.mkdir(exist_ok=True)
        data=dict(engine='test',source=source,source_sha256=sha(self.root/source),frame=1,projection='ORTHO',
                  scale=scale,pivot=[0,0,0],distance=4,dimensions=[140,144],shots={})
        for i,(k,yaw) in enumerate(HORIZONTAL.items()):
            path=folder/(k+'.png')
            self.image(path,(20 if name=='control' else 40)+i,overrides.get(k,default))
            data['shots'][k]=dict(yaw=yaw,elevation=0,image=path.name,sha256=sha(path),
                matrix=reconcile.matrix(yaw,0,np.zeros(3),4).tolist())
        (folder/'guides.json').write_text(json.dumps(data))

    def save(self):
        self.config.write_text(json.dumps(self.spec))

    def audit(self):
        result=guide_trial.trial(self.config)
        (self.root/'report.json').write_text(json.dumps(result))
        return result

    def accept(self):
        guide_trial.check(self.root,self.review,sha(self.root/'test/guides.json'),[],set(),self.first)

    def test_fit_only_improvement_does_not_pass(self):
        self.rig('test','fit',dict(right=36,left54=35),default=30)
        r=self.audit()
        self.assertEqual(r['decision'],'REJECT')
        self.assertIn('no mean improvement on held_out',r['reasons'])
        self.assertIn('regression at right',r['reasons'])
        with self.assertRaises(ValueError):
            self.accept()
        self.rig('test','fit',dict(right=36),default=30)
        self.assertEqual(self.audit()['reasons'],['regression at right'])

    def test_review_binding(self):
        self.assertEqual(self.audit()['decision'],'REVIEW')
        self.accept()
        for field,bad in [('revision','r2'),('stock_source','fit'),('prefix','head-'),('blockers',['jaw'])]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.review[field]=bad
                self.accept()
            self.review.update(revision='v1',stock_source='stock',prefix='',blockers=[])
        (self.root/'controls').write_text('adjusted')
        with self.assertRaises(ValueError):
            self.accept()

    def test_camera_and_data_leakage(self):
        with self.assertRaises(ValueError):
            guide_trial.trial(self.config,{sha(self.root/'stock')})
        self.spec['held_out'].append('front')
        self.save()
        with self.assertRaises(ValueError):
            guide_trial.trial(self.config)
        self.spec['held_out'].pop()
        self.save()
        self.rig('test','fit',{},default=30,scale=2.1)
        with self.assertRaises(ValueError):
            guide_trial.trial(self.config)
        self.rig('test','fit',{},default=30)
        self.spec['views']['right']['reference']['image']='left.png'
        self.save()
        with self.assertRaises(ValueError):
            guide_trial.trial(self.config)

    def test_reconciliation_calls_trial(self):
        self.audit()
        rig=dict(kind='calibrated',folder='test',source='fit',independent=True,provenance='art',trial=self.review)
        entry=dict(camera='level',anatomy='consistent',decision='first',verdict='PASS',blockers=[],
                   rig='a',shot='front',guide_sha256=sha(self.root/'test/front.png'),
                   design_sha256=sha(self.root/'front.png'),context=dict(front=self.first['front']),
                   generator='native',prompt='a study',resampled=False,second='second.png',selected='first')
        im=Image.new('RGB',(12,2048))
        im.putpixel((0,1),(50,100,100))
        im.save(self.root/'second.png')
        self.image(self.root/'original.png',100,32)
        entry['design_sha256']=sha(self.root/'original.png')
        reviews=dict(independent=True,fresh_context=True,before_feedback=True,images_only=True,
                     candidate_hidden=True,views=dict(front=dict(first=self.first['front'],
                     second=sha(self.root/'second.png'))),verdict='PASS',blockers=[])
        rec=dict(revision='sheet',mode='guided',original='original.png',discrepancies='notes',
                 candidate_hidden=True,withheld=[],verdict='PASS',blockers=[],rigs=dict(a=rig),
                 views=dict(front=entry),first={k:k+'.png' for k in self.first},
                 blind=dict(reviewer='A',report='blind',design_visible=False,**reviews),
                 matched=dict(reviewer='B',report='matched',design_visible=True,**reviews))
        def check():
            (self.root/'rec.json').write_text(json.dumps(rec))
            reconcile.check(self.root,dict(revision='sheet',reconciliation='rec.json'),dict(front='front.png'),[])
        check()
        self.review['revision']='stale'
        with self.assertRaises(ValueError):
            check()
        del rig['trial']
        with self.assertRaises(ValueError):
            check()
