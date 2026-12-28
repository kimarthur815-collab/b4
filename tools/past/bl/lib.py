# the places in the six stories, built and drawn with Blender. x: to the right, y: away from the eye, z: up. metres
import bpy, math, sys, os, time, random, numpy as np
from mathutils import Vector, Matrix
HERE='/home/claude/cut/bl/'; TEX=HERE+'tex/'; OUT=os.environ.get('PAST_OUT',HERE+'out/'); os.makedirs(OUT,exist_ok=True); N=math.pi/2
def fresh(w=1408,h=640,spp=48,clamp=5):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.04; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.sample_clamp_indirect=clamp; c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=8; c.caustics_reflective=False; c.caustics_refractive=False; s.render.use_persistent_data=True; s.render.use_simplify=True; c.texture_limit_render='1024'
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='16'; s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; sky((0,0,0),0); s.render.threads_mode='FIXED'; s.render.threads=2; M.clear(); return s
def sky(c,k): b=bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=k
def link(o): bpy.context.scene.collection.objects.link(o); return o
def lin(h): h=h.lstrip('#'); return tuple(((v/12.92) if v<.04045 else ((v+.055)/1.055)**2.4) for v in (int(h[i:i+2],16)/255 for i in (0,2,4)))
M={}
class Mat:
    def __init__(s,name,color='#888888',rough=.6,metal=0,spec=.5,coat=0,sheen=0):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.p=s.t.nodes['Principled BSDF']; s.L=s.t.links.new; I=s.p.inputs; s.c=lin(color) if isinstance(color,str) else tuple(color) if hasattr(color,'__len__') else (color,)*3; I['Base Color'].default_value=(*s.c,1); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal; I['Specular IOR Level'].default_value=spec; I['Coat Weight'].default_value=coat; I['Sheen Weight'].default_value=sheen; s.co=None
    def node(s,k,**o):
        n=s.t.nodes.new(k); [setattr(n,a,v) for a,v in o.items()]; return n
    def coord(s,kind='Object'):
        if s.co is None: s.co=s.node('ShaderNodeTexCoord')
        return s.co.outputs[kind]
    def world(s):
        g=s.node('ShaderNodeNewGeometry'); return g.outputs['Position']
    def noise(s,scale=5,detail=4,rough=.5,dist=0,stretch=None,at=None):
        n=s.node('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough; n.inputs['Distortion'].default_value=dist; v=at or s.world()
        if stretch: q=s.node('ShaderNodeMapping'); q.inputs['Scale'].default_value=stretch; s.L(v,q.inputs[0]); v=q.outputs[0]
        s.L(v,n.inputs['Vector']); return n.outputs[0]
    def ramp(s,f,a,b,ca=0.,cb=1.):
        n=s.node('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'; s.L(f,n.inputs[0]); [setattr(n.inputs[i+1],'default_value',v) for i,v in enumerate((a,b,ca,cb))]; return n.outputs[0]
    def math(s,op,a,b=None):
        n=s.node('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b)):
            if v is None: continue
            if hasattr(v,'node'): s.L(v,n.inputs[i])
            else: n.inputs[i].default_value=v
        return n.outputs[0]
    def mix(s,f,a,b,how='MIX'):
        n=s.node('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=how
        for i,v in ((0,f),(6,a),(7,b)):
            if hasattr(v,'node'): s.L(v,n.inputs[i])
            else: n.inputs[i].default_value=v if i==0 else (*(lin(v) if isinstance(v,str) else v),1)
        return n.outputs[2]
    def color(s,f): s.L(f,s.p.inputs['Base Color']); return s
    def times(s,f): # the plain colour, more or less of it
        s.L(s.mix(1.,s.c,f,'MULTIPLY'),s.p.inputs['Base Color']); return s
    def rough(s,f): s.L(f,s.p.inputs['Roughness']); return s
    def bump(s,f,k=.2,d=.01):
        n=s.node('ShaderNodeBump'); n.inputs['Strength'].default_value=k; n.inputs['Distance'].default_value=d; s.L(f,n.inputs['Height']); old=s.p.inputs['Normal'].links
        if old: s.L(old[0].from_socket,n.inputs['Normal'])
        s.L(n.outputs[0],s.p.inputs['Normal']); return s
    def picture(s,path,scale=None,plane='xy',raw=False,crop=None): # scale: metres that one picture covers; without it the uv of the thing itself
        n=s.node('ShaderNodeTexImage'); n.image=bpy.data.images.load(path,check_existing=True); n.image.colorspace_settings.name='Non-Color' if raw else 'sRGB'
        if scale is None: v=s.coord('UV')
        else:
            x=s.node('ShaderNodeSeparateXYZ'); s.L(s.world(),x.inputs[0]); c=s.node('ShaderNodeCombineXYZ'); [s.L(s.math('DIVIDE',x.outputs['xyz'.index(a)],scale),c.inputs[i]) for i,a in enumerate(plane)]; v=c.outputs[0]
        s.L(v,n.inputs[0]); return n.outputs[0]
    def glow(s,k,c=None): I=s.p.inputs; I['Emission Color'].default_value=(*(lin(c) if isinstance(c,str) else c or s.c),1); I['Emission Strength'].default_value=k; return s
def mat(name,*a,**k):
    if name not in M: M[name]=Mat(name,*a,**k)
    return M[name]
def mesh(name,V,F,m=None,uv=None,smooth=True,no=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F])
    if uv is not None: L=me.uv_layers.new(name='UVMap'); L.data.foreach_set('uv',np.asarray(uv)[np.asarray(F).ravel()].astype(np.float32).ravel())
    me.update(); o=link(bpy.data.objects.new(name,me))
    if smooth: me.shade_smooth()
    if no is not None: me.normals_split_custom_set_from_vertices([tuple(map(float,v)) for v in no])
    if m: me.materials.append(m.m)
    return o
def box(lo,hi,m,bev=0,rot=None,at=(0,0,0)):
    lo,hi=np.array(lo,float),np.array(hi,float); V=[[x,y,z] for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])]; o=mesh('box',V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,smooth=False)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; b.limit_method='NONE'
    if rot is not None: o.rotation_euler=rot
    o.location=at; return o
def rod(a,b,r,m,n=16,cap=True):
    a,b=Vector(a),Vector(b); d=b-a; bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=d.length,location=(a+b)/2,end_fill_type='NGON' if cap else 'NOTHING'); o=bpy.context.object; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); o.data.shade_smooth(); o.data.materials.append(m.m); return o
