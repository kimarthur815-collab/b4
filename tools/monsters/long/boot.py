# boot.py out.png W H samples [x] : one small boot on the wet floor, and far behind it two lamps
import sys,math,numpy as np,bpy,time,mathutils
sys.path.insert(0,'/home/claude/film/tall'); from fig import fig
out,W,H,SP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=SP; s.cycles.use_denoising=True; s.cycles.device='CPU'; s.render.threads_mode='AUTO'; s.view_settings.view_transform='Standard'; s.cycles.max_bounces=6; s.cycles.sample_clamp_indirect=6
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.0025
def link(o): s.collection.objects.link(o); return o
class Mat:
    def __init__(m,n): m.m=bpy.data.materials.new(n); m.m.use_nodes=True; m.t=m.m.node_tree; m.p=m.t.nodes['Principled BSDF']; m.co=m.t.nodes.new('ShaderNodeTexCoord')
    def noise(m,sc,de=6,ro=.6,di=0): n=m.t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=de; n.inputs['Roughness'].default_value=ro; n.inputs['Distortion'].default_value=di; m.t.links.new(m.co.outputs['Object'],n.inputs['Vector']); return n.outputs[0]
    def ramp(m,x,a,b,va,vb): r=m.t.nodes.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs['From Min'].default_value=a; r.inputs['From Max'].default_value=b; r.inputs['To Min'].default_value=va; r.inputs['To Max'].default_value=vb; m.t.links.new(x,r.inputs['Value']); return r.outputs[0]
    def math(m,op,a,b):
        n=m.t.nodes.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: m.t.links.new(v,n.inputs[i])
        return n.outputs[0]
    def grey(m,x):
        if isinstance(x,(int,float)): m.p.inputs['Base Color'].default_value=(x,x,x,1); return
        c=m.t.nodes.new('ShaderNodeCombineColor'); [m.t.links.new(x,c.inputs[i]) for i in range(3)]; m.t.links.new(c.outputs[0],m.p.inputs['Base Color'])
    def rough(m,x): 
        if isinstance(x,(int,float)): m.p.inputs['Roughness'].default_value=x
        else: m.t.links.new(x,m.p.inputs['Roughness'])
    def bump(m,x,k,d): b=m.t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=k; b.inputs['Distance'].default_value=d; m.t.links.new(x,b.inputs['Height']); p=m.p.inputs['Normal']; 
def bumps(m,L):
    prev=None
    for x,k,d in L:
        b=m.t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=k; b.inputs['Distance'].default_value=d; m.t.links.new(x,b.inputs['Height'])
        if prev: m.t.links.new(prev,b.inputs['Normal'])
        prev=b.outputs[0]
    m.t.links.new(prev,m.p.inputs['Normal'])
