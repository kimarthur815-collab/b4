# umbrella.py out.png W H samples : an umbrella from behind, light of a street in front of it
import sys,math,numpy as np,bpy,time,mathutils
out,W,H,SP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); V=mathutils.Vector
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=SP; s.cycles.use_denoising=True; s.render.film_transparent=True; s.view_settings.view_transform='Standard'; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=.10
def link(o): s.collection.objects.link(o); return o
R=.66; D=.25; N=8; U=18; K=22
def at(q,r): # q: angle, r: 0..1. the cloth hangs from one rib to the next: between them it is drawn in and lies flatter
    a=q*N/(2*math.pi); f=a-math.floor(a); m=math.sin(math.pi*f); rr=R*r*(1-.085*m*r**3)*(math.cos(math.pi/N)/math.cos((f-.5)*2*math.pi/N))**(.55*r); z=D*(1-r**2.05)-.030*m*r*(1-.3*r); return (rr*math.cos(q),rr*math.sin(q),z)
P=[];F=[]; nq=N*U
for i in range(K+1):
    for j in range(nq): P.append(at(j/nq*2*math.pi,i/K))
for i in range(K):
    for j in range(nq): a=i*nq+j; b=i*nq+(j+1)%nq; F.append((a,b,b+nq,a+nq))
me=bpy.data.meshes.new('cloth'); me.from_pydata(P,[],F); me.validate(); cl=link(bpy.data.objects.new('cloth',me)); me.shade_smooth()
m=bpy.data.materials.new('nylon'); m.use_nodes=True; t=m.node_tree; n=t.nodes; L=t.links; p=n['Principled BSDF']; p.inputs['Base Color'].default_value=(.035,.035,.035,1); p.inputs['Roughness'].default_value=.38; p.inputs['Specular IOR Level'].default_value=.6
co=n.new('ShaderNodeTexCoord'); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=95; no.inputs['Detail'].default_value=3; L.new(co.outputs['Object'],no.inputs['Vector']); rr=n.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value=.56; rr.inputs['From Max'].default_value=.70; L.new(no.outputs[0],rr.inputs['Value']); bu=n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.004; L.new(rr.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],p.inputs['Normal'])
tr=n.new('ShaderNodeBsdfTranslucent'); tr.inputs['Color'].default_value=(.20,.20,.20,1); mx=n.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.55; L.new(p.outputs[0],mx.inputs[1]); L.new(tr.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],n['Material Output'].inputs['Surface']); me.materials.append(m)
me2=bpy.data.materials.new('steel'); me2.use_nodes=True; q=me2.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value=(.05,.05,.05,1); q.inputs['Metallic'].default_value=1; q.inputs['Roughness'].default_value=.3
root=link(bpy.data.objects.new('root',None)); cl.parent=root
def rod(pts,r):
    c=bpy.data.curves.new('r','CURVE'); c.dimensions='3D'; c.bevel_depth=r; sp=c.splines.new('POLY'); sp.points.add(len(pts)-1); [setattr(sp.points[i],'co',(*v,1)) for i,v in enumerate(pts)]; c.materials.append(me2); o=link(bpy.data.objects.new('r',c)); o.parent=root; return o
for k in range(N): a=k/N*2*math.pi; rod([(x,y,z-.004) for x,y,z in (at(a,r) for r in np.linspace(0,1.02,16))],.0026)
rod([(0,0,D+.055),(0,0,D-.8)],.006)
# leaned back towards us, and over to the one on the left
root.rotation_euler=(math.radians(31),math.radians(-9),0); root.location=(0,0,2.0)
def area(loc,to,sx,sy,e): l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e; o=link(bpy.data.objects.new('a',l)); o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler()
area((3.2,5.0,2.2),(0,0,2),2.6,1.6,420); area((-3.6,4.6,3.2),(0,0,2),1.4,.8,200); area((-1.5,-2.5,4.6),(0,0,2.1),1.2,1.2,26)
c=bpy.data.cameras.new('c'); o=link(bpy.data.objects.new('c',c)); s.camera=o; c.lens=85; o.location=(0,-5.2,1.62); o.rotation_euler=(V((0,0,2.0))-o.location).to_track_quat('-Z','Y').to_euler()
s.render.resolution_x,s.render.resolution_y=W,H; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='16'; s.render.filepath=out; t0=time.time(); bpy.ops.render.render(write_still=True); print('time',round(time.time()-t0))
