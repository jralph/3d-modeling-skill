import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import gate
import posture
from cameras import HORIZONTAL
from detail import sha
from reconcile import matrix


def save(path, obj):
    path.write_text(json.dumps(obj))


class HeadPlacement(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.mapping = self.root / 'vertices.json'
        self.vertices = {k:['Study', i] for i,k in enumerate(posture.POINTS)}
        save(self.mapping,dict(vertices=self.vertices,mm_per_unit=1000))
        self.limit = dict(shoulders=.01,placement=.01,shape=.01)
        self.source('base',0)
        self.source('chosen',8)
        self.source('master',8)
        self.config = self.make_config('trial','base','chosen',8)
        self.final = self.make_config('check','chosen','master',0)

    def source(self, name, back, scale=.55, pivot=(0,0,0), units=1000):
        root = self.root / name
        root.mkdir(exist_ok=True)
        source = self.root / (name+'.blend')
        source.write_text('test fixture '+name)
        xyz = np.array([[0,0,112],[0,-68,-100],[0,-96,-42],[32,-75,0],[-32,-75,0],
                        [70,0,-22],[-70,0,-22],[145,50,-154],[-145,50,-154]])
        xyz[:7,1] += back
        coords = dict(zip(posture.POINTS,xyz.tolist()))
        data = dict(mm_per_unit=units, vertices=self.vertices, mapping_sha256=sha(self.mapping),
                    points_mm=coords)
        shots = {}
        for i,(key,yaw) in enumerate(HORIZONTAL.items()):
            img = Image.new('RGB',(96,96))
            img.putpixel((i+2,len(name)),(255,255,255))
            path = root/(key+'.png')
            img.save(path)
            shots[key] = dict(yaw=yaw,elevation=0,image=path.name,sha256=sha(path),
                              matrix=matrix(yaw,0,np.asarray(pivot),2.).tolist())
        save(root/'guides.json',dict(source=name,source_sha256=sha(source),projection='ORTHO',
             engine='CYCLES',frame=1,pivot=pivot,distance=2.,scale=scale,dimensions=[96,96],
             posture=data,shots=shots))

    def make_config(self, name, a, b, back):
        def spec(k):
            return dict(source=k+'.blend',mapping=self.mapping.name,folder=k)
        path = self.root/(name+'.json')
        save(path,dict(revision='r1',before=spec(a),after=spec(b),translation_mm=[0,back,0],
                       limits_mm=self.limit))
        return path

    def move(self, key, axis, offset):
        path = self.root/'chosen/guides.json'
        data = posture.read(path)
        data['posture']['points_mm'][key][axis] += offset
        save(path,data)

    def item(self, config):
        result = posture.analyse(config)
        path = self.root/(config.stem+'-result.json')
        save(path,result)
        record = dict(config=config.name,result=path.name,revision='r1',verdict='PASS',blockers=[],
                      camera='fixed scale',neck='free',shoulders='fixed',crown='stable',
                      forward='profile reviewed',retest='repeated')
        for role in ['unaided','matched']:
            report = config.stem+role+'.txt'
            (self.root/report).write_text(report)
            record[role] = dict(reviewer=role,verdict='PASS',blockers=[],report=report,
                                rig_sha256=result['after']['rig_sha256'],independent=True,
                                fresh_context=True,before_feedback=True,images_only=True,
                                references_visible=role=='matched')
        return record

    def record(self):
        initial = dict(self.item(self.config),recheck_limits_mm=self.limit)
        return dict(revision='r1',posture=dict(blockout=initial,recheck=self.item(self.final)),
                    face_steps=[dict(step='skull'),dict(step='forehead_sockets')],
                    turntables=dict(head=dict(source='master.blend')))

    def test_signed_translation_and_orthographic_projection(self):
        result = posture.analyse(self.config)
        self.assertEqual(result['decision'],'REVIEW')
        self.assertEqual(result['measured_mm'],[0,8,0])
        after = result['after']
        self.assertEqual(after['measurements_mm']['ear_forward_of_shoulders'],42)
        self.assertEqual(after['measurements_mm']['chin_above_shoulders'],54)
        self.assertEqual(after['projected_px']['front']['eye_l'][1],48)
        for side,sign in [('left',1),('right',-1)]:
            self.assertAlmostEqual(after['projected_px'][side]['ear_l'][0],48+sign*8*96/550,4)

    def test_neutral_comparison_and_undeclared_translation(self):
        self.assertEqual(posture.analyse(self.final)['decision'],'REVIEW')
        self.source('chosen',6)
        self.assertEqual(posture.analyse(self.config)['blockers'],['placement'])

    def test_does_not_hide_head_or_support_drift(self):
        self.move('crown',2,2)
        self.move('shoulder_r',1,3)
        result = posture.analyse(self.config)
        self.assertEqual(result['decision'],'REJECT')
        self.assertEqual(result['blockers'],['shape','shoulders'])

    def test_registration_and_clipping(self):
        for args in [dict(scale=.54),dict(scale=.27),dict(units=10),dict(pivot=[0,0,.01])]:
            self.source('chosen',8,**args)
            with self.subTest(args=args),self.assertRaises(ValueError):
                posture.analyse(self.config)

    def test_stale_map_side_and_render(self):
        self.move('ear_l',0,-141)
        with self.assertRaisesRegex(ValueError,'anatomical sides'):
            posture.analyse(self.config)
        self.source('chosen',8)
        (self.root/'chosen/left.png').write_text('changed')
        with self.assertRaisesRegex(ValueError,'Changed spatial guide'):
            posture.analyse(self.config)
        self.source('chosen',8)
        self.mapping.write_text('{}')
        with self.assertRaisesRegex(ValueError,'mapping'):
            posture.analyse(self.config)

    def test_approval_and_replay(self):
        row = self.record()
        with self.assertRaises(ValueError):
            posture.checkpoint(self.root,'pilot',row,'parent')
        token,_ = posture.checkpoint(self.root,'pilot',row,'parent',True)
        row['face_steps'][1]['posture_seal'] = token
        posture.final(self.root,'pilot',row,'parent',[])
        with self.assertRaises(ValueError):
            posture.final(self.root,'pilot',row,'other',[])
        row['turntables']['head']['source'] = 'base.blend'
        with self.assertRaisesRegex(ValueError,'current grey'):
            posture.final(self.root,'pilot',row,'parent',[])
        (self.root/'trialmatched.txt').write_text('different review')
        with self.assertRaises(ValueError):
            posture.checkpoint(self.root,'pilot',row,'parent')

    def test_independent_review_and_new_critique(self):
        row = self.record()
        first = row['posture']['blockout']
        first['matched']['reviewer'] = ' UNaided '
        with self.assertRaisesRegex(ValueError,'separate'):
            posture.checkpoint(self.root,'pilot',row,'parent',True)
        first['matched']['reviewer'] = 'second'
        row['face_steps'][1]['posture_seal'] = posture.checkpoint(self.root,'pilot',row,'parent',True)[0]
        row['posture']['recheck']['matched']['report'] = first['matched']['report']
        with self.assertRaisesRegex(ValueError,'Repeat both'):
            posture.final(self.root,'pilot',row,'parent',[])

    def test_declaration_reference_and_scope(self):
        plan = dict(subjects={'base':'sheet','tunic':'sheet','bust':['side']},posture_subjects=['bust'])
        self.assertEqual(gate.posture_scope(plan,{'base':'base'}),{'base','bust'})
        plan['posture_subjects'] = ['unknown']
        with self.assertRaises(ValueError):
            gate.posture_scope(plan,{})
        hashes = []
        row = dict(revision='r1',posture=dict(self.item(self.config),authority='front',uncertainty='collar',
                                               report='trialmatched.txt'))
        posture.reference(self.root,row,hashes)
        self.assertEqual(len(hashes),1)
        row['posture']['uncertainty'] = ''
        with self.assertRaises(ValueError):
            posture.reference(self.root,row,[])

    def test_partial_grey_command_requires_reference_seal(self):
        row = self.record()
        del row['posture']['recheck']
        plan = dict(subjects={'bust':['front']},components={'bust':['head']},posture_subjects=['bust'])
        save(self.root/'scope.json',plan)
        save(self.root/'grey.json',dict(parent='reference-token',subjects=dict(bust=row)))
        command = ['gate.py',str(self.root),'grey','--posture','bust']
        with patch.object(sys,'argv',command),patch.object(gate,'check',return_value='reference-token'),\
                redirect_stderr(io.StringIO()),redirect_stdout(io.StringIO()) as out:
            with self.assertRaises(SystemExit):
                gate.main()
            (self.root/'reference.approved').write_text('reference-token')
            gate.main()
            self.assertTrue((self.root/('posture-'+out.getvalue().strip()+'.approved')).is_file())
            self.assertFalse((self.root/'grey.approved').exists())


if __name__ == '__main__':
    unittest.main()