def box(name,c,d,mat): bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=d; o.name=name; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat.m); return o
# the floor: concrete, worn; where the water stands it is a mirror
fl=Mat('floor'); big=fl.noise(1.3,4,.55,.4); fine=fl.noise(38,8,.7); grit=fl.noise(240,4,.7); wet=fl.ramp(big,.47,.60,0,1); fl.grey(fl.math('MULTIPLY',fl.ramp(fine,.25,.75,.10,.20),fl.ramp(wet,0,1,1,.55))); fl.rough(fl.ramp(wet,0,1,.42,.045)); k=fl.ramp(wet,.0,.8,1,.03); bumps(fl,[(fl.math('MULTIPLY',fine,k),.35,.010),(fl.math('MULTIPLY',grit,k),.30,.0022)])
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,0)); bpy.context.object.data.materials.append(fl.m)
wall=Mat('wall'); wall.grey(wall.ramp(wall.noise(5,7,.65),.3,.7,.22,.36)); wall.rough(.8); bumps(wall,[(wall.noise(30,7,.7),.3,.01)])
dark=Mat('dark'); dark.grey(.035); dark.rough(.55); band=Mat('band'); band.grey(.40); band.rough(.6)
# x: to the right, y: away from the eye
for x,y in ((-2.3,4.6),(2.9,6.4),(-3.1,10.2),(3.0,12)): box('pillar',(x,y,1.4),(.62,.62,2.8),wall); box('foot',(x,y,.45),(.632,.632,.9),band); [box('stripe',(x-.32+.0,y,z),(.02,.60,.10),dark) for z in (.15,.40,.65)]
box('ceiling',(0,8,2.82),(18,24,.1),dark); [box('beam',(0,y,2.62),(18,.4,.4),wall) for y in (3.4,8.2,13)]
box('back',(0,19,1.4),(18,.2,2.8),wall)
# the boot: the right one of hers, cut off above the shaft
g=fig('/home/claude/b4/m/d/girl.json','girl'); P=g['P']; I=g['I']; _k=[g['bones'].index('Right'+x) for x in ('Leg','Foot','ToeBase')]; _w=sum(np.where(np.isin(g['b'][:,q],_k),g['w'][:,q],0) for q in range(4)); keep=(P[I][:,:,1].max(1)<.20)&(_w[I].min(1)>.3); I=I[keep]
# one skin: points at the same place belong together
q=np.round(P*20000).astype(np.int64); _,inv=np.unique(q,axis=0,return_inverse=True); inv=inv.ravel(); first=np.zeros(inv.max()+1,int); first[inv]=np.arange(len(inv)); I=inv[I]; I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]; V=P[first]
# pieces that hang together: only the biggest one is the boot
par=np.arange(len(V))
def root(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
for a,b,c in I: ra,rb,rc=root(a),root(b),root(c); par[rb]=ra; par[root(rc)]=ra
R=np.array([root(a) for a in I[:,0]]); u,n=np.unique(R,return_counts=True); print('pieces',sorted(n)[::-1][:6]); I=I[R==u[n.argmax()]]; k=np.unique(I); m=np.full(len(V),-1); m[k]=np.arange(len(k)); V=V[k]; I=m[I]; print('boot',len(V),len(I),V.min(0).round(3),V.max(0).round(3))
FOOT=V[:,1].mean(); V=(V-V.mean(0))*1.08
me=bpy.data.meshes.new('boot'); me.from_pydata([(v[0],-v[2],v[1]) for v in V],[],I.tolist()); me.validate()
import bmesh
bm=bmesh.new(); bm.from_mesh(me); top=(.150-FOOT)*1.08+.020; r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,top-.020),plane_no=(0,0,1),clear_outer=True); rim=[e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]
def loops(E):
    E=set(E); L=[]
    while E:
        q=[E.pop()]; l=[q[0]]
        while q:
            e=q.pop()
            for v in e.verts:
                for f in v.link_edges:
                    if f in E: E.discard(f); q.append(f); l.append(f)
        L.append(l)
    return sorted(L,key=lambda l:-sum(e.calc_length() for e in l))
L=loops(rim); print('rims',[(len(l),round(sum(e.calc_length() for e in l),3)) for l in L]); rim=L[0]
own=set(f for e in rim for f in e.link_faces); gone=set(f for l in L[1:] for e in l for f in e.link_faces)-own
for _ in range(3): gone|=set(f for g_ in list(gone) for e in g_.edges for f in e.link_faces)-own
print('inside, taken out',len(gone)); keepv=set(v for e in rim for v in e.verts); bmesh.ops.delete(bm,geom=list(gone),context='FACES'); rim=[e for e in rim if e.is_valid]
# the rim: turned over once, a little thicker than the rest
for d,o in ((.0,.0024),(.0060,.0024),(.0066,.0)):
    x=bmesh.ops.extrude_edge_only(bm,edges=rim); vs=[v for v in x['geom'] if isinstance(v,bmesh.types.BMVert)]; rim=[e for e in x['geom'] if isinstance(e,bmesh.types.BMEdge)]; c=sum((v.co for v in vs),mathutils.Vector())/len(vs)
    for v in vs: q=(v.co-c); q.z=0; q.normalize(); v.co+=q*(o if d<.0066 else -.0024); v.co.z+= .0002 if d==0 else .0060 if d==.0060 else .0006
