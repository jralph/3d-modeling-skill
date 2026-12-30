import sys,tempfile,unittest
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from gate import anatomy_checks,digest
from reconstruct import save
from head_width import compare, opposed

class HeadTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d=d=Path(tmp.name)
        for name,l,r in [('a',3,6),('b',2,7),('c',4,7)]:
            im=Image.new('L',(10,10))
            im.paste(255,(l,1,r+1,9))
            im.save(d/(name+'.png'))
        self.report,self.heat=compare(d/'a.png',d/'b.png',1,9,1,4)

    def test_width_and_translation(self):
        self.assertEqual(self.report['rows_over'],8)
        self.assertEqual(self.report['mean_absolute_width_px'],2)
        r,h=compare(self.d/'a.png',self.d/'c.png',1,9,1,4)
        self.assertEqual(r['rows'][0]['left'],-1)
        self.assertEqual(r['rows'][0]['right'],1)
        self.assertEqual(r['mean_absolute_width_px'],0)
        with self.assertRaisesRegex(ValueError,'Missing contour'):
            compare(self.d/'a.png',self.d/'c.png',0,9,1,4)

    def test_opposed_bound(self):
        test = opposed(self.report)
        self.assertEqual(test['minimum_pair_mean_error_px'], 1)
        self.assertEqual(test['incompatible_rows'], [])
        exact = opposed(dict(self.report, tolerance=0))
        self.assertEqual(exact['incompatible_rows'], list(range(1, 9)))
        shifted, _ = compare(self.d/'a.png', self.d/'c.png', 1, 9, 0, 4)
        self.assertEqual(opposed(shifted)['minimum_pair_mean_error_px'], 0)

    def test_review(self):
        d=self.d
        plan=dict(subjects={'A':['front']},components={'A':['face']})
        entry=dict(source=digest(d/'c.png'),identity='checked',registration='eye line',
                   bare='a.png',hair='b.png')
        lib=dict(state='haired',views=dict(front=entry),front='front',revision='1',
                 report='a.png',verdict='PASS',blockers=[],width_mask='a.png',
                 top=1,bottom=9,tolerance=1,scale=4)
        row=dict(revision='1',head_library=lib)
        def check(stage):
            anatomy_checks(d,plan,'A',row,{'front':'c.png'},[],stage)
        check('reference')
        entry['hair']='a.png'
        with self.assertRaisesRegex(ValueError,'Repeated'):
            check('reference')
        entry['hair']='b.png'
        save(d/'reference.json',dict(subjects=dict(A=row)))
        save(d/'metrics.json',self.report)
        self.heat.save(d/'heat.png')
        bare=dict(revision='1',verdict='PASS',blockers=[],globes='clear',lid_contact='ok',
                  corners='closed',width_finding='wide',reviewer='critic',report='metrics.json',
                  capture=digest(d/'b.png'),mask='b.png',measurements='metrics.json',heatmap='heat.png')
        row['head_review']=dict(state='haired',bare_review=bare,views=dict(front=dict(bare=dict(image='b.png'))))
        with self.assertRaisesRegex(ValueError,'outlying'):
            check('grey')
        bare['exceptions']='inferred region'
        check('grey')
        bare['heatmap']='c.png'
        with self.assertRaisesRegex(ValueError,'heatmap'):
            check('grey')

    def test_eye_studies(self):
        from test_detail import study
        from gate import eye_checks
        plan=dict(subjects={'A':['front']},components={'A':['face']})
        entry=dict(finding='spacing',verdict='PASS')
        for key,x,w in [('pair',0,10),('image_left',0,5),('image_right',5,5)]:
            entry[key]=study(self.d,'a.png',key+'Native')
            with Image.open(self.d/'a.png') as im:
                im.crop((x,0,x+w,10)).save(self.d/(key+'.png'))
        row=dict(revision='r',head_library=dict(front='front',eyes=dict(front=entry)))
        def check():
            eye_checks(self.d,plan,'A',row,{'front':'a.png'},[],'reference')
        check()
        entry['image_left']['image']='image_right.png'
        with self.assertRaisesRegex(ValueError,'native'):
            check()
        entry['occluded']='hidden'
        with self.assertRaisesRegex(ValueError,'occlusion'):
            check()
