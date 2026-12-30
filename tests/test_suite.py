import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))
import install
import facets


class Suite(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def check_links(self, root):
        for page in root.rglob('*.md'):
            for dest in re.findall(r'\]\(([^ )]+)', page.read_text('utf8')):
                if '://' not in dest:
                    self.assertTrue((page.parent / dest.split('#')[0]).exists(), (page, dest))

    def test_install_all_and_one(self):
        self.assertEqual(len(install.MODULES), 54)
        self.check_links(ROOT / 'skills')
        self.check_links(ROOT / 'references')
        for index, selected in enumerate([[]] + [[m] for m in install.MODULES]):
            base = self.root / str(index)
            installed = install.install(base, selected)
            self.assertEqual(set(installed), set(selected or install.MODULES))
            self.assertEqual(len(list(base.rglob('SKILL.md'))), len(installed))
            self.check_links(base)
            for name in installed:
                d = base / name
                self.assertIn('name: ' + name + '\n', (d / 'SKILL.md').read_text('utf8'))
                self.assertIn('$'+name+' ', (d / 'agents/openai.yaml').read_text('utf8'))
                self.assertEqual(len(list((d/'references/modules').glob('*.md'))), len(install.MODULES) - 1)
                for script in (ROOT/'scripts').glob('*.py'):
                    self.assertEqual(script.read_bytes(), (d/'scripts'/script.name).read_bytes())
            with self.assertRaises(FileExistsError):
                install.install(base, selected)

    def test_invalid_selection(self):
        with self.assertRaises(ValueError):
            install.install(self.root, ['3d-geometry', '../escape'])
        self.assertEqual(list(self.root.iterdir()), [])

    def test_camera_matrix(self):
        from gate import VIEWS, DIAGNOSTICS
        stages = ['reference','grey','red','blue','green',*DIAGNOSTICS,'engine']
        self.assertEqual(len(stages), 13)
        baseline = None
        for stage in stages:
            subprocess.run([sys.executable,ROOT/'scripts/sheet.py',self.root,stage,'Test'],
                           stdout=subprocess.PIPE,check=True)
            shots = json.loads((self.root/stage/'plan.json').read_text())['shots']
            self.assertEqual(set(shots), set(VIEWS))
            self.assertEqual(len(shots), 53)
            if baseline is None:
                baseline = shots
            self.assertEqual(shots, baseline)
            for region in ('full', 'head', 'torso', 'legs', 'shins-feet'):
                for yaw in (35, 54, 72):
                    for side, sign in [('left', -1), ('right', 1)]:
                        self.assertEqual(shots[f'{region}-{side}{yaw}']['yaw'], sign*yaw)
            self.assertEqual(shots['full-up54']['elevation'], -54)

    def test_facets(self):
        mesh = self.root/'sample.obj'
        labels = self.root/'labels.json'
        mesh.write_text('v 0 0 0\nv 1 0 0\nv 1 1 0\nv 0 1 0\nf 1 2 3\nf 1 3 4\n')
        labels.write_text('["left","left"]')
        region = facets.analyse(mesh,labels)['groups']['left']
        self.assertEqual(region,dict(connected=True,triangles=2,max_internal_bend_deg=0))
        labels.write_text('["left","right"]')
        res = subprocess.run([sys.executable,ROOT/'scripts/facets.py',mesh,labels,self.root/'result.json'],
                             capture_output=True, text=True)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn('REJECT',res.stderr)
        labels.write_text('["smooth","smooth"]')
        with self.assertRaises(ValueError):
            facets.analyse(mesh,labels)

    def test_style_gate_end_to_end(self):
        from PIL import Image, ImageDraw
        from gate import DIAGNOSTICS
        d = self.root
        install.install(d/'bundle', ['high-res-low-poly'])
        scripts = d/'bundle/high-res-low-poly/scripts'

        def run(script, *args, fail=None):
            result = subprocess.run([sys.executable, scripts/script, *args], cwd=d,
                                    capture_output=True, text=True)
            if fail:
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(fail, result.stderr)
            else:
                self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout.strip()

        def write(path, data):
            (d/path).write_text(json.dumps(data), encoding='utf8')

        def gate(stage, *opts, **kwargs):
            return run('gate.py', '.', stage, *opts, **kwargs)

        write('scope.json', dict(style='high-res-low-poly', subjects={'tile':['front']},
                                 components={'tile':['plane']}))
        modes = ['grey','red','green','blue',*DIAGNOSTICS]
        for i, key in enumerate(['ref', 'mask', *modes]):
            im = Image.new('RGB', (80,80))
            ImageDraw.Draw(im).rectangle((8,8,72,72), fill='white' if key=='mask' else (70+10*i,135,160))
            im.save(d/(key+'.png'))
        (d/'tile.obj').write_text('v 0 0 0\nv 1 0 0\nv 1 1 0\nv 0 1 0\nf 1 2 3\nf 1 3 4\n')
        write('points.json', {'corner':[[8,8],[8,8]]})
        write('regions.json', ['tile','tile'])
        write('contrast.json',{k:{'front':dict(colour=True,greyscale=True,paired=False,
                                               coverage='complete',backdrop='black')} for k in modes})
        (d/'findings.md').write_text('Synthetic rectangular tile test fixture.')
        passed = dict(verdict='PASS', reviewer='fixture',revision='v1',report='findings.md',blockers=[])
        row = dict(passed,form_study='findings.md',comparison='tile',retest='fixture',views={'front':'ref.png'},evidence=['findings.md'])
        write('reference.json',dict(parent=gate('reference'),subjects={'tile':row}))
        gate('reference','--pass-review',fail='targets')
        row['targets']={'front':'.'}
        write('target.json',dict(reference='ref.png',mask='mask.png',regions={'tile':[0,0,80,80]}))
        run('form_review.py','target','.')
        write('reference.json',dict(parent=gate('reference'),subjects={'tile':row}))
        gate('reference','--pass-review',fail='reconstruction_assessment')
        row['reconstruction_assessment']=dict(mode='2d-only',registration='front',coverage='one view',
            decision='keep silhouette',reason='no second baseline',report='findings.md')
        write('reference.json',dict(parent=gate('reference'),subjects={'tile':row}))
        gate('reference','--pass-review',fail='composition')
        write('study.json',dict(canonical=['front'],views={'front':dict(image='ref.png',mask='mask.png')}))
        run('composition.py','study','study.json','study')
        row['composition']=dict(config='study.json',bundle='study',authority='front',invariants='corners',
            variation='light',review='findings.md',projection_limit='single view',
            decisions={'front':dict(result='minor',reason='lighting',basis='artistic')})
        from decisions import history
        for stage in ('reference','grey'):
            history(d/'records',dict(subject='tile',revision='v1',stage=stage,method='test',
                outcome='PASS',observation='flat',next='check',evidence='../findings.md'))
        row['history']='records/00000.json'
        from detail import sha
        def blind(stage,origin,current):
            row['visual_review']=dict(stage=stage,revision='v1',findings=[],
                design_fidelity='PASS',geometric_quality='PASS',artistic_quality='PASS',
                reasons=dict(design_fidelity='Square outline',geometric_quality='Flat plane',
                             artistic_quality='Clear planar style'))
            row['blind']=dict(passed,stage=stage,reviewer='test-critic',independent=True,
                 images_only=True,before_feedback=True,fresh_context=True,
                 views=dict(front=dict(pair_id='1',reference=origin,reference_sha256=sha(d/origin),
                     candidate_sha256=sha(d/current),finding='tile visible',verdict='PASS')))
        blind('reference','mask.png','ref.png')
        write('reference.json',dict(parent=gate('reference'),subjects={'tile':row}))
        parent = gate('reference','--pass-review')
        row['history']='records/00001.json'
        blind('grey','ref.png','grey.png')
        row['regional_review']=dict(revision='v1',report='findings.md',retested=['plane'],
            regions=dict(plane=dict(status='accepted',basis='measured',finding='level',changed=True,neighbours=[])),
            sections=dict(reason='plane'),optimisation=dict(reason='fixed camera'))
        (d/"findings.md").write_text("Changed plane evidence")
        gate("grey",fail="Stale history")
        (d/"findings.md").write_text("Synthetic rectangular tile test fixture.")
        run('compare.py','ref.png','grey.png','mask.png','mask.png','points.json','pair')
        run('surface.py','mesh','tile.obj','mesh')
        run('surface.py','view','pair/surface','--reference','ref.png','--mask','mask.png',
            '--ref-mask','mask.png','--grey','grey.png','--smooth','smooth.png','--matcap','matcap.png',
            '--normals','normals.png','--normal-encoding','linear')
        row.update(assembly=passed,components={'plane':passed},analysis={'front':'pair'},matches={'front':'1:1'},
                   discrepancies=[],views={'front':'grey.png'},contrast='contrast.json',comparisons='findings.md',
                   passes={k:{'front':k+'.png'} for k in modes[1:]},
                   surface=dict(passed,mesh_maps='mesh',obj='tile.obj',structure='PASS',topology='PASS',
                                views={'front':dict(verdict='PASS',observation='flat plane', relative_lines='edges match', relative_form='flat centre')}))
        def record():
            write('grey.json',dict(parent=parent,subjects={'tile':row}))
        decisions = row.pop('visual_review')
        record()
        gate('grey','--pass-review',fail='visual_review')
        row['visual_review'] = decisions
        record()
        gate('grey','--pass-review',fail='facets')
        run('facets.py','tile.obj','regions.json','facets.json')
        row['facets'] = dict(passed,labels='regions.json',measurements='facets.json')
        record()
        gate('grey','--pass-review',fail='style_steps')
        from form_review import STYLE_STEPS
        row['foundation_source']='tile.obj'
        row['style_steps']=[dict(passed,step=k,observation='test '+k) for k in STYLE_STEPS]
        row['surface']['views']['front']['distribution']='no interior detail'
        write('pair/distribution.json', {'regions':{'tile':[0,0,80,80]}})
        run('form_review.py','distribution','pair')
        record()
        gate('grey','--pass-review')
        gate('textured')
        write('pair/distribution.json', {'regions':{'tile':[5,5,75,75]}})
        gate('textured',fail='Stale or altered')
        (d/'pair/distribution').rename(d/'pair/original')
        run('form_review.py','distribution','pair')
        gate('grey','--pass-review',fail='changed target regions')
        (d/'pair/distribution').rename(d/'pair/changed')
        (d/'pair/original').rename(d/'pair/distribution')
        write('pair/distribution.json', {'regions':{'tile':[0,0,80,80]}})
        row['style_steps'].reverse()
        record()
        gate('grey','--pass-review',fail='unordered')
        row['style_steps'].reverse()
        record()
        write('regions.json', ['tile','different'])
        gate('textured',fail='stale facet')
        write('regions.json', ['tile','tile'])
        for name in ('relative-form.png','relative-lines.png'):
            location = d/'pair/surface'/name
            data = location.read_bytes()
            location.write_bytes(b'changed')
            gate('textured',fail='altered diagnostic')
            location.write_bytes(data)
        (d/'pair/surface/normals-straight.png').unlink()
        gate('textured',fail='normals-straight.png')