bm.to_mesh(me); bm.free(); bo=link(bpy.data.objects.new('boot',me)); me.shade_smooth()
sol=bo.modifiers.new('s','SOLIDIFY'); sol.thickness=.0035; sol.offset=-1; sub=bo.modifiers.new('u','SUBSURF'); sub.levels=2; sub.render_levels=2
ru=Mat('rubber'); d1=ru.noise(22,7,.65,.3); d2=ru.noise(6,4,.6); ru.grey(ru.math('MULTIPLY',ru.ramp(d1,.35,.62,.62,.40),ru.ramp(d2,.35,.6,1,.72))); ru.rough(ru.ramp(d1,.35,.65,.20,.46)); ru.p.inputs['Specular IOR Level'].default_value=.55; ru.p.inputs['Coat Weight'].default_value=.35; ru.p.inputs['Coat Roughness'].default_value=.12; bumps(ru,[(d1,.25,.0012),(ru.noise(90,4,.6),.15,.0006)]); me.materials.append(ru.m)
def lay(a,x=.0,y=.62):
    bo.rotation_mode='XYZ'; bo.location=(0,0,0); bo.rotation_euler=[math.radians(v) for v in a]; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); e=bo.evaluated_get(dg).to_mesh(); Z=np.array([(bo.matrix_world@v.co)[:] for v in e.vertices]); bo.location=(x-(Z[:,0].min()+Z[:,0].max())/2,y-(Z[:,1].min()+Z[:,1].max())/2,-Z[:,2].min()-.0015)
# two lamps, far off, and what they throw on the floor
LAMPS=[]; BEAMS=[]
def lampe(x,y,z,p):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.085,location=(x,y,z),segments=32,ring_count=16); o=bpy.context.object; em=bpy.data.materials.new('em'); em.use_nodes=True; em.node_tree.nodes.clear(); n=em.node_tree.nodes.new('ShaderNodeEmission'); n.inputs[1].default_value=60; ou=em.node_tree.nodes.new('ShaderNodeOutputMaterial'); em.node_tree.links.new(n.outputs[0],ou.inputs[0]); o.data.materials.append(em); LAMPS.append(o); o.visible_diffuse=False; o.visible_glossy=True
    l=bpy.data.lights.new('l','SPOT'); l.energy=p; l.spot_size=math.radians(58); l.spot_blend=.6; l.shadow_soft_size=.08; BEAMS.append(l); q=link(bpy.data.objects.new('l',l)); q.location=(x,y-.12,z); q.rotation_euler=(math.radians(90-4.5),0,math.radians(180)+0)
X=-1.15; Y=8.6; lampe(X-.66,Y,.66,520); lampe(X+.66,Y,.66,520); box('car',(X,Y+1.4,.72),(1.75,2.6,.72),dark); box('top',(X,Y+1.9,1.25),(1.45,1.5,.5),dark)
# a tube somewhere above us
l=bpy.data.lights.new('t','AREA'); l.shape='RECTANGLE'; l.size=1.2; l.size_y=.12; l.energy=1; TUBE=l; q=link(bpy.data.objects.new('t',l)); q.location=(-1.1,-.55,2.2); q.rotation_euler=(mathutils.Vector((-.02,.62,.05))-mathutils.Vector(q.location)).to_track_quat('-Z','Y').to_euler()
c=bpy.data.cameras.new('c'); co=link(bpy.data.objects.new('c',c)); s.camera=co; c.lens=52; c.sensor_width=36; c.dof.use_dof=True; c.dof.aperture_fstop=5.6; c.clip_end=60
import mathutils
def look(e,t,lens,f): eye=mathutils.Vector(e); at=mathutils.Vector(t); co.location=eye; co.rotation_euler=(at-eye).to_track_quat('-Z','Y').to_euler(); c.lens=lens; c.dof.focus_distance=(mathutils.Vector((0,.60,.05))-eye).length; c.dof.aperture_fstop=f
s.render.resolution_x,s.render.resolution_y=W,H; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='BW'; s.render.image_settings.color_depth='16'
A=[float(t) for t in sys.argv[5].split(',')]; lay(A[:3],A[3],A[4]); look((.20,-.20,.285),(-.005,.66,.146),A[5],5.6); Wb=w.node_tree.nodes['Background'].inputs[1]
for part in sys.argv[6].split(','):
    on=part=='far'; TUBE.energy=0 if on else 26; Wb.default_value=.0 if on else .004
    for o in LAMPS: o.hide_render=not on
    for l,e in zip(BEAMS,(520,520)): l.energy=e if on else 0
    s.render.filepath=out.replace('.png',f'_{part}.png'); t=time.time(); bpy.ops.render.render(write_still=True); print('time',part,round(time.time()-t),flush=True)
