# the stage for the old films: Blender as a library. our space (x ahead, y up, z right) -> its own (x, -z, y)
import bpy,bmesh,numpy as np,math,os,sys,time
from man import *
def bx(P): P=np.asarray(P,float); return np.stack([P[...,0],-P[...,2],P[...,1]],-1)
def fresh(w=640,h=480,spp=48,clamp=6):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.sample_clamp_indirect=clamp; c.max_bounces=6; c.diffuse_bounces=4; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=12; c.caustics_reflective=False; c.caustics_refractive=False; s.render.use_persistent_data=True
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='BW'; s.render.image_settings.color_depth='16'; s.view_settings.view_transform='Standard'; s.view_settings.look='None'; s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1); s.render.threads_mode='FIXED'; s.render.threads=2; return s
def link(o): bpy.context.scene.collection.objects.link(o); return o
# ---------- stuff things are made of
class Mat:
    def __init__(s,name,color=.5,rough=.5,metal=0,spec=.5,coat=0,sheen=0,trans=0,alpha=None):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.p=s.t.nodes['Principled BSDF']; s.L=s.t.links.new; I=s.p.inputs; I['Base Color'].default_value=(*((color,)*3 if np.isscalar(color) else color),1); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal; I['Specular IOR Level'].default_value=spec; I['Coat Weight'].default_value=coat; I['Sheen Weight'].default_value=sheen; I['Transmission Weight'].default_value=trans; s.c=None
    def node(s,k,**o):
        n=s.t.nodes.new(k)
        for a,v in o.items(): setattr(n,a,v)
        return n
    def coord(s,kind='Object'):
        if s.c is None: s.c=s.node('ShaderNodeTexCoord')
        return s.c.outputs[kind]
    def noise(s,scale=5,detail=4,rough=.5,dist=0,stretch=None,kind='Object'):
        n=s.node('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough; n.inputs['Distortion'].default_value=dist; v=s.coord(kind)
        if stretch: m=s.node('ShaderNodeMapping'); m.inputs['Scale'].default_value=stretch; s.L(v,m.inputs[0]); v=m.outputs[0]
        s.L(v,n.inputs['Vector']); return n.outputs[0]
    def ramp(s,f,a,b,ca=0.,cb=1.):
        n=s.node('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'; s.L(f,n.inputs[0]); 
        for i,v in enumerate((a,b,ca,cb)): n.inputs[i+1].default_value=v
        return n.outputs[0]
    def math(s,op,a,b=None):
        n=s.node('ShaderNodeMath',operation=op); 
        for i,v in enumerate((a,b)):
            if v is None: continue
            if hasattr(v,'node'): s.L(v,n.inputs[i])
            else: n.inputs[i].default_value=v
        return n.outputs[0]
    def grey(s,f): s.L(f,s.p.inputs['Base Color']); return s
    def rough(s,f): s.L(f,s.p.inputs['Roughness']); return s
    def bump(s,f,k=.2,d=.01):
        n=s.node('ShaderNodeBump'); n.inputs['Strength'].default_value=k; n.inputs['Distance'].default_value=d; s.L(f,n.inputs['Height']); old=s.p.inputs['Normal'].links; 
        if old: s.L(old[0].from_socket,n.inputs['Normal'])
        s.L(n.outputs[0],s.p.inputs['Normal']); return s
    def image(s,path,raw=False,uv='UVMap'):
        n=s.node('ShaderNodeTexImage'); n.image=bpy.data.images.load(path,check_existing=True); n.image.colorspace_settings.name='Non-Color' if raw else 'sRGB'; s.L(s.coord('UV'),n.inputs[0]); return n
    def glow(s,k,c=(1,1,1),light=False): s.m.cycles.emission_sampling='AUTO' if light else 'NONE'; s.p.inputs['Emission Color'].default_value=(*c,1); s.p.inputs['Emission Strength'].default_value=k; return s
def tiles(m,size=(.15,.15),gap=.006,plane='xz',light=.62,dark=.12,wear=.12):
    """tiles laid in squares. plane: which two directions they run along"""
    x=m.node('ShaderNodeSeparateXYZ'); m.L(m.coord(),x.inputs[0]); O={'x':x.outputs[0],'y':x.outputs[1],'z':x.outputs[2]}; e=[]; ids=[]
    for a,s in zip(plane,size): f=m.math('DIVIDE',O[a],s); fr=m.math('FRACT',f); d=m.math('ABSOLUTE',m.math('SUBTRACT',fr,.5)); e.append(m.math('MULTIPLY',m.math('SUBTRACT',.5,d),s)); ids.append(m.math('FLOOR',f))
    edge=m.math('MINIMUM',*e); h=m.ramp(edge,gap*.4,gap*1.6); w=m.node('ShaderNodeTexWhiteNoise'); c=m.node('ShaderNodeCombineXYZ'); m.L(ids[0],c.inputs[0]); m.L(ids[1],c.inputs[1]); m.L(c.outputs[0],w.inputs[0]); each=m.math('MULTIPLY',m.math('SUBTRACT',w.outputs[0],.5),wear); dirt=m.ramp(m.noise(2.2,6,.6),.35,.75,1.,.72); col=m.math('MULTIPLY',m.math('ADD',m.math('ADD',m.math('MULTIPLY',h,light-dark),dark),each),dirt); m.grey(col); m.rough(m.math('ADD',m.ramp(h,0,1,.8,.12),m.math('MULTIPLY',m.noise(9,3),.16))); m.bump(h,.6,.003); return m
# ---------- things
def mesh(name,V,F,mat=None,uv=None,smooth=True,sub=0,conv=True):
    me=bpy.data.meshes.new(name); V=bx(V) if conv else np.asarray(V,float); F=[tuple(dict.fromkeys(int(i) for i in f)) for f in F]; me.from_pydata([tuple(v) for v in V],[],F); 
    if uv is not None:
        T,FT,src=uv; L=me.uv_layers.new(name='UVMap'); L.data.foreach_set('uv',np.concatenate([T[[int(FT[i][k]) for k in first(F[i],src[i])]] for i in range(len(F))]).astype(np.float32).ravel())
    me.update(); o=link(bpy.data.objects.new(name,me)); 
    if smooth: me.shade_smooth()
    if mat: me.materials.append(mat.m if isinstance(mat,Mat) else mat)
    if sub: d=o.modifiers.new('s','SUBSURF'); d.levels=d.render_levels=sub
    return o
def first(f,src):
    src=[int(a) for a in src]; return [src.index(j) for j in f]
def box(name,lo,hi,mat,bevel=0,seg=2,rot=None,at=None):
    lo=np.array(lo,float); hi=np.array(hi,float); V=np.array([[x,y,z] for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])]); 
    o=mesh(name,V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat,smooth=bevel>0); fixn(o)
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=seg; b.limit_method='NONE'; b.harden_normals=False
    if rot is not None: o.rotation_euler=rot
    if at is not None: o.location=bx(at)
    return o
