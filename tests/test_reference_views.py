"""CPU integration tests for registered reference comparisons."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cameras import HORIZONTAL
from segment_reference import segment, read_mask
from reference_views import camera, project, square, prepare, check_bundle
from reproject_views import raster, unproject, sample, assess
from pixal_plan import plan


class Projection(unittest.TestCase):
    def test_camera_directions_and_round_trips(self):
        for fov in (0,5,20):
            for name,angle in HORIZONTAL.items():
                mat = camera(angle,1.1,fov)
                R = mat[:3,:3]
                np.testing.assert_allclose(R.T@R,np.eye(3),atol=1e-9)
                self.assertAlmostEqual(np.linalg.det(R),1.)
                if name.startswith('left'):
                    self.assertGreater(mat[0,3],0)
                if name=='front':
                    self.assertLess(mat[1,3],0)
                    self.assertAlmostEqual(mat[0,3],0)
                yx = ([14,32,60],[45,15,51])
                d = np.full((64,64),np.inf)
                d[yx] = [1.,1.1,1.2]
                _,points = unproject(d,mat,1.1,fov)
                p = project(points,mat,1.1,fov,64)
                np.testing.assert_allclose(p,np.column_stack((yx[1],yx[0],d[yx])),atol=1e-8)
        with self.assertRaises(ValueError):
            project(np.array([[0,-10,0]]),camera(0,1,0),1,0,64)

    def test_occlusion_and_depth(self):
        tri = np.array([[0,1,2],[3,4,5]])
        p = np.array([[0.,0,1],[4.,0,2],[0.,4,2],[0,0,4],[4,0,4],[0,4,4]])
        self.assertAlmostEqual(raster(p,tri,6,False)[1,1],1.5)
        self.assertAlmostEqual(raster(p,tri[::-1],6,True)[1,1],4/3)
        mat = camera(0,1.,0)
        scene = np.array([[0,0,0],[0,.4,0],[.2,0,0],[2,0,0]])
        rgba = np.full((11,11,4),255,dtype=np.uint8)
        rgba[:,7,3] = 0
        idx,_ = sample(scene,(mat,np.full((11,11),2.),rgba),1.,0,.01)
        self.assertEqual(idx.tolist(),[0])

    def test_component_and_transparency(self):
        rgba = np.zeros((120,90,4),np.uint8)
        rgba[23:93,10:80] = [245,36,28,255]
        rgba[35:65,30:60] = 0
        rgba[108:110,1:2] = 255
        im = Image.fromarray(rgba)
        m = segment(im,'alpha',seed=(15,51))
        self.assertFalse(m[47,45] or m[108,1])
        region = segment(im,'red-minus-blue',cutoff=100,fill=True)
        self.assertTrue(region[47,45])
        out = square(im,region,[45,60],120,240)
        self.assertEqual(out.size,(240,240))
        l,t,r,b = out.getchannel('A').getbbox()
        self.assertEqual(r-l,b-t)
        with self.assertRaises(ValueError):
            square(im,region,[45,60],65,240)
        with self.assertRaises(ValueError):
            segment(im,'alpha',seed=(0,0))
        with self.assertRaises(ValueError):
            segment(im.convert('RGB'),'alpha')


class Workflow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root/'views.json'
        self.out = self.root/'bundle'
        self.cfg = dict(subject='test',registration='Level',size=96,fov_deg=6,span=1.1,
                        fit=['front','left'],views={})
        for i,key in enumerate(('front','left','left54','right54')):
            mask = np.zeros((120,90),np.uint8)
            mask[25:95,10:80]=255
            Image.fromarray(mask).save(self.root/'mask.png')
            image = np.full((120,90,3),80+i*7,dtype=np.uint8)
            Image.fromarray(image).save(self.root/(key+'.png'))
            self.cfg['views'][key]=dict(image=key+'.png',mask='mask.png',centre=[45,60],window=120)

    def build(self):
        self.src.write_text(json.dumps(self.cfg))
        prepare(self.src,self.out)
        return check_bundle(self.out)

    def test_holdout_isolation(self):
        self.build()
        d = self.out/'fit'
        self.assertEqual({x.name for x in d.iterdir()},{'front.png','left.png','transforms.json'})
        with self.assertRaises(ValueError):
            self.build()
        (d/'left.png').write_bytes((d/'front.png').read_bytes())
        with self.assertRaises(ValueError):
            check_bundle(self.out)

    def test_duplicates_paths_and_pose(self):
        v = self.cfg['views']['left54']
        for x in ('front.png','../outside.png'):
            v['image']=x
            with self.assertRaises(ValueError):
                self.build()
        v['image']='left54.png'
        for fit in (['left','front'],list(self.cfg['views']),['front','left','left']):
            self.cfg['fit']=fit
            with self.assertRaises(ValueError):
                self.build()
        with self.assertRaises(ValueError):
            read_mask(self.root/'mask.png',(1,3))

    def test_offline_optional(self):
        self.build()
        plan1 = plan(self.out,self.root,self.root)
        self.assertEqual(plan1['status'],'OPTIONAL_UNAVAILABLE')
        fake = self.root/'inference_mv.py'
        fake.write_text('raise Exception("Do not execute") # --views_dir --output --seed --resolution --num_views')
        p = plan(self.out,self.root,self.root)
        self.assertEqual([a['views'] for a in p['trials']],[['front'],['front','left']])
        self.assertFalse(any(self.root.glob('*.glb')))
        (self.root/'views-1.glb').touch()
        with self.assertRaises(ValueError):
            plan(self.out,self.root,self.root)

    def test_cpu_only_projection(self):
        self.cfg['fov_deg']=0
        self.build()
        self.assertFalse((self.out/'fit/transforms.json').exists())
        with self.assertRaises(ValueError):
            plan(self.out,self.root,self.root)
        p = self.root/'box.npz'
        verts = np.array([[x,y,z] for x in [-.25,.25] for y in [-.25,.25] for z in [-.25,.25]])
        from scipy.spatial import ConvexHull
        np.savez(p,xyz=verts,tri=ConvexHull(verts).simplices)
        a = assess(self.out,p,self.root/'m',96)
        b = assess(self.out,p,self.root/'s',96,True)
        self.assertEqual(a['decision'],'REVIEW')
        self.assertEqual(set(a['test']),{'left54','right54'})
        for key in a['test']:
            self.assertEqual(a['test'][key]['iou'],b['test'][key]['iou'])
            self.assertEqual(a['test'][key]['front_mae_common'],b['test'][key]['rgb_mae'])
            self.assertEqual(a['test'][key]['common_pixels'],b['test'][key]['common_pixels'])
        self.assertGreater(a['test']['left54']['supported_fraction'],b['test']['left54']['supported_fraction'])
        self.assertTrue((self.root/'s/left54-support.png').exists())


class Lens(unittest.TestCase):
    def test_lens_changes_near_points_at_fixed_framing(self):
        from lens_sensitivity import study
        points = dict(crown=[0,0,100],chin=[0,0,-100],eye_l=[32,-80,0],eye_r=[-32,-80,0])
        shots = {k:{'matrix':camera(a,.5,0).tolist()} for k,a in HORIZONTAL.items()}
        config = dict(dimensions=[512,512],projection='ORTHO',scale=.5,distance=1,pivot=[0,0,0],
                      posture=dict(points_mm=points,mm_per_unit=1000),shots=shots)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'guide.json'
            path.write_text(json.dumps(config))
            ortho,persp=study(path,[20])['views']['front']
            self.assertAlmostEqual(ortho['height_px'],persp['height_px'])
            self.assertLess(ortho['eye_span_px'],persp['eye_span_px'])
            shots['left']['matrix']=shots['right']['matrix']
            path.write_text(json.dumps(config))
            with self.assertRaises(ValueError):
                study(path,[20])
