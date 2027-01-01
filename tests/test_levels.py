"""Scaled levels, animation clips and plane matching, from planning through every stage."""
import contextlib
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
import gate
import levels
import motion
import plane_match

BLENDER = shutil.which('blender')
AXES = ('design_fidelity', 'geometric_quality', 'artistic_quality')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def swing(**change):
    """A plain right-handed cut. The right palm faces left, so the thumb points up."""
    n = 61
    t = np.linspace(0, 1, n)
    turn = np.clip((t-.1)/.8, 0, 1)
    p = {}
    fixed = lambda *v: np.repeat([v], n, 0).astype(float)
    p['hips'], p['neck'] = fixed(0, 0, 1), fixed(0, 0, 1.5)
    p['shoulder_right'] = fixed(-.2, 0, 1.45)

    def along(angle):
        return np.stack([np.zeros(n), -np.sin(angle), np.cos(angle)], 1)
    a = np.radians(60+50*turn)
    b = a-np.radians(40-30*turn)
    c = b-np.radians(change.get('bend', 10)-10*turn)
    p['elbow_right'] = p['shoulder_right']+.3*along(a)
    p['wrist_right'] = p['elbow_right']+.26*along(b)
    p['hand_right'] = p['wrist_right']+.09*along(c)
    up = along(c-np.pi/2)
    p['index_right'], p['little_right'] = p['hand_right']+.03*up, p['hand_right']-.03*up
    p['palm_right'] = p['hand_right'].copy()
    p['grip_right'] = p['palm_right']+[.01, 0, 0]
    p['weapon_base'] = p['grip_right']
    p['weapon_tip'] = p['grip_right']+.8*along(c-np.radians(30))
    edge = along(c+np.radians(60))
    p['weapon_strike'] = p['weapon_base']+.03*(np.array([1., 0, 0]) if change.get('flat') else edge)
    p['target'] = fixed(*p['weapon_tip'][30])
    p['foot_left'] = fixed(.1, 0, 0)
    p['foot_left'][:, 1] += change.get('slide', 0)*t
    if change.get('stiff'):
        p['hand_right'] = p['wrist_right']+.09*along(b)
    return dict(units='m', space='world', up='Z', times=t.tolist(), events={'contact': change.get('contact', .5)},
                points={k: v.tolist() for k, v in p.items()})


CUT = dict(type='attack', bodies=['male', 'female'], arms=['right'], strike='edge', hit_time=.5,
           loop=False, planted=[{'foot': 'left', 'from': 0, 'to': 1}],
           holds=[{'hand': 'right', 'from': 0, 'to': 1}])


