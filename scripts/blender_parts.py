"""Blender-native building blocks. Coordinates use the active scene's units."""
import bpy
import numpy as np


def patch(name, positions, wrap=False):
    """Create an ordered quad grid, optionally closing each row into a loop."""
    v = np.asarray(positions,dtype=np.float32)
    if v.ndim!=3 or v.shape[-1]!=3 or min(v.shape[:2])<2 or not np.isfinite(v).all():
        raise ValueError('Invalid patch')
    h,w = v.shape[:2]
    q = np.arange((h-1)*w).reshape(h-1,w)
    r = np.roll(q,-1,axis=1)
    if not wrap:
        q,r = q[:,:-1],r[:,:-1]
    faces = np.stack((q,r,r+w,q+w),axis=-1).reshape(-1,4).astype(np.int32)
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(w*h)
    mesh.vertices.foreach_set('co',v.ravel())
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set('vertex_index',faces.ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set('loop_start',np.arange(len(faces),dtype=np.int32)*4)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    mesh.update(calc_edges=True)
    ob = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(ob)
    return ob


def correction(ob, name, positions, strength=1):
    p = np.asarray(positions,dtype=np.float32)
    if p.size!=3*len(ob.data.vertices) or not np.isfinite(p).all():
        raise ValueError('Correction changes topology or contains invalid values')
    if ob.data.shape_keys is None:
        ob.shape_key_add(name='Basis')
    k = ob.shape_key_add(name=name,from_mix=False)
    k.data.foreach_set('co',p.ravel())
    k.value = strength
    return k


def masked_relax(ob, mask, factor=.22, iterations=2, name='Soft transition'):
    ids = np.flatnonzero(mask).tolist()
    if not ids or ids[-1]>=len(ob.data.vertices):
        raise ValueError('Missing or invalid mask')
    region = ob.vertex_groups.new(name=name)
    region.add(ids,1,'REPLACE')
    mod = ob.modifiers.new(name,'SMOOTH')
    mod.vertex_group,mod.factor,mod.iterations = region.name,factor,iterations
    return mod


def path(name, centres, radius, thickness=0):
    """Editable guide/lip, piping, braid strand or strap centreline with variable radius."""
    c = bpy.data.curves.new(name,'CURVE')
    c.dimensions='3D'
    c.resolution_u=12
    c.bevel_depth=thickness
    s=c.splines.new('BEZIER')
    if len(centres)!=len(radius) or len(centres)<2:
        raise ValueError('Supply a radius per knot')
    s.bezier_points.add(len(centres)-1)
    for p,v,r in zip(s.bezier_points,centres,radius):
        p.co,p.radius=v,r
        p.handle_left_type=p.handle_right_type='AUTO'
    ob=bpy.data.objects.new(name,c)
    bpy.context.collection.objects.link(ob)
    return ob


def garment(ob, target, clearance, thickness, bevel):
    if min(clearance,thickness,bevel)<=0 or bevel*2>=thickness:
        raise ValueError('Check clearance and edge radius against garment thickness')
    fit=ob.modifiers.new('Fit inner surface','SHRINKWRAP')
    fit.target,fit.offset,fit.wrap_mode=target,clearance,'ABOVE_SURFACE'
    wall=ob.modifiers.new('Outward thickness','SOLIDIFY')
    wall.thickness,wall.offset=thickness,1
    rim=ob.modifiers.new('Turn edge','BEVEL')
    rim.width,rim.segments=bevel,3
    return fit,wall,rim
