import copy
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from cameras import HORIZONTAL
from lower_face import profile, check_motion
from posture import POINTS


class LowerFaceStudy(unittest.TestCase):
    def setUp(self):
        mask = np.zeros((260,280),bool)
        mask[20:221,80:225] = True
        mask[137:156,60:81] = True
        mask[170:179,72:82] = True
        mask[215:221,117:124] = False
        self.mask = mask

    def test_direction_and_original_pixels(self):
        a = profile(self.mask,20,220)
        b = profile(self.mask[:,::-1],20,220,True)
        self.assertEqual(a['rise_pct'],3)
        self.assertEqual(a['nose_to_pad_pct'],10)
        self.assertEqual(a['lip_to_pad_pct'],4)
        for k in ('rise_pct','nose_to_pad_pct','lip_to_pad_pct','nose_to_rear_pct'):
            self.assertEqual(a[k],b[k])
        self.assertEqual(a['underside_px'],[[96,221],[120,215]])
        self.assertEqual(b['underside_px'],[[183,221],[159,215]])
        self.mask[215:227,117:124] = True
        self.assertEqual(profile(self.mask,20,220)['rise_pct'],-3)

    def test_reject_occlusion_clipping_and_noise(self):
        for bad in (self.mask[:231], self.mask[:,::-1], self.mask[:,:196]):
            with self.assertRaises(ValueError):
                profile(bad,20,220)
        self.mask[204,120] = False
        with self.assertRaisesRegex(ValueError,'Unstable'):
            profile(self.mask,20,220)
        self.mask[197:,120] = True
        with self.assertRaisesRegex(ValueError,'Hidden'):
            profile(self.mask,20,220)

    def test_ear_isolation(self):
        rig = dict(projection='ORTHO',dimensions=[280,260],engine='CYCLES',frame=1,
                   posture=dict(mm_per_unit=1000),distance=2,scale=.5,pivot=[0,0,0],
                   shots={k:dict(matrix=np.eye(4)) for k in HORIZONTAL})
        base = (rig,np.zeros((len(POINTS),3)),dict(mapping_sha256='map'))
        trial = copy.deepcopy(base)
        for k in ('ear_l','ear_r'):
            trial[1][POINTS.index(k)] += [0,6,3]
        self.assertEqual(check_motion(base,trial,[6,3],.01),0)
        for delta in ([6,2],[0,0],[float('nan'),3],[6,True]):
            with self.assertRaises(ValueError):
                check_motion(base,trial,delta,.01)
        for k in POINTS:
            shifted = copy.deepcopy(trial)
            shifted[1][POINTS.index(k),2] += .5
            with self.assertRaises(ValueError):
                check_motion(base,shifted,[6,3],.01)
        trial[2]['mapping_sha256'] = 'new'
        with self.assertRaisesRegex(ValueError,'mapping'):
            check_motion(base,trial,[6,3],.01)