class Motion(unittest.TestCase):
    def test_natural_cut_and_each_fault(self):
        self.assertEqual(motion.measure(swing(), CUT)['failures'], [])
        for change, fault in ((dict(bend=50), 'right_wrist_thumb_deg'), (dict(bend=-45), 'right_wrist_little_deg'),
                              (dict(slide=.05), 'planted_0_left_mm'), (dict(contact=.6), 'contact_error_s'),
                              (dict(flat=True), 'strike_deg')):
            with self.subTest(fault):
                self.assertIn(fault, motion.measure(swing(**change), CUT)['failures'])
        self.assertIn('target_gap_mm', motion.measure(swing(contact=.7), CUT)['failures'])

    def test_folded_wrist_and_sliding_grip(self):
        data = swing()
        p = {k: np.array(v) for k, v in data['points'].items()}
        p['grip_right'][30:] += [0, .02, 0]
        p['hand_right'] = p['wrist_right']+[.09, 0, 0]
        data['points'] = {k: v.tolist() for k, v in p.items()}
        faults = motion.measure(data, CUT)['failures']
        self.assertIn('right_wrist_flex_deg', faults)
        self.assertIn('hold_0_right_mm', faults)

    def test_joints_move_together(self):
        self.assertIn('right_wrist_range_deg', motion.measure(swing(stiff=True), CUT)['failures'])
        self.assertLess(motion.active(np.r_[np.linspace(0, 9, 10), np.full(20, 9)])[1],
                        motion.active(np.r_[np.zeros(20), np.linspace(0, 9, 10)])[0])

    def test_loop_ignores_travel_only(self):
        clip = dict(CUT, type='idle', loop=True, planted=[], airborne='test')
        data = swing()
        for path in data['points'].values():
            for i, point in enumerate(path):
                point[:] = [*path[0][:1], path[0][1]+i*.01, path[0][2]]
        clip['arms'], clip['holds'] = [], []
        self.assertEqual(motion.measure(data, clip)['failures'], [])
        data['points']['hips'][-1][2] += .02
        self.assertIn('loop_gap_mm', motion.measure(data, clip)['failures'])

    def test_bad_traces(self):
        for change in (dict(units='cm'), dict(space='local'), dict(up='X'),
                       dict(times=np.linspace(0, 5, 61).tolist())):
            with self.subTest(change), self.assertRaises(ValueError):
                motion.measure(dict(swing(), **change), CUT)
        data = swing()
        del data['points']['elbow_right']
        with self.assertRaisesRegex(ValueError, 'elbow_right'):
            motion.measure(data, CUT)

    @unittest.skipUnless(BLENDER or os.environ.get('BLENDER'), 'Blender is optional')
    def test_blender_trace(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d/'points.json').write_text(json.dumps({
                'a': {'object': 'Cube'}, 'b': {'object': 'Rig', 'bone': 'Bone', 'end': 'tail'},
                'c': {'object': 'Rig', 'bone': 'Bone', 'offset': [0, .5, 0]}}))
            (d/'body.glb').write_text('body')
            setup = ('import bpy\nbpy.ops.wm.read_factory_settings(use_empty=True)\n'
                     'bpy.context.scene.unit_settings.scale_length=.01\n'
                     'bpy.ops.mesh.primitive_cube_add()\no=bpy.context.object\n'
                     'o.keyframe_insert("location",frame=1)\no.location.x=100\no.keyframe_insert("location",frame=25)\n'
                     'bpy.ops.object.armature_add(location=(0,0,2))\nbpy.context.object.name="Rig"\n'
                     's=bpy.context.scene\ns.frame_start=1\ns.frame_end=25\ns.render.fps=24\n'
                     f'bpy.ops.wm.save_as_mainfile(filepath={str(d/"clip.blend")!r})')
            blender = BLENDER or os.environ['BLENDER']
            for args in (['--python-expr', setup],
                         [str(d/'clip.blend'), '-P', str(ROOT/'scripts/blender_trace.py'), '--', str(d/'points.json'),
                          str(d/'trace.json'), '--clip', 'x', '--body', 'male', '--revision', 'r1',
                          '--body-file', str(d/'body.glb'), '--samples', '2']):
                done = subprocess.run([blender, '-b', '--python-exit-code', '1', *args], capture_output=True,
                                      text=True, timeout=180)
                self.assertEqual(done.returncode, 0, done.stdout[-1500:]+done.stderr[-1500:])
            data = json.loads((d/'trace.json').read_text())
            self.assertEqual(len(data['times']), 49)
            self.assertAlmostEqual(data['times'][-1], 1)
            np.testing.assert_allclose(data['points']['a'][-1], [1, 0, 0], atol=1e-5)
            np.testing.assert_allclose(data['points']['b'][0], [0, 0, .03], atol=1e-5)
            np.testing.assert_allclose(data['points']['c'][0], [0, 0, .025], atol=1e-5)


