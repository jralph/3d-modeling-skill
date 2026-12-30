import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import reconstruct as r
import gate
from convert_volume import convert, mesh_field


class Reconstruction(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.config = self.root/'config.json'
        self.target = self.root/'target'
        self.views = {}
        self.spec = dict(units='cm',bounds=[[-2,-2,-2],[2,2,2]],spacing=.125,views={})
        for i,k in enumerate(['front','side','test']):
            folder = self.root/k
            folder.mkdir()
            im = Image.new('L',(80,80))
            ImageDraw.Draw(im).ellipse((20+i,20,60-i,60),fill=255)
            im.save(folder/'mask.png')
            Image.new('RGB',im.size,(70,80+i,90)).save(folder/'image.png')
            self.views[k]=k+'/image.png'
            self.spec['views'][k]=dict(yaw=[0,90,54][i],centre_px=[40,40],pixels_per_unit=20,
                image=self.views[k],mask=k+'/mask.png',role='holdout' if i==2 else 'fit')
            r.save(folder/'target.json',dict(reference='image.png',mask='mask.png'))
        r.save(self.config,self.spec)

    def test_sign_orientation_roundtrip(self):
        spec,cams = r.cameras(self.config)
        d,o,s = r.hull(spec,cams)
        self.assertLess(d[16,16,16],0)
        self.assertGreater(d[0,0,0],0)
        p,f = r.extract(d,o,s)
        a,b,c = p[f].transpose(1,0,2)
        self.assertGreater((np.cross(b-a,c-a)*a).sum(),0)
        d2,o2 = mesh_field(p,f,s)
        self.assertLess(r.sample(d2,np.zeros((1,3)),o2,s)[0],0)
        with self.assertRaisesRegex(ValueError,'closed mesh'):
            mesh_field(p,f[:-1],s)
        with self.assertRaisesRegex(ValueError,'Clipped'):
            r.hull(dict(spec,bounds=[[-.4]*3,[.4]*3]),cams)

    def test_reject_invalid_cameras(self):
        self.spec['views']['test']['role']='fit'
        r.save(self.config,self.spec)
        with self.assertRaisesRegex(ValueError,'holdout'):
            r.cameras(self.config)
        self.spec['views']['test']['role']='holdout'
        self.spec['views']['side']['yaw']=180
        r.save(self.config,self.spec)
        with self.assertRaisesRegex(ValueError,'baseline'):
            r.cameras(self.config)

    def test_held_out_colour_never_leaks(self):
        report = r.build(self.config,self.target)
        self.assertGreater(report['views']['test']['iou'],.5)
        self.assertEqual(report['irregular_edges'],0)
        Image.new('RGB',(80,80),'red').save(self.root/'test/image.png')
        again = r.build(self.config,self.root/'other')
        self.assertEqual(report['outputs']['gaussians.ply'],again['outputs']['gaussians.ply'])
        self.assertNotEqual(report['views']['test']['mae_rgb'],again['views']['test']['mae_rgb'])
        result = convert('splat-to-points',self.target/'gaussians.ply',self.root/'points')
        self.assertEqual(result['points'],report['splats'])
        field = convert('mesh-to-sdf',self.target/'surface.obj',self.root/'sdf',.13,'cm')
        self.assertLess(field['p95_surface_error'],.2)
        converted = convert('sdf-to-mesh',self.root/'sdf/field.npz',self.root/'surf')
        self.assertGreater(converted['triangles'],0)

    def test_chain(self):
        r.build(self.config,self.target)
        assessment = dict(config='config.json',bundle='target',report='config.json',mode='target',
            registration='orthographic',coverage='three',decision='test',holdout_review='ok',
            uncertainty='sides',verdict='PASS',blockers=[])
        row = dict(reconstruction_assessment=assessment,targets={k:k for k in self.views})
        r.save(self.root/'reference.json',dict(subjects={'test':row}))
        gate.reconstruction(self.root,'test',row,self.views,[])
        result = r.review(self.target,self.target/'surface.obj',self.root/'review')
        self.assertLess(result['metrics']['distance']['p95_absolute'],.125)
        grey = dict(revision='r1',surface=dict(obj='target/surface.obj'),
            volume_review=dict(revision='r1',report='config.json',verdict='PASS',blockers=[],
                               observation='test',bundle='review'))
        gate.volumetric(self.root,'test',grey,[])
        (self.root/'review/distance.ply').write_bytes(b'bad')
        with self.assertRaisesRegex(ValueError,'stale'):
            gate.volumetric(self.root,'test',grey,[])
        (self.target/'field.npz').unlink()
        with self.assertRaisesRegex(ValueError,'changed reconstruction'):
            gate.reconstruction(self.root,'test',row,self.views,[])