def ball(c,r,m,squash=(1,1,1),seg=32): bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r,location=c); o=bpy.context.object; o.scale=squash; o.data.shade_smooth(); o.data.materials.append(m.m); return o
def lathe(prof,m,n=48,at=(0,0,0),rot=(0,0,0)): # (radius, height)… turned round the upright
    P=np.array(prof,float); a=np.arange(n)/n*2*np.pi; V=np.concatenate([np.c_[r*np.cos(a),r*np.sin(a),np.full(n,h)] for r,h in P]); F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(P)-1) for j in range(n)]; o=mesh('lathe',V,F,m); o.location=at; o.rotation_euler=rot; return o
def wire(pts,r,m,close=False):
    c=bpy.data.curves.new('w','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=3; s=c.splines.new('POLY'); s.points.add(len(pts)-1); [setattr(s.points[i],'co',(*map(float,p),1)) for i,p in enumerate(pts)]; s.use_cyclic_u=close; o=link(bpy.data.objects.new('w',c)); c.materials.append(m.m); return o
def sag(a,b,k,n=14): a,b=np.array(a,float),np.array(b,float); return [a*(1-t)+b*t-np.array([0,0,4*k*t*(1-t)]) for t in np.linspace(0,1,n)]
SANS='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; HAN='/home/claude/film/src/gaegu.ttf'
def words(t,size,m,at,rot=(N,0,0),font=SANS,deep=.002,align='CENTER'):
    c=bpy.data.curves.new(t,'FONT'); c.body=t; c.font=bpy.data.fonts.load(font,check_existing=True); c.size=size; c.extrude=deep; c.align_x=align; c.align_y='CENTER'; o=link(bpy.data.objects.new(t,c)); o.location=at; o.rotation_euler=rot; c.materials.append(m.m); return o
GROUP={}
def lamp(kind,at,power,color=(1,1,1),size=.1,to=None,spot=1.,blend=.5,shape=None,group='base'):
    l=bpy.data.lights.new('l',kind); l.energy=power; l.color=lin(color) if isinstance(color,str) else color
    if kind=='AREA': l.size=size;
    if kind=='AREA' and shape: l.shape='RECTANGLE'; l.size,l.size_y=shape
    if kind in ('POINT','SPOT'): l.shadow_soft_size=size
    if kind=='SPOT': l.spot_size=spot; l.spot_blend=blend
    o=link(bpy.data.objects.new('l',l)); o.location=at
    if to is not None: aim(o,to)
    GROUP.setdefault(group,[]).append((o,power)); return o
def aim(o,to): d=Vector(to)-o.location; o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
def eye(at,to=None,fov=38.6,roll=0): # fov: upright. without a place to look at: level, straight ahead
    s=bpy.context.scene; c=s.camera
    if c is None: d=bpy.data.cameras.new('c'); c=link(bpy.data.objects.new('c',d)); s.camera=c; d.clip_start=.01; d.sensor_fit='VERTICAL'
    c.data.angle=math.radians(fov); c.location=at; aim(c,to or (at[0],at[1]+10,at[2])); c.rotation_euler.rotate_axis('Z',roll) if roll else None; return c
def shot(name,on=None,spp=None):
    s=bpy.context.scene
    for g,L in GROUP.items():
        for o,p in L: o.hide_render=on is not None and g not in on
    if spp: s.cycles.samples=spp
    s.render.filepath=OUT+name+'.exr'; t=time.time(); bpy.ops.render.render(write_still=True); print(name,round(time.time()-t,1),'s',flush=True)
# ---------- cars, as they stand in the game
def car(name,at,yaw,paint='#8d9091',rough=.32,dirt=.35,lights=0,parent=None):
    z=np.load(HERE+name+'.npz'); P=z['P']; V=np.c_[P[:,0],-P[:,2],P[:,1]]; no=np.c_[z['N'][:,0],-z['N'][:,2],z['N'][:,1]]; I=z['I']; k=z['k'][I[:,0]]; uv=z['uv'].copy(); uv[:,1]=1-uv[:,1]; e=link(bpy.data.objects.new(name,None)); e.location=at; e.rotation_euler=(0,0,yaw); L=[]
    pm=Mat('paint_'+name,paint,rough,coat=.6); pm.times(pm.ramp(pm.noise(2.4,6,.6),.3,.75,1-dirt,1.)); pm.rough(pm.ramp(pm.noise(5,5,.6),.3,.75,rough*.7,min(1,rough*1.7)))
    tx=Mat('tex_'+name,'#808080',.55); tx.color(tx.picture(TEX+'ob_4.webp')); gl=Mat('glass_'+name,'#050607',.06,spec=.7); dk=Mat('dark_'+name,'#0b0b0c',.6); gr=Mat('grey_'+name,'#5c5e60',.45,metal=.3)
    for q,m in ((5,pm),(0,None),(2,gl),(3,gr),(7,gr)):
        for l in sorted(set(z['l'][I[:,0]][k==q])):
            f=I[(k==q)&(z['l'][I[:,0]]==l)]; mm=m or (tx if l==4 else dk)
            if not len(f): continue
            u,inv=np.unique(f,return_inverse=True); o=mesh(name+str(q),V[u],inv.reshape(-1,3)[:,::1],mm,uv[u],no=no[u]); o.parent=e; L.append(o)
    e['parts']=len(L); return e,L
# ---------- what lies on the floor afterwards
def turn_(L):
    R=Matrix.Identity(3)
    for a,d in L: R=Matrix.Rotation(math.radians(d),3,a)@R
    return R
def boot(at,rot=(0,0,0),paint='#f0ae08',scale=1.):
    z=np.load(HERE+'boot.npz'); m=mat('rubber',paint,.30,coat=.35); m.times(m.ramp(m.noise(22,7,.65,.3,at=m.coord()),.35,.62,1.,.72)); o=mesh('boot',z['V']*scale,z['F'],m)
    if isinstance(rot[0],tuple): R=Matrix.Identity(3); R=turn_(rot); o.rotation_euler=R.to_euler() # one turn after the other
    else: o.rotation_euler=rot
    bpy.context.view_layer.update(); W=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); o.location=(at[0]-(W[:,0].min()+W[:,0].max())/2,at[1]-(W[:,1].min()+W[:,1].max())/2,at[2]-W[:,2].min()-.001); return o
