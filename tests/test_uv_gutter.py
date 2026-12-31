import sys
from pathlib import Path
import unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from uv_gutter import measure


class Border(unittest.TestCase):
    def setUp(self):
        self.a=np.array([[.125,.125],[.375,.125],[.125,.375]])
    def test_quad(self):
        u=np.array([self.a,.5-self.a])
        r=measure(np.dstack([u,np.zeros((2,3))]),u,[256,128],16)
        self.assertEqual([r[k] for k in ('islands','close_island_pairs','short_boundary_islands')],[1,0,0])
    def test_shared_point(self):
        u=np.array([self.a,self.a+[.25,0]])
        r=measure(np.dstack([u,np.zeros((2,3))]),u,[256,128],4)
        self.assertEqual((r['islands'],r['close_island_pairs']),(2,1))
    def test_split_in_world(self):
        u=np.array([self.a,.5-self.a])
        p=np.dstack([u,np.array([[0]*3,[1]*3])])
        self.assertEqual(measure(p,u,[256,128],4)['close_island_pairs'],1)
    def test_gap(self):
        u=np.array([self.a,self.a+[.3125,0]])
        p=np.dstack([u,np.zeros((2,3))])
        self.assertEqual(measure(p,u,[256,128],8)['close_island_pairs'],0)
        self.assertEqual(measure(p,u,[256,128],9)['close_island_pairs'],1)
    def test_tile(self):
        u=self.a[None]
        r=measure(np.dstack([u,np.zeros((1,3))]),u,[256,128],16.25)
        self.assertEqual(r['short_boundary_islands'],1)
    def test_bad_request(self):
        with self.assertRaises(ValueError):
            measure(np.zeros((1,3,3)),self.a[None],[1,1],0)
