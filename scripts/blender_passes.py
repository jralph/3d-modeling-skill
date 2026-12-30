"""Render neutral diagnostic passes in a disposable Blender process. Does not save the scene."""
import bpy
import sys
from pathlib import Path


def capture(out, size):
    s=bpy.context.scene
    layer=bpy.context.view_layer
    if not s.camera or s.camera.data.type!='ORTHO' or size<128:
        raise ValueError('Frame the subject with an orthographic camera and choose at least 128 px')
    out.mkdir(exist_ok=False,parents=True)
    s.render.engine='CYCLES'
    s.cycles.samples=3
    s.cycles.max_bounces=0
    s.cycles.use_denoising=False
    s.render.resolution_percentage=100
    factor=size/max(s.render.resolution_x,s.render.resolution_y)
    s.render.resolution_x=round(s.render.resolution_x*factor)
    s.render.resolution_y=round(s.render.resolution_y*factor)
    s.render.film_transparent=True
    s.render.use_compositing=True
    s.view_settings.view_transform='Standard'
    s.view_settings.look='None'
    s.view_settings.exposure=0
    s.view_settings.gamma=1
    mat=bpy.data.materials.new('Audit override')
    mat.use_nodes=True
    layer.material_override=mat
    tree=mat.node_tree
    tree.nodes.clear()
    def node(name):
        return tree.nodes.new('ShaderNode'+name)
    def connect(pin,v):
        if hasattr(v,'node'):
            tree.links.new(v,pin)
        else:
            pin.default_value=v
    def op(mode,x,y,vector=False):
        n=node('VectorMath' if vector else 'Math')
        n.operation=mode
        connect(n.inputs[0],x)
        connect(n.inputs[1],y)
        return n.outputs[1 if mode=='DOT_PRODUCT' else 0]
    def view(normal):
        n=node('VectorTransform')
        n.vector_type='NORMAL'
        n.convert_from='WORLD'
        n.convert_to='CAMERA'
        connect(n.inputs[0],normal)
        return n.outputs[0]
    geometry=node('NewGeometry')
    shading=view(geometry.outputs['Normal'])
    true=view(geometry.outputs['True Normal'])
    def lambert(n,v):
        d=op('MAXIMUM',op('DOT_PRODUCT',n,v,True),0)
        return op('ADD',.095,op('MULTIPLY',d,.86))
    outputs=[]
    def aov(name,pin):
        layer.aovs.add().name=name
        n=node('OutputAOV')
        n.aov_name=name
        connect(n.inputs[0],pin)
        outputs.append(name)
    for k,n in [('geometric_normals',true),('shading_normals',shading)]:
        aov(k,op('ADD',op('MULTIPLY',n,(.5,.5,-.5),True),(.5,.5,.5),True))
    aov('flat',lambert(true,(-.55,.62,-.55)))
    aov('curvature',geometry.outputs['Pointiness'])
    ao=node('AmbientOcclusion')
    ao.samples=6
    ao.inputs['Distance'].default_value=s.camera.data.ortho_scale*.12
    aov('ao',ao.outputs['AO'])
    wire=node('Wireframe')
    wire.use_pixel_size=True
    wire.inputs[0].default_value=.42
    aov('wireframe',op('SUBTRACT',1.,wire.outputs[0]))
    aov('silhouette',op('ADD',0.,1.))
    for name,light,colour in [
        ('red',(-.65,.54,-.52),(1,.065,.05)),('green',(.06,.9,-.43),(.08,1,.2)),
        ('blue',(.75,.31,-.58),(.085,.21,1)),('light_left',(-.91,.22,-.34),(1,1,1)),
        ('light_right',(.91,.22,-.34),(1,1,1))]:
        aov(name,op('MULTIPLY',lambert(shading,light),colour,True))
    z=node('CameraData').outputs['View Z Depth']
    mapping=node('MapRange')
    connect(mapping.inputs[0],z)
    from mathutils import Vector
    inv=s.camera.matrix_world.inverted()
    bounds=[-(inv @ (ob.matrix_world @ Vector(pt))).z for ob in s.objects
            if ob.type=='MESH' and not ob.hide_render for pt in ob.bound_box]
    mapping.inputs[1].default_value=max(bounds)
    mapping.inputs[2].default_value=min(bounds)
    aov('depth_preview',mapping.outputs[0])
    emit=node('Emission')
    connect(emit.inputs[0],lambert(shading,(-.55,.62,-.55)))
    connect(node('OutputMaterial').inputs[0],emit.outputs[0])
    layer.use_pass_z=True
    layer.use_pass_normal=True
    s.use_nodes=True
    ct=s.node_tree
    ct.nodes.clear()
    src=ct.nodes.new('CompositorNodeRLayers')
    src.layer=layer.name
    png=ct.nodes.new('CompositorNodeOutputFile')
    png.base_path=str(out.resolve())
    png.file_slots.clear()
    png.format.file_format='PNG'
    png.format.color_mode='RGB'
    png.format.color_depth='8'
    for name in outputs+['Image']:
        png.file_slots.new(name)
        png.file_slots[-1].path=name+'-'
        ct.links.new(src.outputs[name],png.inputs[-1])
    dst=ct.nodes.new('CompositorNodeComposite')
    ct.links.new(src.outputs['Image'],dst.inputs[0])
    s.render.image_settings.file_format='OPEN_EXR_MULTILAYER'
    s.render.image_settings.color_depth='32'
    s.render.image_settings.exr_codec='ZIP'
    s.render.filepath=str((out/'linear.exr').resolve())
    bpy.ops.render.render(write_still=True)
    for name in outputs+['Image']:
        path,=out.glob(name+'-*.png')
        path.rename(out/({'Image':'shaded','depth_preview':'depth'}.get(name,name)+'.png'))


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    capture(Path(args[0]),int(args[1]))
