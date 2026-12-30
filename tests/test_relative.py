import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from correspondence import classify, relief


class TestRelative(unittest.TestCase):
    def test_labels(self):
        valid = np.ones((65,65),bool)
        def edge(x, angle=0, support=.9):
            m = {key: np.zeros(valid.shape,'f') for key in ('straight','direction','span')}
            if x is not None:
                for key,val in zip(m,(.65,angle,support)):
                    m[key][32,x] = val
            return m
        for a,b,index,want in [
                (edge(30),edge(30,179),30,1), (edge(30),edge(34),30,4),
                (edge(30),edge(30,60),30,4), (edge(30),edge(30,0,.15),30,4),
                (edge(None),edge(30),30,2), (edge(30),edge(None),30,3),
                (edge(1),edge(64),1,3), (edge(None),edge(None),1,0)]:
            self.assertEqual(classify(a,b,valid,~valid,2)[0][32,index],want)
        self.assertEqual(classify(edge(10),edge(10),valid,valid,2)[0][32,10],5)
        self.assertFalse(classify(edge(30),edge(30),~valid,valid,2)[0].any())

    def test_relief_constant_and_break(self):
        a = np.full((96,96,3),120,dtype='f')
        for v in relief(a,1):
            self.assertFalse(v.any())
        a[:,48:] = 210
        for v in relief(a,1):
            self.assertGreater(v.max(),.1)
