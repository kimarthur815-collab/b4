# view.py out.png mode : cycles pictures of the raw model
import bpy,sys,math,numpy as np,cv2,time
from mathutils import Vector
def scene(npz='raw.npz',col='dl/col.png',nor='dl/nor.png',orm='dl/orm.png'):
    bpy.ops.wm.read_factory_settings(use_empty=True); d=np.load(npz); V,T,U=d['V'],d['T'],d['UL']; m=bpy.data.meshes.new('b'); m.vertices.add(len(V)); m.vertices.foreach_set('co',V.ravel()); m.loops.add(T.size); m.loops.foreach_set('vertex_index',T.ravel()); m.polygons.add(len(T)); m.polygons.foreach_set('loop_start',np.arange(0,T.size,3)); u=m.uv_layers.new(name='u'); u.data.foreach_set('uv',U.ravel()); m.update(calc_edges=True); m.polygons.foreach_set('use_smooth',np.ones(len(T),bool)); o=bpy.data.objects.new('b',m); bpy.context.collection.objects.link(o)
    M=bpy.data.materials.new('m'); M.use_nodes=True; N=M.node_tree; b=N.nodes['Principled BSDF']; L=N.links
    def im(p,data): i=N.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load('/home/claude/bride/'+p); i.image.colorspace_settings.name='Non-Color' if data else 'sRGB'; return i
    L.new(im(col,0).outputs[0],b.inputs['Base Color'])
    if orm: s=N.nodes.new('ShaderNodeSeparateColor'); L.new(im(orm,1).outputs[0],s.inputs[0]); L.new(s.outputs[1],b.inputs['Roughness'])
    if nor: q=N.nodes.new('ShaderNodeNormalMap'); q.uv_map='u'; L.new(im(nor,1).outputs[0],q.inputs['Color']); L.new(q.outputs[0],b.inputs['Normal'])
    m.materials.append(M); return o
def light(): 
    W=bpy.data.worlds.new('w'); bpy.context.scene.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.42,.43,.45,1); W.node_tree.nodes['Background'].inputs[1].default_value=.7
def area(p,t,s,e,c=(1,.96,.9)): l=bpy.data.lights.new('a','AREA'); l.size=s; l.energy=e; l.color=c; o=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def cam(p,t,lens,w,h):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=24; c.clip_start=.01; o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); s=bpy.context.scene; s.camera=o; s.render.resolution_x=w; s.render.resolution_y=h
def shot(out,spp=24):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.view_settings.view_transform='Standard'; s.render.filepath=out; s.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); return cv2.imread(out)
if __name__=='__main__':
    t=time.time(); scene(); light(); F=[]
    f=np.array([math.cos(math.radians(float(sys.argv[2]))),math.sin(math.radians(float(sys.argv[2])))])
    area((f[0]*1.6-f[1]*1.2,f[1]*1.6+f[0]*1.2,1.7),(0,0,.6),1.2,22); area((f[0]*1.2+f[1]*1.8,f[1]*1.2-f[0]*1.8,1.0),(0,0,.6),1.5,7,(.9,.95,1)); area((-f[0]*1.8,-f[1]*1.8,1.8),(0,0,.7),1.0,16)
    for a in (0,90,180): q=math.radians(a+float(sys.argv[2])); cam((math.cos(q)*3.2,math.sin(q)*3.2,.56),(0,0,.5),70,520,760); F.append(shot('/tmp/v.png'))
    cv2.imwrite(sys.argv[1],np.hstack(F)); print(round(time.time()-t,1),'s')