def fixn(o): b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free(); return o
def lathe(name,prof,mat,n=48,axis='y',at=(0,0,0),smooth=True):
    """prof: [(radius, height)...] turned around"""
    P=np.array(prof,float); a=np.arange(n)/n*2*np.pi; V=np.concatenate([np.c_[r*np.cos(a),np.full(n,h),r*np.sin(a)] for r,h in P]); 
    if axis=='x': V=V[:,[1,0,2]]
    if axis=='z': V=V[:,[0,2,1]]
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(P)-1) for j in range(n)]; return fixn(mesh(name,V+np.array(at),F,mat,smooth=smooth))
def tube(name,pts,r,mat,n=10):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; s=c.splines.new('POLY'); P=bx(pts); s.points.add(len(P)-1); s.points.foreach_set('co',np.c_[P,np.ones(len(P))].astype(np.float32).ravel()); c.bevel_depth=r; c.bevel_resolution=n//4; o=link(bpy.data.objects.new(name,c)); c.materials.append(mat.m); return o
def words(t,size,mat,at,rot=(math.pi/2,0,0),font='/home/claude/box/fonts/bhs.ttf',deep=.004,align='CENTER'):
    c=bpy.data.curves.new(t,'FONT'); c.body=t; c.font=bpy.data.fonts.load(font,check_existing=True); c.size=size; c.extrude=deep; c.align_x=align; c.align_y='CENTER'; o=link(bpy.data.objects.new(t,c)); o.location=bx(at); o.rotation_euler=rot; c.materials.append(mat.m); return o
def lamp(kind,at,power,size=.1,to=None,color=1.,spot=None,blend=.3,shape=None):
    l=bpy.data.lights.new('l',kind); l.energy=power; 
    if kind=='AREA': l.size=size; 
    if kind=='AREA' and shape: l.shape='RECTANGLE'; l.size,l.size_y=shape
    if kind in('POINT','SPOT'): l.shadow_soft_size=size
    if kind=='SPOT': l.spot_size=spot or 1; l.spot_blend=blend
    o=link(bpy.data.objects.new('l',l)); o.location=bx(at); 
    if to is not None: aim(o,to)
    return o
def aim(o,to):
    from mathutils import Vector; d=Vector(bx(to))-o.location; o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
def eye(at,to,mm=35,f=None,focus=None):
    s=bpy.context.scene; c=s.camera
    if c is None: d=bpy.data.cameras.new('c'); c=link(bpy.data.objects.new('c',d)); s.camera=c; d.sensor_width=32; d.clip_start=.02
    c.location=bx(at); aim(c,to); c.data.lens=mm
    if f: c.data.dof.use_dof=True; c.data.dof.aperture_fstop=f; c.data.dof.focus_distance=focus if focus else float(np.linalg.norm(np.array(at)-np.array(to)))
    return c
# ---------- people
class Actor:
    def __init__(s,man,mats,sub=1,skip={}):
        s.man=man; s.o={}
        for n,q in man.parts.items():
            if n not in mats: continue
            F=q['F']; FT=q['FT']; k=skip.get(n)
            if k is not None: keep=~k[F].any(1); F=F[keep]; FT=FT[keep]
            s.o[n]=mesh(n,q['V'],F,mats[n],uv=(q['T'],FT,F),sub=sub if n=='body' else 0); s.co=None
    def pose(s,R,h,move=None,hook=None):
        X=s.man.fk(R,h); s.R=R; s.X=X
        for n,o in s.o.items():
            P=s.man.skin_(R,X,n); 
            if hook: P=hook(n,P)
            if move is not None: P=P@move[0].T+move[1]
            o.data.vertices.foreach_set('co',bx(P).astype(np.float32).ravel()); o.data.update()
        if move is not None: s.X=X@move[0].T+move[1]
def shot(path,f=None):
    s=bpy.context.scene; s.render.filepath=path; t=time.time(); bpy.ops.render.render(write_still=True); return time.time()-t
