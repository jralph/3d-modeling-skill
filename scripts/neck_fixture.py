"""Exercise a two-mesh interface on one real Blender armature, including GLB round trip.

blender -b --factory-startup --python-exit-code 1 -P scripts/neck_fixture.py -- OUTPUT
This synthetic fixture checks the tools. It cannot approve a character.
"""
from pathlib import Path
import sys,json,math
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from blender_parts import patch
from neck import compare

COUNT = 40
targets = [(.046*math.cos(2*math.pi*i/COUNT),.041*math.sin(2*math.pi*i/COUNT),0) for i in range(COUNT)]
motions = dict(bind=(0,0,0),left=(0,42,0),right=(0,-42,0),flexion=(24,0,0),
               extension=(-20,0,0),compression=(0,0,-.007))


def pair():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.ops.object.armature_add(enter_editmode=True)
    rig=bpy.context.object
    rig.name='Shared skeleton'
    root=rig.data.edit_bones[0]
    root.name='Spine'
    root.head,root.tail=(0,0,-.10),(0,0,-.023)
    top=rig.data.edit_bones.new('Neck')
    top.head,top.tail,top.parent=root.tail,(0,0,.09),root
    bpy.ops.object.mode_set(mode='OBJECT')
    for name,sign in [('head',1),('body',-1)]:
        rings=[]
        for k in range(9):
            z=.009*k*sign
            taper=1+max(0,k-3)**2*(.023 if sign==1 else .044)
            rings.append([(taper*x,taper*y,z) for x,y,_ in targets])
        ob=patch(name,rings[::sign],True)
        groups=[ob.vertex_groups.new(name=b) for b in ('Spine','Neck')]
        for v in ob.data.vertices:
            weight=max(0,min(1,(v.co.z+.072)/.048))
            for group,w in zip(groups,[1-weight,weight]):
                if w:
                    group.add([v.index],w,'REPLACE')
        ob.parent=rig
        ob.modifiers.new('Shared skeleton','ARMATURE').object=rig


def capture():
    bpy.context.view_layer.update()
    scene=bpy.context.scene
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    joint=rig.pose.bones['Neck']
    meshes={o.name:o for o in scene.objects if o.type=='MESH' and o.name in {'head','body'}}
    bind={}
    for name,ob in meshes.items():
        v=np.array([tuple(ob.matrix_world @ x.co) for x in ob.data.vertices])
        dist=np.linalg.norm(np.asarray(targets)[:,None,:]-v[None,:,:],axis=2)
        if np.max(dist.min(1))>1e-6:
            raise ValueError('Bind coordinates changed on import')
        bind[name]=dist.argmin(1).tolist()
    result={}
    for key,(bend,turn,slide) in motions.items():
        joint.rotation_mode='XYZ'
        joint.rotation_euler=(math.radians(bend),math.radians(turn),0)
        joint.location=(0,slide,0)
        bpy.context.view_layer.update()
        graph=bpy.context.evaluated_depsgraph_get()
        parts={}
        for name,ob in meshes.items():
            ev=ob.evaluated_get(graph)
            mat=ev.matrix_world
            nmat=mat.to_3x3().inverted().transposed()
            points=[ev.data.vertices[i] for i in bind[name]]
            bones=['Spine','Neck']
            weights=[]
            for idx in bind[name]:
                w={ob.vertex_groups[g.group].name:g.weight for g in ob.data.vertices[idx].groups}
                weights.append([w.get(b,0.) for b in bones])
            parts[name]=dict(ids=list(range(COUNT)),bones=bones,weights=weights,
                 xyz_mm=[list(1000*(mat @ v.co)) for v in points],
                 normals=[list((nmat @ v.normal).normalized()) for v in points])
        result[key]=parts
    return result


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    pair()
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'interface.blend'))
    bpy.ops.export_scene.gltf(filepath=str(out/'interface.glb'),export_format='GLB',
                              export_animations=False,export_yup=True)
    src=capture()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(out/'interface.glb'))
    got=capture()
    summary={}
    for k in motions:
        metrics=[compare(record[k]['head'],record[k]['body']) for record in [src,got]]
        metrics.append(compare(src[k]['head'],got[k]['head']))
        summary[k]=dict(source=metrics[0],reimport=metrics[1],roundtrip=metrics[2])
        if k!='bind' and got[k]['body']['xyz_mm']==got['bind']['body']['xyz_mm']:
            raise ValueError('No motion for '+k)
    (out/'captured.json').write_text(json.dumps(dict(source=src,reimport=got)))
    got['left']['head']['xyz_mm'][13][0]+=.2
    try:
        compare(got['left']['head'],got['left']['body'])
    except ValueError as ex:
        summary['deliberate_gap_rejected']=str(ex)
    else:
        raise ValueError('Failed to catch displacement')
    (out/'results.json').write_text(json.dumps(summary,indent=2))


if __name__=='__main__':
    run(Path(sys.argv[-1]).resolve())
