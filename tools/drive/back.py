# what the mirror over the windscreen shows of the car itself: the seats, the frame of the rear window. seen from where the driver's eyes are behind the glass; where one looks out it is open.
# back.py outdir width samples ; same places as in cab.py: x to the right, y ahead, z up. writes back.webp: four rows, how much it covers, the light of the hall, the red from behind, nothing
import sys,math,os,numpy as np,cv2; sys.path.insert(0,'/opt/bpy/site-packages')
import bpy
from mathutils import Vector,Matrix
OUT,W,SP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); os.makedirs(OUT,exist_ok=True)
E=Vector((-.36,-.12,1.12)); C=Vector((.02,.395,1.246)); N=Vector((-.31158,-.94127,-.13011)).normalized(); X=Vector((.94934,-.31425,0)).normalized(); U=N.cross(X)
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=SP; s.cycles.use_denoising=True; s.cycles.max_bounces=4; s.view_settings.view_transform='Raw'; s.render.film_transparent=True
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
def link(o): s.collection.objects.link(o); return o
def mat(n,col,rough=.8,sheen=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; p=t.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough
    if sheen: p.inputs['Sheen Weight'].default_value=sheen
    n_=t.nodes.new('ShaderNodeTexNoise'); n_.inputs['Scale'].default_value=420; b=t.nodes.new('ShaderNodeBump'); b.inputs['Distance'].default_value=.0008; t.links.new(n_.outputs[0],b.inputs['Height']); t.links.new(b.outputs[0],p.inputs['Normal']); return m
def box(c,h,m,bev,rot=(0,0,0),seg=6):
    V=[(x*h[0],y*h[1],z*h[2]) for x in(-1,1) for y in(-1,1) for z in(-1,1)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; me=bpy.data.meshes.new('b'); me.from_pydata(V,[],F); [setattr(p,'use_smooth',True) for p in me.polygons]; me.materials.append(m); o=link(bpy.data.objects.new('b',me)); o.location=c; o.rotation_euler=rot; k=o.modifiers.new('b','BEVEL'); k.width=min(bev,min(h)*.98); k.segments=seg; return o
def tube(P,r,m):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=5; q=c.splines.new('NURBS'); q.points.add(len(P)-1); q.use_endpoint_u=True; q.order_u=3
    for i,p in enumerate(P): q.points[i].co=(*p,1)
    c.materials.append(m); return link(bpy.data.objects.new('t',c))
seat=mat('seat',(.075,.072,.068),.9,.4); soft=mat('soft',(.21,.20,.185),.95,.2); trim=mat('trim',(.10,.097,.092),.6); dark=mat('dark',(.02,.02,.02),.8)
# the bench at the back, its two rests for the head, the shelf behind it
box((0,-1.33,.80),(.64,.075,.215),seat,.05,(math.radians(-14),0,0)); [box((q*.335,-1.315,.80),(.27,.085,.19),seat,.05,(math.radians(-14),0,0)) for q in(-1,1)]; [box((q*.36,-1.42,1.045),(.115,.040,.055),seat,.035,(math.radians(-14),0,0)) for q in(-1,1)]; box((0,-1.78,.925),(.66,.36,.012),dark,.008)
# the seats in front: only their upper corners come into the picture
[box((q*.37,-.62,.86),(.235,.060,.235),seat,.05,(math.radians(-12),0,0)) for q in(-1,1)]; box((-.37,-.665,1.175),(.115,.042,.062),seat,.035,(math.radians(-12),0,0)); box((.40,-.665,1.150),(.115,.042,.062),seat,.035,(math.radians(-12),0,0)); [tube([(x+d,-.655,1.04),(x+d,-.665,1.14)],.006,trim) for x in(-.37,.40) for d in(-.05,.05)]
# the frame of the rear window, the pillars, the roof with its small lamp
for q in(-1,1): tube([(q*.545,-1.72,1.330),(q*.600,-1.95,1.235),(q*.680,-2.30,.965),(q*.700,-2.36,.925)],.050,trim); box((q*.700,-1.62,1.09),(.030,.34,.22),trim,.028,(0,math.radians(-13*q),math.radians(4*q))); tube([(q*.600,.10,1.350),(q*.612,-.8,1.352),(q*.600,-1.72,1.325)],.030,soft)
tube([(-.545,-1.72,1.335),(0,-1.745,1.352),(.545,-1.72,1.335)],.028,trim); tube([(-.70,-2.36,.925),(0,-2.42,.930),(.70,-2.36,.925)],.022,trim)
V=[];F=[]; NX,NY=20,20
for j in range(NY+1):
    for i in range(NX+1): x=-.62+1.24*i/NX; y=.29-2.03*j/NY; V.append((x,y,1.338+.045*max(0,1-(x/.62)**2)**.5*min(1,(j/NY)*5,(1-j/NY)*6)**.6))
for j in range(NY):
    for i in range(NX): a=j*(NX+1)+i; F.append((a,a+1,a+NX+2,a+NX+1))
me=bpy.data.meshes.new('roof'); me.from_pydata(V,[],F); [setattr(p,'use_smooth',True) for p in me.polygons]; me.materials.append(soft); link(bpy.data.objects.new('roof',me)); box((0,-.35,1.374),(.055,.040,.010),mat('lamp',(.55,.54,.50),.4),.008)
# through the glass of the mirror
eye=E-2*(E-C).dot(N)*N; h=(C-eye).dot(N); foot=eye+N*h; d=C-foot; c=bpy.data.cameras.new('c'); right=N.cross(U).normalized(); c.sensor_fit='HORIZONTAL'; c.sensor_width=24.8; c.lens=h*100; c.shift_x=d.dot(right)/.248; c.shift_y=d.dot(U)/.248; c.clip_start=h+.005; o=link(bpy.data.objects.new('c',c)); R=Matrix((right,U,-N)).transposed(); o.matrix_world=Matrix.Translation(eye)@R.to_4x4(); s.camera=o; s.render.resolution_x=W; s.render.resolution_y=W//4; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGBA'
def area(at,to,size,power): l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=size; l.energy=power; o=link(bpy.data.objects.new('a',l)); o.location=at; o.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler(); return o
rows=[]
for n,L in(('amb',lambda:area((0,2.6,1.25),(0,-1.4,1.0),(1.3,.35),18)),('red',lambda:area((0,-3.6,.75),(0,-1.5,1.15),(1.5,.3),40))):
    l=L(); s.render.filepath=f'{OUT}/{n}.exr'; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(l); i=bpy.data.images.load(s.render.filepath); i.colorspace_settings.name='Non-Color'; a=np.empty(W*(W//4)*4,np.float32); i.pixels.foreach_get(a); a=a.reshape(W//4,W,4)[::-1]
    if n=='amb': rows.append(np.clip(a[...,3],0,1))
    g=np.maximum(a[...,:3],0)@np.array([.30,.59,.11],np.float32); m=float(np.percentile(g[a[...,3]>.5],99.5)); print(n,round(m,5)); rows.append(np.cbrt(np.clip(g/m,0,1)))
rows.append(np.zeros_like(rows[0])); im=(np.vstack(rows)*255+.5).astype(np.uint8); cv2.imwrite(f'{OUT}/back.webp',im,[cv2.IMWRITE_WEBP_QUALITY,84]); print(im.shape,os.path.getsize(f'{OUT}/back.webp'))
