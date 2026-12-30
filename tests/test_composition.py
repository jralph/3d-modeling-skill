import sys
import tempfile
import unittest
from pathlib import Path
import numpy as np
from scipy.ndimage import shift
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import composition as c
import decisions as d


class Composition(unittest.TestCase):
    def test_band_is_not_a_verdict(self):
        m=np.zeros((100,100),bool)
        m[10:90,35:65]=True
        _,small=c.disagreement(m,np.roll(m,1,axis=1),2)
        _,large=c.disagreement(m,np.roll(m,8,axis=1),2)
        self.assertEqual(small['beyond_band_fraction'],0)
        self.assertGreater(large['beyond_band_fraction'],0)
        self.assertNotIn('verdict',small)

    def test_bounded_fit(self):
        m=np.zeros((100,100),bool)
        m[10:90,35:65]=True
        test=np.indices(m.shape)[0]>67
        data,_=c.solve(m,shift(m,[0,4],order=0),7,.05,~test,test)
        self.assertAlmostEqual(data['dx_px'],-4,places=1)
        self.assertGreater(data['test']['after'],data['test']['before'])
        with self.assertRaises(ValueError):
            c.solve(m,m,4,.05,test,test)

    def test_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            (path/'proof').write_text('first')
            event=dict(stage='grey',subject='head',method='fit',revision='v1',outcome='PASS',
                       observation='supported',next='inspect',evidence='proof')
            d.history(path,event)
            d.history(path,dict(event,outcome='REJECT',revision='v2'))
            d.check_history(path,dict(history='00000.json',revision='v1'),'grey','head',[])
            (path/'proof').write_text('replaced')
            with self.assertRaises(ValueError):
                d.history(path)

    def test_regression(self):
        a=np.zeros((32,32,3))
        b=a.copy()
        b[5:11,5:11]=50
        data=c.regression(a,b,dict(eyes=dict(box=[0,0,16,16],pixel_limit=5,fraction_limit=.02)))
        self.assertTrue(data['eyes']['recheck'])
        part=dict(status='accepted',finding='retained',basis='measured',changed=True,neighbours=['eye'])
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'report').write_text('test')
            row=dict(revision='r1',regional_review=dict(revision='r1',report='report',retested=['brow'],
                regions=dict(brow=part,eye=dict(part,changed=False,neighbours=[])),
                sections=dict(reason='test'),optimisation=dict(reason='test')))
            with self.assertRaisesRegex(ValueError,'regression'):
                d.regions(root,row,[])
