import json
import math
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import detail
import neck


def study(d, anchor, prefix, grey=False):
    record=dict(anchor=detail.sha(d/anchor),revision='r',verdict='PASS',blockers=[],
                registration='landmarks',finding='matched')
    def make(label):
        path = d/(prefix+str(label)+'.png')
        Image.new('RGB',(2048,128),tuple((sum(map(ord,prefix))%241,label*19,len(prefix)*9))).save(path)
        return dict(image=path.name,sha256=detail.sha(path),native_px=[2048,128],resampled=False)
    if grey:
        record.update(origin='camera',shots={str(z):dict(make(z),focus='rim',revision='r',
                      span_mm=64/z) for z in [1,2,4,8]})
    else:
        record.update(make(0),origin='generated',generator='synthetic fixture',prompt='test')
    return record


def sample():
    return dict(ids=list(range(16)),bones=['neck','spine'],
        xyz_mm=[[48*math.cos(i*math.pi/8),49*math.sin(i*math.pi/8),0] for i in range(16)],
        normals=[[math.cos(i*math.pi/8),math.sin(i*math.pi/8),0] for i in range(16)],
        tangents=[[0,0,1,1] for _ in range(16)],weights=[[.8,.2] for _ in range(16)],
        uv=[[i/16,.44] for i in range(16)])


class Detail(unittest.TestCase):
    def setUp(self):
        folder=TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root=d=Path(folder.name)
        Image.new('RGB',(18,42)).save(d/'anchor.png')

    def test_native(self):
        d=self.root
        item=study(d,'anchor.png','feature')
        for bad in (dict(resampled=True),dict(native_px=[3000,1024]),dict(origin='crop'),
                    dict(anchor='other'),dict(revision='wrong')):
            with self.assertRaises(ValueError):
                detail.feature(d,d/'anchor.png',dict(item,**bad),[],'r',True)
        with self.assertRaisesRegex(ValueError,'4096'):
            detail.library(d,dict(generations={'full-front':item}),{'full-front':item['image']},[],True,True)
        seen=[]
        detail.feature(d,d/'anchor.png',item,seen,'r',True)
        with self.assertRaisesRegex(ValueError,'Repeated'):
            detail.feature(d,d/'anchor.png',item,seen,'r',True)

    def test_camera(self):
        d=self.root
        item=study(d,'anchor.png','rim',True)
        detail.feature(d,d/'anchor.png',item,[],'r',False)
        item['shots']['8']['span_mm']=32
        with self.assertRaisesRegex(ValueError,'camera'):
            detail.feature(d,d/'anchor.png',item,[],'r',False)
        del item['shots']['4']
        with self.assertRaisesRegex(ValueError,'zoom'):
            detail.feature(d,d/'anchor.png',item,[],'r',False)

    def test_interface(self):
        head=sample()
        self.assertEqual(neck.compare(head,sample(),True)['xyz_mm'],0)
        for attr in ['ids','weights','normals','xyz_mm','tangents','uv','bones']:
            body=sample()
            if attr in ['ids','bones']:
                body[attr].reverse()
            else:
                body[attr][2][0]+=.02
            with self.assertRaises(ValueError):
                neck.compare(head,body,True)
        broken=sample()
        broken['xyz_mm'][2][1]=float('nan')
        with self.assertRaises(ValueError):
            neck.compare(head,broken)
        del head['uv']
        neck.compare(head,sample())

    def test_motion(self):
        poses={k:dict(head=sample(),body=sample()) for k in neck.POSES}
        for i,name in enumerate(sorted(neck.POSES-{'bind'})):
            for part in poses[name].values():
                for point in part['xyz_mm']:
                    point[2]+=i+1
        records=dict(source=poses,reimport=deepcopy(poses))
        report=dict(revision='r',interface='neck.v1',stage='grey',levels=dict(master=records),
                    verdict='PASS',blockers=[])
        result=neck.verify(report,'grey','r',['master'])
        self.assertEqual(len(result),12)
        with self.assertRaisesRegex(ValueError,'Stale'):
            neck.verify(report,'textured','r',['master'])
        with self.assertRaisesRegex(ValueError,'LOD'):
            neck.verify(report,'grey','r',['master','too-early'])
        records['reimport']['left']['body']['xyz_mm'][4][1]+=.1
        with self.assertRaisesRegex(ValueError,'xyz_mm'):
            neck.verify(report,'grey','r',['master'])
        del records['reimport']['left']
        with self.assertRaisesRegex(ValueError,'pose coverage'):
            neck.verify(report,'grey','r',['master'])
