import unittest
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from reconstruct import save,load,sha
from shape_fit import solve,verify,inspect
from gate import head_checks,shape_checks


class FitTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d=Path(tmp.name)
        self.config=self.d/'controls.json'
        self.dest=self.d/'fit'
        self.p=np.array([[0.,0,0],[10,0,0],[0,10,0]])
        self.f=np.array([[0,1,2]])
        self.modes=np.zeros((1,3,3))
        self.modes[0,1,0]=1
        self.mesh()
        self.spec=dict(mesh='model.npz',units='mm',bounds={'width':[-3,3]},regularisation=.1,
                       holdout_slack_px=.1,limits=dict(min_edge_ratio=.6,max_edge_ratio=1.4,min_area_ratio=.6),
                       anchors={'A':[1],'B':[0]},views={},observations=[])
        for key,role,x in [('front','fit',1),('oblique','test',.8)]:
            self.spec['views'][key]=dict(role=role,projection=[[x,0,1-x],[0,1,0]])
            self.spec['observations'].append(dict(view=key,name=key,axis='x',a='A',b='B',
                                                  target_px=12*x,tolerance_px=.01))
        save(self.config,self.spec)

    def mesh(self):
        np.savez(self.d/'model.npz',positions=self.p,triangles=self.f,modes=self.modes,caps=[0,3,0])

    def test_replay(self):
        data=solve(self.config,self.dest)
        self.assertEqual(data['status'],'REVIEW')
        self.assertLess(data['mean_excess_px']['test']['after'],.1)
        self.assertEqual(data['quality']['locked_moved'],0)
        verify(self.config,self.dest)
        row=dict(revision='r1',surface=dict(obj='model.npz'),shape_fit=dict(revision='r1',reviewer='test',
                 verdict='PASS',blockers=[],report='controls.json',config='controls.json',bundle='fit',
                 evaluated_obj=sha(self.d/'model.npz'),retest='matched'))
        shape_checks(self.d,{'shape_fit':['base']},'base',row,[])
        self.spec['observations'][0]['target_px']=11
        save(self.config,self.spec)
        with self.assertRaisesRegex(ValueError,'Stale fit'):
            verify(self.config,self.dest)

    def test_protection(self):
        self.modes[0,0,0]=1
        self.mesh()
        with self.assertRaisesRegex(ValueError,'protected'):
            solve(self.config,self.dest)
        q=self.p.copy()
        q[1,0]=-10
        ok,data=inspect(self.p,q,self.f,np.ones(3)*25,self.spec['limits'])
        self.assertFalse(ok)
        self.assertEqual(data['flips'],1)

    def test_holdout(self):
        first=solve(self.config,self.dest)
        self.spec['observations'][1]['target_px']=5
        save(self.config,self.spec)
        second=solve(self.config,self.d/'other')
        self.assertEqual(first['parameters'],second['parameters'])
        self.assertEqual(second['status'],'REJECT')

    def test_heads(self):
        views={'front':'fitted.png'}
        plan=dict(subjects={'base':['front']},components={'base':['head','hair']})
        v=dict(finding='matched',verdict='PASS')
        for i,k in enumerate(['bare','fitted','hair']):
            v[k]=dict(image=k+'.png',camera=k+'.json')
            Image.new('RGB',(20,20),(100,i*30,0)).save(self.d/v[k]['image'])
            save(self.d/v[k]['camera'],dict(yaw=0))
        row=dict(revision='r1',head_review=dict(revision='r1',state='haired',verdict='PASS',
                 blockers=[],report='controls.json',views={'front':v}))
        head_checks(self.d,plan,'base',row,views,[])
        save(self.d/'hair.json',dict(yaw=30))
        with self.assertRaisesRegex(ValueError,'camera'):
            head_checks(self.d,plan,'base',row,views,[])
        row['head_review']['state']='bald'
        with self.assertRaisesRegex(ValueError,'isolated'):
            head_checks(self.d,plan,'base',row,views,[])

        plan['components']['base']=['head']
        views['front']='bare.png'
        head_checks(self.d,plan,'base',row,views,[])

    def test_repeat_camera(self):
        self.spec['views']['oblique']['projection']=[[2,0,0],[0,2,0]]
        save(self.config,self.spec)
        with self.assertRaisesRegex(ValueError,'distinct camera'):
            solve(self.config,self.dest)

    def test_fit_gate(self):
        solve(self.config,self.dest)
        review=dict(revision='r1',reviewer='critic',retest='oblique',verdict='PASS',
                    blockers=[],config='controls.json',bundle='fit',report='controls.json',
                    evaluated_obj=sha(self.config))
        row=dict(revision='r1',shape_fit=review,surface=dict(obj='controls.json'))
        shape_checks(self.d,{'shape_fit':['base']},'base',row,[])
        review['evaluated_obj']='stale'
        with self.assertRaisesRegex(ValueError,'Stale fitted'):
            shape_checks(self.d,{},'base',row,[])