class Planes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def image(self, name, split=60, tiny=True, drop=False):
        a = np.zeros((120, 120, 3), np.uint8)
        a[10:110, 10:split] = (200, 0, 0)
        a[10:110, split:110] = (0, 200, 0)
        if tiny:
            a[20:25, 20:25] = (0, 0, 200)
        if not drop:
            a[80:100, 80:100] = (0, 90, 90)
        Image.fromarray(a).save(self.root/name)
        return self.root/name

    def test_shift_merge_and_loss(self):
        master = self.image('m.png')
        self.assertEqual(plane_match.compare(master, self.image('a.png', 62))['border_shift_px'], 2)
        self.assertEqual(plane_match.compare(master, self.image('b.png', tiny=False))['verdict'], 'PASS')
        self.assertEqual(plane_match.compare(master, self.image('c.png', 63))['verdict'], 'REPAIR')
        lost = plane_match.compare(master, self.image('d.png', drop=True))
        self.assertEqual((lost['verdict'], len(lost['missing'])), ('REPAIR', 1))
        extra = plane_match.compare(self.image('e.png', tiny=False), master)
        self.assertEqual(extra['verdict'], 'REPAIR')

    def test_antialiased_ids(self):
        master = self.image('m.png')
        with Image.open(master) as im:
            im.rotate(17, resample=Image.Resampling.BICUBIC).save(self.root/'soft.png')
        with self.assertRaisesRegex(ValueError, 'anti-aliased'):
            plane_match.compare(master, self.root/'soft.png')


