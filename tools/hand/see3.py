# see3.py out.png pose.json cam:… : a quick look at the hand with the bar, by Blender
import bpy,json,sys,math,numpy as np,os
from mathutils import Vector,Matrix
def scene(meshes,cam,look,up,out,fov=50,size=(700,700),spp=24,lights=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=False; sc.render.resolution_x,sc.render.resolution_y=size; sc.view_settings.view_transform='Standard'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.6,.65,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    for name,V,F,col,rough in meshes:
        me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(int(x) for x in f) for f in F]); me.update(); 
        for p in me.polygons: p.use_smooth=True
        ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob); m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; me.materials.append(m)
    c=bpy.data.cameras.new('c'); c.angle=math.radians(fov); c.clip_start=.001; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); d=(Vector(look)-Vector(cam)).normalized(); r=d.cross(Vector(up)).normalized(); u=r.cross(d); M=Matrix((r,u,-d)).transposed().to_4x4(); M.translation=Vector(cam); co.matrix_world=M; sc.camera=co
    for p,e,s in (lights or [((.25,.1,.5),6,.15)]):
        l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=s; lo=bpy.data.objects.new('l',l); sc.collection.objects.link(lo); lo.location=p; lo.rotation_euler=(Vector(look)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=out; bpy.ops.render.render(write_still=True)
