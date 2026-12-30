import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import cranial
from cameras import HORIZONTAL
from detail import sha
from posture import POINTS
from reconcile import matrix


class CranialStudy(unittest.TestCase):
    def setUp(self):
        self.mask = np.zeros((240,260),bool)
        self.mask[20:221,80:215] = True
        self.mask[55:66,80:90] = False
        self.mask[135:160,64:83] = True
        self.points = np.array([[0,0,100],[0,-80,-100],[0,-95,-25],
                                [35,-80,0],[-35,-80,0],[72,5,-12],[-72,5,-12],
                                [140,30,-160],[-140,30,-160]],float)

    def test_signed_chord_and_reflection(self):
        r = cranial.outline_metrics(self.mask,20,220)
        self.assertAlmostEqual(r['forehead_deg'],np.degrees(np.arctan2(5,17)))
        self.assertAlmostEqual(r['nose_to_rear_pct']-r['brow_to_rear_pct'],8)
        self.assertEqual(r,cranial.outline_metrics(self.mask[:,::-1],20,220,True))

    def test_clipping_cannot_score(self):
        for value in [True,False]:
            with self.subTest(value=value),self.assertRaises(ValueError):
                mask = self.mask.copy()
                mask[69,:] = value
                cranial.outline_metrics(mask,20,220)

    def test_camera_sensitivity(self):
        p = cranial.pitch_sensitivity(self.points,[-3,0,3])
        self.assertLess(p['-3'],p['0'])
        self.assertEqual(p['0'],50)
        self.assertLess(p['0'],p['3'])
        with self.assertRaises(ValueError):
            cranial.pitch_sensitivity(self.points,[90])

    def test_isolate_eye_movement(self):
        a = dict(projection='ORTHO',dimensions=[240,240],engine='CYCLES',frame=1,
                 posture=dict(mm_per_unit=1000),distance=2,scale=.5,pivot=[0,0,0],
                 shots={k:dict(matrix=np.eye(4)) for k in HORIZONTAL})
        xyz = self.points.copy()
        xyz[3:5,2] -= 2.
        b = copy.deepcopy(a)
        first = (a,self.points,None)
        second = (b,xyz,None)
        self.assertEqual(cranial.fixed(first,second,2,.01),0.)
        with self.assertRaises(ValueError):
            cranial.fixed(first,second,1,.01)
        xyz[0,2] += 1.
        with self.assertRaises(ValueError):
            cranial.fixed(first,second,2,.01)
        b['shots']['left']['matrix'][0][3] = .005
        with self.assertRaisesRegex(ValueError,'camera'):
            cranial.fixed(first,second,2,5.)

    def test_end_to_end(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        def write(path,data):
            (root/path).write_text(json.dumps(data))
        vertices = {k:['Study',i] for i,k in enumerate(POINTS)}
        write('map.json',dict(vertices=vertices,mm_per_unit=1000))
        refs = {}
        for k in ['front','left','right']:
            mask = self.mask[:,::-1] if k=='right' else self.mask
            f = k+'-art.png'
            Image.fromarray(np.uint8(mask)*255).save(root/f)
            refs[k] = dict(image=f,mask=f,crown=20,chin=220,eye=120)
        trials = {}
        for name,drop in [('base',0),('lower',2)]:
            (root/name).mkdir()
            source = root/(name+'.blend')
            source.write_text('test fixture '+name)
            trials[name] = dict(source=source.name,folder=name,eye_down_mm=drop,mapping='map.json',
                                separation=dict(method='red',threshold=55))
            xyz = self.points.copy()
            xyz[3:5,2] -= drop
            p = dict(mapping_sha256=sha(root/'map.json'),mm_per_unit=1000,vertices=vertices,
                     points_mm=dict(zip(POINTS,xyz.tolist())))
            shots = {}
            for i,(k,yaw) in enumerate(HORIZONTAL.items()):
                path = root/name/(k+'.png')
                frame = Image.fromarray(np.uint8(self.mask)*255)
                frame.putpixel((6+i,4),75+drop)
                frame.save(path)
                shots[k] = dict(yaw=yaw,elevation=0,image=path.name,sha256=sha(path),
                                matrix=matrix(yaw,0,np.zeros(3),2).tolist())
            write(name+'/guides.json',dict(source=name,source_sha256=sha(source),engine='CYCLES',
                  frame=1,distance=2,scale=.44,pivot=[0,0,0],projection='ORTHO',
                  dimensions=[260,240],shots=shots,posture=p))
        data = dict(control='base',trials=trials,references={'design':refs},anchor_tolerance_mm=.001,
                    revision='test-1')
        path = root/'config.json'
        write(path,data)
        result = cranial.analyse(path)
        self.assertEqual(result['decision'],'REVIEW')
        self.assertAlmostEqual(result['trials']['lower']['views']['front']['eye_from_crown_pct'],51.,3)
        del refs['right']
        write(path,data)
        with self.assertRaisesRegex(ValueError,'profiles'):
            cranial.analyse(path)


if __name__ == '__main__':
    unittest.main()