def umbrella(at,rot,cloth='#e6ddcc',R=.52,held=False): # held: at is where the hand is. otherwise it lies on the floor there
    e=link(bpy.data.objects.new('umbrella',None)); D=.21; n=8; U=14; K=16
    def P_(q,r): a=q*n/(2*math.pi); f=a-math.floor(a); m=math.sin(math.pi*f); rr=R*r*(1-.085*m*r**3)*(math.cos(math.pi/n)/math.cos((f-.5)*2*math.pi/n))**(.55*r); return (rr*math.cos(q),rr*math.sin(q),D*(1-r**2.05)-.026*m*r*(1-.3*r))
    V=[P_(j/(n*U)*2*math.pi,i/K) for i in range(K+1) for j in range(n*U)]; F=[(i*n*U+j,i*n*U+(j+1)%(n*U),(i+1)*n*U+(j+1)%(n*U),(i+1)*n*U+j) for i in range(K) for j in range(n*U)]; m=mat('cloth'+cloth,cloth,.35); 
    if not m.t.nodes.get('thin'): t=m.node('ShaderNodeBsdfTranslucent',name='thin'); t.inputs[0].default_value=(*m.c,1); x=m.node('ShaderNodeMixShader'); x.inputs[0].default_value=.5; m.L(m.p.outputs[0],x.inputs[1]); m.L(t.outputs[0],x.inputs[2]); m.L(x.outputs[0],m.t.nodes['Material Output'].inputs['Surface'])
    L=[mesh('cloth',V,F,m)]; st=mat('steel','#9a9a9a',.25,metal=1); wd=mat('grip','#2b1a12',.4)
    for k in range(n): a=k/n*2*math.pi; L.append(wire([(x,y,z-.004) for x,y,z in (P_(a,r) for r in np.linspace(0,1.02,14))],.0024,st)); L.append(wire([(0,0,D-.30),tuple(np.array(P_(a,.52))-[0,0,.006])],.0018,st))
    L.append(rod((0,0,D+.05),(0,0,D-.60),.005,st)); L.append(wire([(0,0,D-.60),(0,0,D-.70),(.012,0,D-.735),(.036,0,D-.748),(.060,0,D-.735),(.070,0,D-.705)],.011,wd))
    for o in L: o.parent=e
    e.rotation_euler=rot; bpy.context.view_layer.update()
    if held: q=e.matrix_world.to_3x3()@Vector((0,0,D-.63)); e.location=Vector(at)-q; return e
    lo=min((o.matrix_world@v.co).z for o in L if o.type=='MESH' for v in o.data.vertices); e.location=(at[0],at[1],at[2]-lo); return e
def skid(pts,w=.17,k=.85): # what the wheels left: black, thinner in the middle of it, fading in where it began
    P=np.array([[*p,0] for p in pts],float); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; s=np.c_[-t[:,1],t[:,0],t[:,2]]; V=np.concatenate([P+s*w/2,P-s*w/2]); V[:,2]=.0025; n=len(P); m=Mat('skid','#050505',.55); u=np.concatenate([np.c_[np.linspace(0,1,n),np.zeros(n)],np.c_[np.linspace(0,1,n),np.ones(n)]]); o=mesh('skid',V,[(i,i+1,n+i+1,n+i) for i in range(n-1)],m,uv=u,smooth=False); x=m.node('ShaderNodeSeparateXYZ'); m.L(m.coord('UV'),x.inputs[0]); a=m.math('MULTIPLY',m.ramp(x.outputs[0],0,.35),m.ramp(m.noise(26,6,.7,stretch=(1,1,1)),.30,.62,.35,1)); e=m.math('ABSOLUTE',m.math('SUBTRACT',x.outputs[1],.5)); a=m.math('MULTIPLY',a,m.ramp(e,.36,.5,1.,0.)); a=m.math('MULTIPLY',a,k); m.L(a,m.p.inputs['Alpha']); return o
