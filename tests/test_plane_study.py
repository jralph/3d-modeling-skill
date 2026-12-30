import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from plane_study import probes, measure, check_lock


class PlaneStudy(unittest.TestCase):
    def setUp(self):
        self.pt = dict(crown=[150,10], chin=[150,210], nose=[70,142])
        self.sites = [[.30,.9],[.36,.88],[.42,.86]]
        self.q = probes(self.pt,self.sites,.02,.005,'left',[300,240])

    def test_pair_orientation(self):
        self.assertEqual(self.q['columns'][0],[130,186,194])
        right = probes(dict(self.pt,nose=[229,142]),self.sites,.02,.005,'right',[300,240])
        self.assertEqual(right['columns'],[[299-x,y0,y1] for x,y0,y1 in self.q['columns']])

    def test_invalid_footprints(self):
        for sites,d,r in [(self.sites, .001,.0001), (self.sites,.01,.02),
                          (self.sites*2,.02,.005), ([[.4,.8],[.5,.6],[.7,float('nan')]],.02,.005)]:
            with self.assertRaises(ValueError):
                probes(self.pt,sites,d,r,'left',[300,240])
        with self.assertRaises(ValueError):
            probes(self.pt,self.sites,.02,.005,'right',[300,240])

    def test_display_is_signed_and_not_an_angle(self):
        image = np.full((240,300,3),90,dtype=np.uint8)
        for x,y0,y1 in self.q['columns']:
            image[y0-1:y0+2,x-1:x+2]=110
            image[y0,x]=0
        self.assertAlmostEqual(measure(image,self.q,False)['median'],20)
        self.assertAlmostEqual(measure(255-image,self.q,False)['median'],-20)
        with self.assertRaises(ValueError):
            measure(image,self.q,True)

    def test_known_normals(self):
        image = np.zeros((240,300,3))
        image[:]=[127.5,127.5,255]
        for x,y0,y1 in self.q['columns']:
            image[y0-1:y0+2,x-1:x+2]=[255,127.5,127.5]
        self.assertAlmostEqual(measure(image,self.q,True)['median'],90)

    def test_lock(self):
        rig = dict(source_sha256='c'*64,frame=1)
        lock = dict(**rig,surface_sha256='a'*64,triangles=3,vertices=5)
        self.assertEqual(check_lock(lock,rig,None),'a'*64)
        for bad in [dict(lock,frame=2), dict(lock,source_sha256='b'*64),
                    dict(lock,surface_sha256='d'*64),dict(lock,vertices=0)]:
            with self.assertRaises(ValueError):
                check_lock(bad,rig,'a'*64)