class Gate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.shade = 0
        self.save('note.md', 'Synthetic fixture')
        for body in ('male', 'female', 'wolf'):
            self.save(body+'.glb', body)
        self.scope = dict(
            style='high-res-low-poly',
            subjects=dict(barrel='light', shirt='standard', house='standard', wolf='standard', cut='clip'),
            components=dict(barrel=['staves', 'hoops'], shirt=['shirt'], house=['walls', 'roof'], wolf=['head', 'body']),
            creatures=['wolf'], slots=['chest', 'waist'], fits=dict(shirt=['male', 'female']),
            bodies={k: dict(kind=k if k != 'wolf' else 'creature', file=k+'.glb', skeleton='human' if k != 'wolf' else 'wolf')
                    for k in ('male', 'female', 'wolf')},
            assets=dict(barrel=dict(kind='clutter'), shirt=dict(kind='gear', slot='chest', neighbours=['waist']),
                        house=dict(kind='building', interior=True), wolf=dict(kind='creature')),
            clips=dict(cut=CUT), lod_views={k: ['far', 'switch'] for k in ('barrel', 'shirt', 'house', 'wolf', 'cut')},
            plane_views={k: ['far'] for k in ('barrel', 'shirt', 'house', 'wolf')})
        for asset in self.scope['assets'].values():
            asset.update(reason='Everyday asset', distance='6 m', triangles=100)

    def save(self, name, data):
        path = self.root/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data if isinstance(data, str) else json.dumps(data), encoding='utf8')
        return name

    def shot(self, name):
        self.shade += 1
        path = self.root/name
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new('RGB', (64, 64), (self.shade % 256, self.shade//256, 90)).save(path)
        return name

    def gate(self, stage, *options, fail=None):
        out, err, code = io.StringIO(), io.StringIO(), 0
        with mock.patch.object(sys, 'argv', ['gate.py', str(self.root), stage, *options]), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                gate.main()
            except SystemExit as stop:
                code = stop.code
        if fail:
            self.assertNotEqual(code, 0, 'Expected: '+fail)
            self.assertIn(fail, err.getvalue())
        else:
            self.assertEqual(code, 0, err.getvalue())
        return out.getvalue().strip()

    def row(self, stage, subject, names, compare=None):
        files = {k: self.shot(f'{subject}/{stage}/{k}.png') for k in names}
        seen = {k: dict(verdict='PASS', finding='Clear', candidate_sha256=sha(self.root/v)) for k, v in files.items()}
        if compare:
            for k in seen:
                seen[k]['reference_sha256'] = sha(self.root/compare(k))
        flags = dict.fromkeys(('independent', 'fresh_context', 'images_only', 'before_feedback'), True)
        return dict(revision='r1', reviewer='fixture', comparison='Compared', retest='Checked', verdict='PASS',
                    blockers=[], evidence=['note.md'], views=files, discrepancies=[],
                    visual_review=dict(stage=stage, revision='r1', findings=[], reasons=dict.fromkeys(AXES, 'Good'),
                                       **dict.fromkeys(AXES, 'PASS')),
                    blind=dict(flags, stage=stage, revision='r1', reviewer='critic', report='note.md',
                               verdict='PASS', blockers=[], views=seen))

    def reference(self):
        rows = {}
        for name, level in self.scope['subjects'].items():
            names = (motion.references(CUT) if level == 'clip' else levels.ANCHORS[level] or ['concept'])
            rows[name] = row = self.row('reference', name, names)
            row.update(work_sheet='note.md', sources={k: 'Drawn for this test' for k in names})
        rows['cut']['motion_source'] = dict(origin='Recorded here', licence='Own work', uses='Timing', file='note.md')
        return rows

    def model(self, stage):
        library = json.loads((self.root/'reference.json').read_text())['subjects']
        mesh = 'v 0 0 0\nv 1 0 0\nv 1 1 0\nv 0 1 0\nv 0 0 1\nf 1 2 3\nf 1 3 4\nf 1 2 5\n'
        rows = {}
        for name, level in self.scope['subjects'].items():
            pairs = motion.views(CUT) if level == 'clip' else {}
            refs = library[name]['views']
            row = self.row(stage, name, levels.views(self.scope, name),
                           lambda k: refs[pairs[k]] if pairs else next(iter(refs.values())))
            if stage == 'textured':
                row.update(native_engine=True, capture_log='note.md')
            rows[name] = row
            if level == 'clip':
                row['motion'] = {}
                for body in CUT['bodies']:
                    trace = dict(swing(), clip=name, body=body, revision='r1', body_sha256=sha(self.root/(body+'.glb')),
                                 source='engine' if stage == 'textured' else 'blender')
                    path = self.root/self.save(f'cut/{stage}-{body}.json', trace)
                    self.save(f'cut/{stage}-{body}-report.json', motion.report(path, CUT))
                    row['motion'][body] = dict(trace=f'cut/{stage}-{body}.json', report=f'cut/{stage}-{body}-report.json',
                                               playback=dict(file='note.md', normal_speed='Flows', slow='No pops'))
                row['motion_review'] = dict(revision='r1', verdict='PASS', blockers=[], reviewer='fixture',
                                            report='note.md', notes=dict.fromkeys(motion.NOTES, 'Good'))
                continue
            kind = self.scope['assets'][name]['kind']
            self.save(name+'/mesh.obj', mesh)
            self.save(name+'/regions.json', ['wall', 'wall', 'side'])
            from facets import analyse
            self.save(name+'/facets.json', analyse(self.root/name/'mesh.obj', self.root/name/'regions.json'))
            row.update(components=dict.fromkeys(self.scope['components'][name], 'Good'),
                       checks=dict.fromkeys(levels.CHECKS[kind], 'Good'),
                       mesh=dict(revision='r1', obj=name+'/mesh.obj', labels=name+'/regions.json',
                                 measurements=name+'/facets.json', plane_finding='Two walls'))
            if stage == 'grey':
                row['passes'] = {p: {v: self.shot(f'{name}/{p}/{v}.png') for v in keys}
                                 for p, keys in levels.passes(self.scope, name).items()}
            if kind == 'gear':
                row['fit_checks'] = {b: dict(revision='r1', verdict='PASS', blockers=[], actual_body=True,
                                             reviewer='fixture', report='note.md', body_sha256=sha(self.root/(b+'.glb')),
                                             worn_with={'waist': 'Clear'}, clips='idle, walk, cut',
                                             hidden_skin='Torso', widest_gap='2 mm') for b in ('male', 'female')}
            if kind == 'creature':
                row['motion_check'] = dict(revision='r1', verdict='PASS', report='note.md',
                                           **{k: self.shot(f'wolf/{stage}-{k}.png') for k in ('rest', 'extreme', 'restored')})
        return rows

    def write(self, stage, rows):
        self.save('scope.json', self.scope)
        self.save(stage+'.json', dict(parent=self.gate(stage), subjects=rows))

    def broken(self, stage, rows, change, fail):
        bad = copy.deepcopy(rows)
        change(bad)
        self.write(stage, bad)
        self.gate(stage, '--pass-review', fail=fail)

    def test_every_stage_and_kind(self):
        rows = self.reference()
        self.broken('reference', rows, lambda r: r['shirt']['views'].pop('back'), 'missing reference images back')
        self.broken('reference', rows, lambda r: r['barrel'].pop('work_sheet'), 'work_sheet')
        self.broken('reference', rows, lambda r: r['cut']['motion_source'].update(licence=''), 'licence')
        self.broken('reference', rows, lambda r: r['barrel']['blind'].update(available=False), 'provisional')
        self.write('reference', rows)
        self.gate('grey', fail='reference.approved')
        self.gate('reference', '--pass-review')

        rows = self.model('grey')
        for change, fail in (
                (lambda r: r['cut']['views'].pop('female-contact-wrist'), 'images must be exactly'),
                (lambda r: r['cut']['motion'].pop('female'), 'measure every body'),
                (lambda r: r['cut']['motion_review']['notes'].pop('weight'), 'describe weight'),
                (lambda r: r['cut']['blind']['views']['male-load-wrist'].update(reference_sha256='0'), 'frozen reference'),
                (lambda r: r['shirt']['fit_checks']['female'].update(worn_with={}), 'neighbouring slot'),
                (lambda r: r['shirt']['fit_checks']['female'].update(body_sha256='0'), 'different body'),
                (lambda r: r['house']['checks'].pop('collision'), 'collision'),
                (lambda r: r['house']['views'].pop('interior'), 'interior'),
                (lambda r: r['wolf'].pop('motion_check'), 'motion_check'),
                (lambda r: r['barrel']['passes'].clear(), 'passes must be wireframe'),
                (lambda r: r['barrel'].update(verdict='REPAIR'), 'unresolved'),
                (lambda r: r['barrel'].pop('visual_review'), 'visual_review'),
                (lambda r: r['barrel']['blind'].update(fresh_context=False), 'blind review')):
            with self.subTest(fail):
                self.broken('grey', rows, change, fail)
        path = 'cut/grey-male.json'
        good = json.loads((self.root/path).read_text())
        self.save(path, dict(good, points=swing(slide=.05)['points']))
        report = motion.report(self.root/path, CUT)
        saved = (self.root/'cut/grey-male-report.json').read_text()
        self.write('grey', rows)
        self.gate('grey', '--pass-review', fail='stale motion report')
        self.save('cut/grey-male-report.json', report)
        self.gate('grey', '--pass-review', fail='planted_0_left_mm')
        self.save(path, good)
        self.save('cut/grey-male-report.json', saved)
        self.write('grey', rows)
        self.gate('grey', '--pass-review')

        rows = self.model('textured')
        def studio(r):
            trace = json.loads((self.root/r['cut']['motion']['male']['trace']).read_text())
            r['cut']['motion']['male']['trace'] = self.save('cut/studio.json', dict(trace, source='blender'))
        self.broken('textured', rows, studio, 'game engine')
        self.write('textured', rows)
        self.gate('textured', '--pass-review')

        master = np.zeros((90, 90, 3), np.uint8)
        master[10:80, 10:45], master[10:80, 45:80] = (200, 0, 0), (0, 200, 0)
        Image.fromarray(master).save(self.root/'master-ids.png')
        master[10:80, 45:50] = (200, 0, 0)
        Image.fromarray(master).save(self.root/'moved-ids.png')
        self.save('planes.json', plane_match.compare(self.root/'master-ids.png', self.root/'master-ids.png'))
        self.save('moved.json', plane_match.compare(self.root/'master-ids.png', self.root/'moved-ids.png'))
        done = json.loads((self.root/'textured.json').read_text())['subjects']
        rows = {}
        for name in self.scope['subjects']:
            source = next(iter(done[name]['views'].values()))
            rows[name] = self.row('lod', name, ['far', 'switch'], lambda k: source)
            if name != 'cut':
                rows[name]['plane_match'] = {'far': dict(report='planes.json', master='master-ids.png', game='master-ids.png')}
        self.broken('lod', rows, lambda r: r['barrel'].pop('plane_match'), 'compare planes in far')
        self.broken('lod', rows, lambda r: r['barrel']['plane_match']['far'].update(report='moved.json', game='moved-ids.png'),
                    'planes are missing or moved')
        self.write('lod', rows)
        self.gate('lod', '--pass-review')
        self.save('wolf.glb', 'changed wolf')
        self.gate('lod', '--pass-review')
        self.save('male.glb', 'changed man')
        self.gate('lod', fail='different body')

    def test_mesh_budget_and_planes(self):
        self.save('scope.json', self.scope)
        rows = self.reference()
        self.write('reference', rows)
        self.gate('reference', '--pass-review')
        rows = self.model('grey')
        self.save('barrel/regions.json', ['a', 'b', 'c'])
        from facets import analyse
        self.save('barrel/facets.json', analyse(self.root/'barrel/mesh.obj', self.root/'barrel/regions.json'))
        self.write('grey', rows)
        self.gate('grey', '--pass-review', fail='single triangles')
        rows['barrel']['mesh']['single_reason'] = 'A three sided fixture'
        self.write('grey', rows)
        self.gate('grey', '--pass-review')
        self.scope['assets']['barrel']['triangles'] = 2
        self.save('scope.json', self.scope)
        self.gate('reference', fail=None)
        rows = self.reference()
        self.write('reference', rows)
        self.gate('reference', '--pass-review')
        rows = self.model('grey')
        self.write('grey', rows)
        self.gate('grey', '--pass-review', fail='3 triangles, budget 2')

    def test_guided_planes(self):
        """Generated single-triangle planes pass only with their smooth master, layout and settings."""
        self.scope['facet_routes'] = {'barrel': 'guided-decimate'}
        self.save('scope.json', self.scope)
        self.write('reference', self.reference())
        self.gate('reference', '--pass-review')
        rows = self.model('grey')
        from facets import analyse
        self.save('barrel/regions.json', ['a', 'b', 'c'])
        self.save('barrel/facets.json', analyse(self.root/'barrel/mesh.obj', self.root/'barrel/regions.json'))
        self.save('barrel/start.obj', (self.root/'barrel/mesh.obj').read_text())
        for name in ('smooth.blend', 'layout.npz'):
            self.save('barrel/'+name, name)
        run = dict(version=1, method='guided-decimate', route='layout', source=sha(self.root/'barrel/smooth.blend'),
                   layout=sha(self.root/'barrel/layout.npz'), obj=sha(self.root/'barrel/start.obj'))
        self.save('barrel/run.json', run)
        rows['barrel']['mesh']['guided'] = dict(report='barrel/run.json', source='barrel/smooth.blend',
            start='barrel/start.obj', layout='barrel/layout.npz', smooth_review='note.md')
        for change, fail in ((lambda r: r['barrel']['mesh'].pop('guided'), 'guided'),
                             (lambda r: r['barrel']['mesh']['guided'].pop('smooth_review'), 'smooth_review'),
                             (lambda r: r['barrel']['mesh']['guided'].update(layout='note.md'), 'layout changed'),
                             (lambda r: r['barrel']['mesh']['guided'].update(source='note.md'), 'smooth master changed'),
                             (lambda r: r['barrel']['mesh']['guided'].update(start='note.md'), 'untouched facet output')):
            with self.subTest(fail):
                self.broken('grey', rows, change, fail)
        self.write('grey', rows)
        self.gate('grey', '--pass-review')
        self.save('barrel/start.obj', '# before\n'+(self.root/'barrel/mesh.obj').read_text())
        self.save('barrel/run.json', dict(run, obj=sha(self.root/'barrel/start.obj')))
        self.gate('grey', '--pass-review', fail='touch-ups')
        rows['barrel']['mesh']['guided']['touch_ups'] = 'Removed a sliver'
        self.write('grey', rows)
        self.gate('grey', '--pass-review')
        self.save('barrel/smooth.blend', 'edited')
        self.gate('textured', fail='smooth master changed')
        self.scope['facet_routes'] = {'cut': 'guided-decimate'}
        self.save('scope.json', self.scope)
        self.gate('reference', fail='facet route')

    def test_no_shortcut_for_people_or_bosses(self):
        def check(change, fail):
            plan = copy.deepcopy(self.scope)
            change(plan)
            with self.assertRaisesRegex(ValueError, fail):
                levels.check_plan(plan)
        levels.check_plan(self.scope)
        for kind in ('character', 'base', 'boss'):
            check(lambda p: p['assets']['wolf'].update(kind=kind), 'needs full')
        check(lambda p: p['subjects'].update(shirt='light'), 'needs standard')
        check(lambda p: p['subjects'].update(shirt='quick'), 'standard, light or clip')
        check(lambda p: p['components'].update(shirt=['Face']), 'human head or body')
        check(lambda p: p.update(neck={'shirt': {}}), 'full evidence')
        check(lambda p: p['fits'].update(shirt=['male']), 'male and female')
        check(lambda p: p['clips']['cut'].update(bodies=['female']), 'male and female')
        check(lambda p: p['bodies']['female'].update(skeleton='other'), 'one skeleton')
        check(lambda p: p['clips']['cut'].update(limits={'wrist_flex_deg': 90}), 'explain changed limits')
        check(lambda p: p['clips']['cut'].pop('hit_time'), 'hit_time')
        check(lambda p: p['assets']['shirt'].update(slot='tail'), 'equipment slots')
        check(lambda p: p['assets']['barrel'].pop('reason'), 'reason')
        check(lambda p: p.update(creatures=[]), 'creatures')

    def test_full_projects_keep_every_requirement(self):
        """Adding scaled subjects cannot relax a character that shares the ledger."""
        plan = dict(subjects={'hero': 'sheet', 'barrel': 'light'}, character=True, fits={'hero': []},
                    components={'hero': ['head', 'body'], 'barrel': ['staves']},
                    assets={'barrel': self.scope['assets']['barrel']})
        self.save('scope.json', plan)
        self.gate('reference', fail='hero: specify body fits')
        self.save('scope.json', dict(plan, unfitted={'hero': 'Base'}))
        self.gate('reference', fail='missing anatomy decision')
        self.save('scope.json', dict(plan, subjects={'hero': ['front'], 'barrel': 'light'}))
        self.gate('reference', fail='complete character and equipment sheets')

    def test_documented_plan(self):
        page = (ROOT/'references/levels.md').read_text('utf8')
        plan = json.loads(page.split('```json\n')[1].split('```')[0])
        self.assertEqual(levels.check_plan(plan), {})
        plane_match.check_plan(plan)
        self.assertEqual(len(levels.views(plan, 'sword-cut')), 32)

    def test_work_sheets(self):
        self.save('scope.json', self.scope)
        for name in self.scope['subjects']:
            done = subprocess.run([sys.executable, '-B', str(ROOT/'scripts/levels.py'), str(self.root), name],
                                  capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            for view in levels.views(self.scope, name):
                self.assertIn('- [ ] '+view+'\n', done.stdout)
        self.assertLess(len(levels.views(self.scope, 'barrel')), len(levels.views(self.scope, 'shirt')))


if __name__ == '__main__':
    unittest.main()
