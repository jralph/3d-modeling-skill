from pathlib import Path
from tempfile import TemporaryDirectory
import json, sys, unittest, subprocess
from PIL import Image, PngImagePlugin
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from poses import states,check,build,POSES
from gate import VIEWS,DIAGNOSTICS
from detail import sha
from review import check_blind


class Poses(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.d=Path(temp.name)
        self.scope=dict(subjects=dict(a='sheet',b='sheet',hat='sheet'),pose_pairs=dict(b='a'),
                        neck={k:dict(interface='same') for k in 'ab'})

    def test_sets(self):
        self.assertEqual(states(self.scope),dict(a='base',b='equipped'))
        for pairs in ({},{'a':'a'},{'hat':'a'}):
            with self.assertRaises(ValueError):
                states(dict(self.scope,pose_pairs=pairs))

    def test_full_matrix(self):
        from unittest.mock import patch
        import contextlib,io,sheet
        baseline={}
        for stage in ['reference','grey','red','blue','green',*DIAGNOSTICS,'engine']:
            for sub,state in states(self.scope).items():
                args=['sheet.py',str(self.d/sub),stage,'Example','--state',state]
                with patch.object(sys,'argv',args),contextlib.redirect_stdout(io.StringIO()):
                    sheet.main()
                out=self.d/sub/stage
                shots=json.loads((out/'plan.json').read_text())['shots']
                self.assertEqual(set(shots),set(VIEWS)|set(POSES))
                self.assertEqual(len(shots),35)
                self.assertEqual(shots,baseline.setdefault(sub,shots))
                self.assertEqual(shots['full-a-pose']['arms_below_horizontal'],54)
                self.assertEqual(shots['full-t-pose']['arms_below_horizontal'],0)
                if stage=='grey':
                    for i,key in enumerate(shots):
                        Image.new('RGB',(12,12),(i,ord(sub),0)).save(out/(key+'.png'))
                    with patch.object(sys,'argv',args+['--build']),contextlib.redirect_stdout(io.StringIO()):
                        sheet.main()
                    self.assertIn('T-pose',(out/'index.html').read_text())
        html=build(self.d,self.scope,'b','grey').read_text()
        self.assertEqual(html.count('<figure>'),4)
        self.assertIn('../../a/grey/full-t-pose.png',html)

    def test_scope_chooses_character(self):
        (self.d/'scope.json').write_text(json.dumps(self.scope))
        cmd=[sys.executable,str(ROOT/'scripts/sheet.py'),str(self.d/'a'),'engine','Scout']
        subprocess.run(cmd,check=True,capture_output=True)
        self.assertEqual(json.loads((self.d/'a/engine/plan.json').read_text())['state'],'base')
        self.assertNotEqual(subprocess.run(cmd+['--state','equipment'],capture_output=True).returncode,0)

    def test_missing_and_duplicate(self):
        rows={}
        for sub,state in states(self.scope).items():
            folder=self.d/sub/'reference'
            folder.mkdir(parents=True)
            for i,key in enumerate(['full-front',*POSES]):
                Image.new('RGB',(8,8),(i,ord(sub),0)).save(folder/(key+'.png'))
            rows[sub]=dict(revision='A',pose_review=dict(state=state,revision='A',verdict='PASS',
                blockers=[],framing='fixed',body_id='body',report='notes',
                poses={k:dict(coverage='yes',shoulders='yes',neck='yes',fit='yes') for k in POSES}))
        (self.d/'notes').write_text('Test only')
        def verify():
            check(self.d,self.scope,rows,'reference','reference',[])
        verify()
        rows['b']['pose_review']['body_id']='other'
        with self.assertRaisesRegex(ValueError,'Mismatched'):
            verify()
        rows['b']['pose_review']['body_id']='body'
        path=self.d/'b/reference/full-t-pose.png'
        path.write_bytes((self.d/'a/reference/full-t-pose.png').read_bytes())
        with self.assertRaisesRegex(ValueError,'Repeated'):
            verify()
        path.unlink()
        with self.assertRaises(FileNotFoundError):
            verify()

    def test_blind_packet(self):
        meta=PngImagePlugin.PngInfo()
        meta.add_text('comment','prior verdict')
        for i in range(2):
            Image.new('RGB',(24,24),(i,12,14)).save(self.d/f'private-{i}.png',pnginfo=meta)
        args=[sys.executable,str(ROOT/'scripts/review.py'),'--reference','private-0.png',
              '--view','private-1.png','--packet-dir','packet']
        res=subprocess.run(args,cwd=self.d,text=True,capture_output=True,check=True)
        spec=json.loads(res.stdout)
        self.assertEqual(spec['role'],'blind')
        self.assertNotIn('private',spec['prompt'])
        paths={f.name for f in (self.d/'packet').iterdir()}
        self.assertEqual(paths,{'instructions.txt','view-1.png','reference-1.png'})
        self.assertNotIn(b'prior verdict',(self.d/'packet/view-1.png').read_bytes())
        for field in ['--brief','--metrics','--view']:
            result=subprocess.run(args[:-2]+[field,'private-0.png'],cwd=self.d,capture_output=True)
            self.assertNotEqual(result.returncode,0)
        record=dict(stage='grey',revision='x',independent=True,fresh_context=True,images_only=True,
            before_feedback=True,verdict='PASS',blockers=[],reviewer='test',report='response',
            views=dict(front=dict(pair_id='1',finding='fixture',verdict='PASS',reference='private-0.png',
              reference_sha256=sha(self.d/'private-0.png'),candidate_sha256=sha(self.d/'private-1.png'))))
        (self.d/'reference.json').write_text(json.dumps(dict(subjects=dict(a=dict(views=dict(front='private-0.png'))))))
        (self.d/'response').write_text('fixture review')
        def verify(r):
            check_blind(self.d,'grey','a',dict(revision='x',blind=r),dict(front='private-1.png'),False,[])
        verify(record)
        for change in [dict(images_only=False),dict(fresh_context=False),dict(views={}),
                       dict(available=False,attempts=['offline'],reason='none'),dict(stage='lod')]:
            with self.assertRaises(ValueError):
                verify(dict(record,**change))
        (self.d/'private-1.png').write_bytes(b'altered')
        with self.assertRaisesRegex(ValueError,'Changed'):
            verify(record)
