import sys
from pathlib import Path
import unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from uv_audit import analyse,overlaps


class Atlas(unittest.TestCase):
    def setUp(self):
        self.a=np.array([[0.,0.],[1.,0.],[0.,1.]])
        self.p=np.column_stack([self.a,np.zeros(3)])
    def check(self,*t):
        return analyse(np.stack([self.p]*len(t)),np.stack(t),[1024,512])
    def test_edges(self):
        r=self.check(self.a,1-self.a)
        self.assertEqual((r['overlapping_pairs'],r['area_sum']),(0,1.))
        self.assertEqual(r['decision'],'REVIEW')
    def test_duplicate(self):
        r=self.check(self.a,self.a[::-1],self.a*.1+.2)
        self.assertEqual((r['overlapping_pairs'],r['negative_winding']),(3,1))
    def test_palette(self):
        r=self.check(self.a*0+.3)
        self.assertEqual((r['collapsed_uv'],r['texels_per_unit_p10_p50_p90']),(1,[]))
    def test_density(self):
        r=self.check(self.a*.5)
        self.assertAlmostEqual(r['texels_per_unit_p10_p50_p90'][1],(512*256)**.5)
    def test_off_tile(self):
        r=self.check(self.a+2)
        self.assertEqual(r['outside'],1)
    def test_stretch_same_density(self):
        a=self.check(self.a*[.25,.5])
        b=self.check(self.a*[.75,1/6])
        self.assertAlmostEqual(a['texels_per_unit_p10_p50_p90'][1],b['texels_per_unit_p10_p50_p90'][1])
        self.assertAlmostEqual(a['stretch_p50_p95_max'][0],1.)
        self.assertAlmostEqual(b['stretch_p50_p95_max'][2],9.)
    def test_empty(self):
        with self.assertRaises(ValueError):
            analyse(np.zeros((0,3,3)),np.zeros((0,3,2)),[1,1])
    def test_bad(self):
        with self.assertRaises(ValueError): self.check(self.a*np.nan)
        with self.assertRaises(ValueError): analyse([self.p],[self.a],[0,4])
    def test_sweep(self):
        r=list(overlaps(np.stack([self.a]*11),np.ones(11,bool),batch=4))
        self.assertEqual(len(r),55)
    def test_crossing(self):
        b=self.a*.35
        c=np.array([[.02,.4],[.4,.02],[.2,.2]])
        self.assertEqual(self.check(b,c)['overlapping_pairs'],0)
        self.assertEqual(self.check(b,c-.1)['overlapping_pairs'],1)
