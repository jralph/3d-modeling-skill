from pathlib import Path
import sys,unittest,tempfile
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from portrait_targets import run,fields,envelope,save
from portrait_review import check,check_crop
from test_detail import study


class Portrait(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.d=d=Path(temp.name)
        Image.fromarray(np.arange(144,dtype=np.uint8).reshape(12,12)).save(d/'front.png')
        self.config=dict(image='front.png',confidence='inferred from sections',
            anchors=[[0,0,0],[10,0,10],[0,10,0]],range=[0,10],
            planes={k:[[1,1],[5,2],[3,7]] for k in ('forehead','orbit','cheek','muzzle','jaw','chin')},
            rays=[[0,3,7],[30,4,8],[60,5,6]])
        save(d/'prior.json',self.config)
        self.entry=dict(config='prior.json',bundle='target',registration='fixed axes')
        for i,name in enumerate(['nose','mouth','left_ear','right_ear']):
            x=i*3
            with Image.open(d/'front.png') as im:
                im.crop((x,0,x+3,5)).save(d/(name+'.png'))
            self.entry[name]=study(d,'front.png',name+'Native')
        self.row=dict(revision='r',portrait=dict(revision='r',verdict='PASS',blockers=[],views={'front':self.entry}))
        self.lib=dict(front='front',state='haired')
        run(d/'prior.json',d/'target')

    def review(self,stage='reference'):
        check(self.d,self.row,{'front':'front.png'},{'front'},stage,[],self.lib)

    def test_fields(self):
        z,n,v=fields((12,12),self.config['anchors'])
        self.assertFalse(v[11,11])
        np.testing.assert_allclose(n[3,3],[-2**-.5,0,2**-.5])
        self.assertEqual(envelope([4,5,6],[5,7,5]),[1,2,-1])
        with self.assertRaises(ValueError):
            envelope([1,2,3],[1,2])
        with self.assertRaises(ValueError):
            fields((10,10),[[0,0,0],[1,1,0],[2,2,1]])

    def test_replay(self):
        self.review()
        Image.new('RGB',(12,12)).save(self.d/'target/normals.png')
        with self.assertRaisesRegex(ValueError,'Changed portrait'):
            self.review()

    def test_swapped_ear(self):
        with self.assertRaisesRegex(ValueError,'differs'):
            check_crop(self.d,self.d/'front.png',dict(image='right_ear.png',box=[6,0,3,5]))
        self.entry['left_ear']['image']='right_ear.png'
        with self.assertRaisesRegex(ValueError,'native'):
            self.review()

    def test_independent(self):
        for k in ['nose','mouth','left_ear','right_ear']:
            self.entry[k]=study(self.d,'front.png',k+'Render',True)
        p=self.row['portrait']
        p.update(blockout='front.png',sections='nose.png',surface='mouth.png',reference_configs=dict(front='prior.json'))
        self.entry.update(depth='profile',planes='cheek',normals='orbit',angles=[0,30,60],
                          bare_radii=[4,4,5],fitted_radii=[7,8,7],delta=[-1,0,1],hair_finding='checked')
        for k,r in [('likeness','nose.png'),('technical','mouth.png')]:
            p[k]=dict(revision='r',verdict='PASS',blockers=[],finding='reviewed',reviewer=k,report=r,images_only=True)
        self.review('grey')
        p['likeness']['reviewer']='technical'
        with self.assertRaisesRegex(ValueError,'Separate recognition'):
            self.review('grey')
        p['likeness']['reviewer']='independent'
        self.entry['delta'][2]=20
        with self.assertRaisesRegex(ValueError,'Stale projected'):
            self.review('grey')
