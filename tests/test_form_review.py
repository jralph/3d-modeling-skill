import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import form_review as fr
import gate


class Evidence(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.d = Path(temp.name)
        self.im = Image.new('RGB',(96,96),'black')
        draw = ImageDraw.Draw(self.im)
        for x in range(16,90,16):
            draw.line((x,0,x,95),fill='white',width=4)
        self.im.save(self.d/'ref.png')
        Image.new('L',self.im.size,255).save(self.d/'mask.png')
        self.face = dict(scale_px=60,points={k:[20+i*4,40] for i,k in enumerate(fr.LANDMARKS)})
        self.spec = dict(reference='ref.png',mask='mask.png',regions={'whole':[0,0,96,96]},face=self.face)
        self.write('target.json',self.spec)
        self.pair = dict(scale_px=60,points={k:[v,v.copy()] for k,v in self.face['points'].items()})

    def write(self,name,data):
        (self.d/name).write_text(json.dumps(data))

    def test_reference_only_and_forgery(self):
        fingerprint = fr.execute('target',self.d)
        self.assertEqual(fr.execute('target',self.d,True),fingerprint)
        report = self.d/'target/report.json'
        info = json.loads(report.read_text())
        self.assertEqual(len(info['outputs']),8)
        self.im.save(self.d/'target/grid.png')
        info['outputs']['grid.png']=fr.digest(self.d/'target/grid.png')
        report.write_text(json.dumps(info))
        with self.assertRaisesRegex(ValueError,'Incorrect grid'):
            fr.execute('target',self.d,True)

    def test_orientation(self):
        valid = np.ones((96,96),bool)
        data,_ = fr.distribution(self.im,self.im.rotate(90),self.spec,[valid,valid])
        a,b = data['regions']['whole'].values()
        self.assertAlmostEqual(a['edge_density'],b['edge_density'])
        self.assertAlmostEqual(abs(a['orientation_deg']-b['orientation_deg']),90,places=3)

    def test_landmarks(self):
        self.pair['points']['chin'][1]=[71,44]
        data,_ = fr.facial(self.im,self.im,self.pair)
        self.assertEqual(data['landmarks']['nose']['distance_px'],0)
        self.assertEqual(data['landmarks']['chin']['delta_px'],[3,4])
        self.assertEqual(data['landmarks']['chin']['distance_px'],5)
        self.pair['points']['chin'][1]=[96,44]
        with self.assertRaises(ValueError):
            fr.facial(self.im,self.im,self.pair)
        del self.pair['points']['chin']
        with self.assertRaises(ValueError):
            fr.facial(self.im,self.im,self.pair)
        self.pair['hidden']={'chin':'outside crop'}
        fr.facial(self.im,self.im,self.pair)

    def test_face_workflow(self):
        plan = dict(components={'a':['face']},subjects={'a':'sheet'})
        self.assertEqual(len(gate.face_views(plan,'a',gate.VIEWS)),9)
        plan['subjects']['a']=['front']
        views = {'front':'ref.png'}
        row = dict(targets={'front':'.'},analysis={'front':'.'},revision='v1',
                   surface={'views':{'front':{'face':'matched'}}})
        self.write('reference.json',dict(subjects={'a':row}))
        fr.execute('target',self.d)
        gate.target_checks(self.d,plan,'a',row,views,[])
        paths=['ref.png','ref.png','mask.png','mask.png']
        self.write('measurements.json',dict(paths=paths,size=[96,96],inputs=[fr.digest(self.d/p) for p in paths]))
        steps=[dict(step=k,revision='v1',verdict='PASS',observation='test',
                    blockers=[],report='reference.json') for k in fr.FACE_STEPS]
        row['face_steps']=steps[::-1]
        with self.assertRaisesRegex(ValueError,'unordered'):
            gate.specialist_checks(self.d,plan,'a',row,views,[])
        row['face_steps']=steps
        self.pair['points']['jaw'][0]=[9,9]
        self.write('face.json',self.pair)
        fr.execute('face',self.d)
        with self.assertRaisesRegex(ValueError,'changed facial targets'):
            gate.specialist_checks(self.d,plan,'a',row,views,[])
