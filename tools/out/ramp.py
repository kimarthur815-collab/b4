# the way up to the street behind the shutter, at first light: ramp.py out.exr W H fov pitch samples
import sys,math,bpy,numpy as np,time
from mathutils import Vector,Matrix,Euler
out,W,H,FOV,PITCH,SP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),int(sys.argv[6]); T='/home/claude/work/out3/t/'; rg=np.random.default_rng(3)
XL,XR,TOP=-2.05,1.20,3.2; hy=lambda y:float(np.interp(y,[-5,1.3,3.3,14.3,16.8,99],[0,0,.17,2.04,2.2525,2.2525])); G=2.2525
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=SP; s.cycles.use_denoising=True; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.02; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=12; s.cycles.sample_clamp_indirect=5; s.view_settings.view_transform='Raw'
def link(o): s.collection.objects.link(o); return o
def mat(n,col=None,img=None,rough=.8,rimg=None,bump=None,bd=.004,metal=0,emit=None,trans=0,spec=.5,mul=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; p=t.nodes['Principled BSDF']; L=t.links.new; p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; p.inputs['Specular IOR Level'].default_value=spec
    def tx(f,raw): i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(T+f+'.png'); i.interpolation='Cubic'; i.extension='EXTEND'; i.image.colorspace_settings.name='Non-Color' if raw else 'sRGB'; return i.outputs['Color']
    if col: p.inputs['Base Color'].default_value=(*col,1)
    if img: L(tx(img,False),p.inputs['Base Color'])
    if rimg: L(tx(rimg,True),p.inputs['Roughness'])
    if bump: b=t.nodes.new('ShaderNodeBump'); b.inputs['Distance'].default_value=bd; b.inputs['Strength'].default_value=1; L(tx(bump,True),b.inputs['Height']); L(b.outputs[0],p.inputs['Normal'])
    if emit: p.inputs['Emission Color'].default_value=(*emit[:3],1); p.inputs['Emission Strength'].default_value=emit[3]
    if trans: p.inputs['Transmission Weight'].default_value=trans
    return m
def mesh(n,V,F,m,uv=None,smooth=False):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(map(float,v)) for v in V],[],F); me.update()
    if uv: l=me.uv_layers.new(); k=0; [l.data.__getitem__(i).__setattr__('uv',tuple(uv[v])) for i,v in ((lp.index,lp.vertex_index) for lp in me.loops)]
    if smooth:
        for p in me.polygons: p.use_smooth=True
    me.materials.append(m); return link(bpy.data.objects.new(n,me))
def box(a,b,m,bev=0,rot=None,at=None):
    a,b=np.minimum(a,b),np.maximum(a,b); c=(a+b)/2; h=(b-a)/2; V=[c*0+h*np.array([x,y,z]) for x in(-1,1) for y in(-1,1) for z in(-1,1)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; o=mesh('b',V,F,m); o.location=tuple(c if at is None else at)
    if rot: o.rotation_euler=rot
    if bev: k=o.modifiers.new('b','BEVEL'); k.width=bev; k.segments=2
    return o
def tube(P,r,m,res=6,cyc=False):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; c.use_fill_caps=True; q=c.splines.new('POLY'); q.points.add(len(P)-1)
    for i,p in enumerate(P): q.points[i].co=(*map(float,p),1)
    q.use_cyclic_u=cyc; c.materials.append(m); return link(bpy.data.objects.new('t',c))
def cyl(a,b,r,m,r2=None,n=24):
    a,b=Vector(a),Vector(b); d=(b-a); q=d.to_track_quat('Z','Y'); r2=r if r2 is None else r2; V=[]; F=[]
    for k in range(n): t=k/n*2*math.pi; V+= [a+q@Vector((math.cos(t)*r,math.sin(t)*r,0)),b+q@Vector((math.cos(t)*r2,math.sin(t)*r2,0))]
    F=[(2*k,2*((k+1)%n),2*((k+1)%n)+1,2*k+1) for k in range(n)]+[tuple(2*k for k in range(n))[::-1],tuple(2*k+1 for k in range(n))]; o=mesh('c',V,F,m,smooth=False)
    for p in o.data.polygons[:n]: p.use_smooth=True
    return o
# ---- the ramp
Y=np.concatenate([np.linspace(-.2,1.3,4),np.linspace(1.5,3.3,6),np.linspace(3.8,14.3,12),np.linspace(14.6,18.8,8)]); V=[];U=[];F=[]
def sm(y): return sum(hy(y+d) for d in(-.25,-.12,0,.12,.25))/5
for y in Y:
    for x in(XL,XR): V.append((x,y,sm(y))); U.append(((x-XL)/3.25,1-(y+.2)/19.))
for k in range(len(Y)-1): F.append((2*k,2*k+1,2*k+3,2*k+2))
mesh('ramp',V,F,mat('ramp',img='ramp',rimg='ramp_r',bump='ramp_h',bd=.022),U)
steel=mat('steel',(.30,.31,.32),rough=.42,metal=.9); rust=mat('rust',(.10,.065,.045),rough=.75,metal=.3); conc=mat('conc',(.27,.265,.25),rough=.9); dark=mat('dark',(.012,.012,.013),rough=.9)
# ---- the walls beside it, their caps, the kerbs
for n,x,q in(('wl',XL,-1),('wr',XR,1)):
    V=[(x,-.1,0),(x,18.9,0),(x,18.9,3.4),(x,-.1,3.4)]; V=[(a,b,c-.0 if c<1 else TOP) for a,b,c in V]; UV=[(0,0),(1,0),(1,TOP/3.4),(0,TOP/3.4)]; mesh(n,V,[(0,1,2,3) if q>0 else (0,3,2,1)],mat(n,img=n,rough=.88,bump=n+'_h',bd=.016),UV)
    box((x-.04*q,-.1,TOP-.01),(x+.30*q,17.6,TOP+.085),conc,.014); box((x+.02*q,17.55,G-.3),(x+.28*q,17.6,TOP+.05),conc,.01)
    km=mat('k'+n,img='kerb',rough=.6); V=[];U=[];F=[]; prof=[(0,-.02,0),(0,.115,.33),(.03,.145,.45),(.155,.145,.9),(.155,.145,1)]
    for y in np.arange(.72,17.2,.25):
        for a,b,c in prof: V.append((x-(.155-a)*q,y,hy(y)+b)); U.append(((y+.1)/19,c))
    N=len(prof); R=len(V)//N; [F.append((r*N+k,r*N+k+1,(r+1)*N+k+1,(r+1)*N+k)) for r in range(R-1) for k in range(N-1)]; F.append(tuple(range(N))); mesh('kerb',V,F,km,U)
# ---- the drain before the shutter
box((XL,.42,-.30),(XR,.78,.004),dark); [box((x,.44,-.022),(x+.007,.76,.010),steel) for x in np.arange(XL+.01,XR,.034)]; [box((XL,y,-.03),(XR,y+.022,.012),steel) for y in(.42,.758)]; [cyl((XL,y,-.004),(XR,y,-.004),.004,steel,n=8) for y in(.52,.60,.68)]
# ---- a rail on the left, a lamp on the right
pipe=mat('pipe',(.46,.47,.48),rough=.28,metal=1.); yy=np.linspace(1.6,16.9,40); tube([(XL-.01,1.50,.80),(XL+.045,1.51,.83)]+[(XL+.075,y,sm(y)+.86) for y in yy],.0205,pipe)
for y in np.arange(1.9,16.9,1.5): tube([(XL-.01,y,sm(y)+.80),(XL+.05,y,sm(y)+.80),(XL+.075,y,sm(y)+.84)],.0075,pipe,3); cyl((XL-.002,y,sm(y)+.80),(XL+.006,y,sm(y)+.80),.028,pipe,n=16)
glow=mat('glow',(1,.9,.7),emit=(1.,.62,.27,14)); hull=mat('hull',(.05,.052,.055),rough=.5,metal=.5)
for y in(4.6,11.4): z=hy(y)+1.95; box((XR-.075,y-.12,z-.065),(XR,y+.12,z+.065),hull,.012); box((XR-.095,y-.10,z-.047),(XR-.070,y+.10,z+.047),glow,.02)
for y in(1.0,2.6,8.,9.7): cyl((XR+.001,y,1.05+hy(y)),(XR-.012,y,1.05+hy(y)),.045,mat('refl',(.55,.20,.02),rough=.25),n=20)
tube([(XR-.02,y,TOP-.34+.012*math.sin(y*2.1)) for y in np.linspace(-.1,17.4,60)],.011,mat('duct',(.33,.33,.32),rough=.6)); [box((XR-.036,y-.012,TOP-.36),(XR,y+.012,TOP-.32),steel) for y in np.arange(.4,17.4,.9)]
# ---- up there: the barrier, the mirror, the pole with its wires, a lamp that is still on
yel=mat('yel',(.62,.30,.02),rough=.45); wht=mat('wht',(.70,.70,.68),rough=.5); red=mat('red',(.45,.03,.02),rough=.45); org=mat('org',(.62,.16,.015),rough=.42); blk=mat('blk',(.016,.016,.017),rough=.55)
box((1.55,18.3,G),(1.89,18.62,G+1.02),yel,.02); A=Vector((1.72,18.26,G+.86)); D=Vector((-.13,0,1)).normalized()
for k in range(8): cyl(A+D*(.40*k),A+D*(.40*k+.40),.034,red if k%2 else wht,n=16)
cyl((-2.42,19.6,G),(-2.42,19.6,G+2.75),.038,org); q=Vector((.55,-.60,-.16)).normalized(); c=Vector((-2.42,19.6,G+2.62))+q*.07; cyl(c,c+q*.03,.42,org,.42,48); cyl(c+q*.03,c+q*.034,.385,mat('mir',(.9,.9,.9),rough=.03,metal=1.),.385,48)
pole=mat('pole',(.36,.355,.34),rough=.85); PX=[(4.4,27.),(-31.,30.),(38.,24.)]
for x,y in PX: cyl((x,y,G),(x+.05,y,G+12.6),.17,pole,.115); box((x-.95,y-.05,G+11.7),(x+.95,y+.05,G+11.8),steel); box((x-.8,y-.05,G+10.9),(x+.8,y+.05,G+11.),steel); [cyl((x+o,y,G+11.8),(x+o,y,G+12.02),.05,wht,.03,10) for o in(-.85,.0,.85)]; [box((x-.17,y-.17,G+z),(x+.17,y+.17,G+z+.04),steel) for z in(8.6,7.4,6.6)]
x,y=PX[0]; [cyl((x+o,y-.32,G+9.0),(x+o,y-.32,G+9.95),.215,mat('trafo',(.30,.32,.33),rough=.5,metal=.2),.215,20) for o in(-.33,.33)]; box((x-.6,y-.36,G+8.9),(x+.6,y+.1,G+9.0),steel); box((x-.16,y-.33,G+5.2),(x+.16,y-.12,G+5.9),pole,.01)
def wire(a,b,sag,r=.011,n=40): t=np.linspace(0,1,n); tube([(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u-sag*4*u*(1-u)) for u in t],r,blk,2)
for p in PX[1:]:
    for o in(-.85,0,.85): wire((x+o,y,G+12.03),(p[0]+o,p[1],G+12.03),.62,.010)
    for o in(-.7,.7): wire((x+o,y,G+11.0),(p[0]+o,p[1],G+11.0),.75,.012)
    for k,z in enumerate((8.62,7.95,7.42,7.30,6.95,6.62)): wire((x+.1*(k%2),y-.17,G+z),(p[0],p[1]-.17,G+z+rg.uniform(-.2,.1)),.55+.14*k+rg.uniform(0,.2),rg.choice([.013,.019,.027]))
for (a,b,z) in((-4.5,31.05,10.4),(-9.6,31.05,7.4),(8.5,33.0,9.6),(5.,33.0,6.4),(-2.2,31.05,7.6)): wire((x,y,G+rg.uniform(6.6,8.7)),(a,b,G+z),rg.uniform(.35,.8),.009)
for k in range(3): r=.24+.03*k; c=Vector((x+.05,y-.28,G+6.15-.06*k)); tube([c+Vector((r*math.cos(t),.02*k,r*1.1*math.sin(t))) for t in np.linspace(0,2*math.pi,30)[:-1]],.012,blk,2,True)
lamp=mat('lamp',(1,1,1),emit=(1.,.80,.55,60)); cyl((3.5,20.6,G),(3.5,20.6,G+5.6),.075,steel,.05); tube([(3.5,20.6,G+5.55),(3.3,20.7,G+5.86),(2.7,20.9,G+5.98)],.03,steel); box((2.15,20.78,G+5.94),(2.85,21.06,G+6.02),steel,.02); box((2.22,20.81,G+5.925),(2.78,21.03,G+5.94),lamp)
# ---- across the street
frame=mat('frame',(.66,.67,.67),rough=.45); glass=mat('glass',(.035,.045,.05),rough=.06,spec=.9); lit=mat('lit',(.8,.6,.35),emit=(1.,.60,.26,1.7)); drape=mat('drape',(.42,.40,.36),rough=.9); ac=mat('ac',(.55,.55,.53),rough=.6)
def house(x0,y0,w,d,h,tex,seed,cols):
    r=np.random.default_rng(seed); m=mat(tex,img=tex,rough=.9); z0=G; mesh(tex,[(x0,y0,z0),(x0+w,y0,z0),(x0+w,y0,z0+h),(x0,y0,z0+h)],[(0,1,2,3)],m,[(0,0),(1,0),(1,1),(0,1)]); box((x0,y0+.02,z0),(x0+w,y0+d,z0+h-.05),conc); mesh(tex+'s',[(x0+w,y0,z0),(x0+w,y0+d,z0),(x0+w,y0+d,z0+h),(x0+w,y0,z0+h)],[(0,1,2,3)],m,[(0,0),(d/w,0),(d/w,1),(0,1)]); mesh(tex+'t',[(x0,y0,z0),(x0,y0+d,z0),(x0,y0+d,z0+h),(x0,y0,z0+h)],[(3,2,1,0)],m,[(0,0),(d/w,0),(d/w,1),(0,1)])
    box((x0-.12,y0-.14,z0+h-.12),(x0+w+.12,y0+.22,z0+h+.06),conc,.02)
    for f in range(4):
        for c,ww,hh,z in cols:
            z=z0+f*2.85+z; x=x0+c; box((x-ww/2-.06,y0-.05,z-.06),(x+ww/2+.06,y0+.01,z+hh+.06),frame,.008); on=r.random()<.10; k=r.random(); box((x-ww/2,y0-.056,z),(x+ww/2,y0-.050,z+hh),lit if on else glass); 
            box((x-.02,y0-.075,z),(x+.02,y0-.052,z+hh),frame); box((x-ww/2-.10,y0-.13,z-.11),(x+ww/2+.10,y0+.01,z-.06),conc)
            if k<.35 and ww>1.2: box((x-.42,y0-.62,z-.95),(x+.42,y0-.22,z-.28),ac,.02); cyl((x-.05,y0-.63,z-.62),(x-.05,y0-.60,z-.62),.24,blk); box((x-.5,y0-.66,z-1.0),(x+.5,y0-.1,z-.96),steel)
            if k>.55 and ww>1.2: [cyl((x-ww/2+j*.12,y0-.20,z-.02),(x-ww/2+j*.12,y0-.20,z+.52),.007,steel,n=6) for j in range(int(ww/.12)+1)]; box((x-ww/2-.02,y0-.215,z+.50),(x+ww/2+.02,y0-.185,z+.53),steel)
    for x in(x0+.55,x0+w-.7): cyl((x,y0-.09,z0),(x,y0-.09,z0+h),.045,mat('gas',(.55,.50,.10) if x<x0+2 else (.40,.41,.41),rough=.5),n=10)
house(-13.6,31.2,13.,11,12.8,'brick',5,((2.3,2.1,1.35,1.0),(5.2,.9,.7,1.55),(7.9,1.9,1.35,1.0),(10.9,1.7,1.35,1.0)))
house(3.6,33.2,12.,10,11.4,'ivory',6,((1.9,1.9,1.4,.95),(4.7,2.2,1.4,.95),(7.4,.8,.7,1.5),(9.8,1.9,1.4,.95)))
tank=mat('tank',(.50,.36,.03),rough=.5); tank2=mat('tank2',(.03,.09,.22),rough=.5); [cyl((-9.5,36,G+12.8+.0),(-9.5,36,G+14.9),1.05,tank,1.0,32),cyl((-9.5,36,G+14.9),(-9.5,36,G+15.2),1.0,tank,.35,32),cyl((9.6,38,G+11.4),(9.6,38,G+13.3),.95,tank2,.9,32),cyl((9.6,38,G+13.3),(9.6,38,G+13.55),.9,tank2,.3,32)]
box((-4.6,34,G+12.8),(-1.4,39,G+15.2),conc,.03); [cyl((-13.4+k*.9,31.4,G+12.8),(-13.4+k*.9,31.4,G+13.75),.022,steel,n=8) for k in range(15)]; [box((-13.4,31.38,G+z),(-.7,31.42,G+z+.03),steel) for z in(13.2,13.72)]; [cyl((x,y,G+z),(x,y,G+z+2.4),.02,steel,n=6) for x,y,z in((-3.,35,15.2),(6.,36,11.4),(-7.,34,12.8))]; [cyl((-3+o,35,G+17.1),(-3+o+.0,35.0,G+17.4),.006,steel,n=5) for o in(-.4,-.2,0,.2,.4)]; box((-3.5,34.99,G+17.23),(-2.5,35.01,G+17.25),steel)
def flat(x0,y0,n,fl,tex,yaw): w=n*8.4; h=fl*2.8+3.5; o=mesh(tex,[(0,0,0),(w,0,0),(w,0,h),(0,0,h)],[(0,1,2,3)],mat(tex,img=tex,rough=.9),[(0,0),(1,0),(1,1),(0,1)]); o.location=(x0,y0,G); o.rotation_euler=(0,0,yaw); b=mesh(tex+'s',[(w,0,0),(w,12,0),(w,12,h),(w,0,h),(0,0,0),(0,12,0),(0,12,h),(0,0,h)],[(0,1,2,3),(7,6,5,4),(3,2,6,7)],mat(tex+'side',(.50,.49,.46),rough=.9)); b.location=o.location; b.rotation_euler=o.rotation_euler
flat(-14,168,6,17,'flat1',-.10); flat(44,205,5,19,'flat2',.12); flat(-92,190,6,19,'flat2',.06)
# ---- leaves: a tree on the left, creepers over the right wall, a few that have fallen
def leaves(n,P,N,S,m,wd=.62):
    V=[];F=[]
    for k,(p,q,sz) in enumerate(zip(P,N,S)):
        q=Vector(q).normalized(); a=q.orthogonal().normalized(); a=(Matrix.Rotation(float(rg.uniform(0,6.28)),3,q)@a); b=q.cross(a); p=Vector(p); o=len(V); V+=[p-b*sz*.5,p+a*sz*wd*.5-b*sz*.06+q*sz*.10,p+b*sz*.55,p-a*sz*wd*.5-b*sz*.06+q*sz*.10,p+q*sz*.0]; F+=[(o,o+1,o+4),(o+1,o+2,o+4),(o+2,o+3,o+4),(o+3,o,o+4)]
    return mesh(n,V,F,m,smooth=True)
def leaf(n,c,tr=.35):
    m=mat(n,c,rough=.45); t=m.node_tree; p=t.nodes['Principled BSDF']; d=t.nodes.new('ShaderNodeBsdfTranslucent'); d.inputs[0].default_value=(c[0]*1.6,c[1]*1.9,c[2]*.9,1); x=t.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=tr; t.links.new(p.outputs[0],x.inputs[1]); t.links.new(d.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],t.nodes['Material Output'].inputs[0]); return m
bark=mat('bark',(.085,.07,.055),rough=.95); root=Vector((-4.7,21.6,G)); tips=[]
def grow(p,d,l,r,k):
    n=5; P=[p]
    for i in range(n): d=(d+Vector(rg.normal(0,.13,3))+Vector((0,0,.05))).normalized(); P.append(P[-1]+d*l/n)
    tube(P,r,bark,2)
    if k>=2: tips.extend(P[2:])
    if k<5:
        for _ in range(3 if k<3 else 2): a=(d+Vector(rg.normal(0,.62,3))).normalized(); a.z=abs(a.z)*.8+.12; grow(P[-1] if rg.random()<.6 else P[3],a.normalized(),l*rg.uniform(.62,.80),r*.60,k+1)
grow(root,Vector((-.05,0,1)),2.9,.12,0); P=[];N=[];SS=[]
for t in tips:
    for _ in range(34): P.append(t+Vector(rg.normal(0,.34,3))); N.append(rg.normal(0,1,3)+np.array([0,-.2,.9])); SS.append(rg.uniform(.07,.13))
leaves('tree',P,N,SS,leaf('green',(.045,.085,.022))); print('leaves',len(P))
P=[];N=[];SS=[]; vine=leaf('vine',(.040,.075,.022)); twig=mat('twig',(.10,.075,.05),rough=.9)
for y in np.concatenate([rg.normal(8.2,1.5,46),rg.normal(13.2,1.0,22)]):
    l=float(abs(rg.normal(0,.55))+.18); x=XR-.05; q=[Vector((XR+.12,y,TOP+.11)),Vector((x,y+rg.uniform(-.05,.05),TOP+.07))]; z=TOP+.05; yy_=y
    while z>TOP-l: z-=.07; yy_+=rg.normal(0,.03); q.append(Vector((x-abs(rg.normal(0,.02)),yy_,z)))
    tube(q,.0035,twig,1)
    for p in q:
        for _ in range(3): P.append(p+Vector((-abs(rg.normal(0,.035)),rg.normal(0,.05),rg.normal(0,.04)))); N.append((-1+rg.normal(0,.35),rg.normal(0,.45),.45+rg.normal(0,.3))); SS.append(rg.uniform(.05,.105))
for _ in range(900): y=max(6.2+rg.uniform(0,.8),rg.normal(9.6,2.2)); P.append(Vector((XR+rg.uniform(-.06,.3),y,TOP+.10+abs(rg.normal(0,.10))))); N.append((rg.normal(-.3,.5),rg.normal(0,.5),1)); SS.append(rg.uniform(.05,.10))
leaves('vine',P,N,SS,vine,.85); P=[];N=[];SS=[]
for k in range(105):
    y=float(abs(rg.normal(0,3.4))+.12) if k>40 else rg.uniform(.10,.95); side=rg.random(); x=XR-.17-abs(rg.normal(0,.14)) if side<.52 else XL+.17+abs(rg.normal(0,.12)) if side<.80 else rg.uniform(XL+.2,XR-.2); 
    if y<17: P.append(Vector((x,y,sm(y)+.012+rg.uniform(0,.01)))); N.append((rg.normal(0,.28),rg.normal(0,.28),1)); SS.append(rg.uniform(.045,.09))
leaves('fallen',P,N,SS,leaf('dry',(.16,.095,.028),.15)); P=[(rg.uniform(XL+.3,XR-.3),rg.uniform(1,7)) for _ in range(5)]; [cyl((a,b,sm(b)+.006),(a+.024,b+.012,sm(b)+.006),.0038,wht,n=8) for a,b in P]
# ---- the sky of the hour before sunrise: warm low down to the right, blue above, long thin clouds
sw,sh=2048,1024; az,el=np.meshgrid((np.arange(sw)+.5)/sw*2*np.pi-np.pi,np.pi/2-(np.arange(sh)+.5)/sh*np.pi); dx,dy,dz=np.cos(el)*np.sin(az),np.cos(el)*np.cos(az),np.sin(el); SA=.02; sun=np.array([math.sin(SA),math.cos(SA),-.05]); sun/=np.linalg.norm(sun); c=np.clip(dx*sun[0]+dy*sun[1]+dz*sun[2],-1,1); e=np.clip(dz,0,1)
low=np.exp(-e/.13); near=.55*np.exp(-(1-c)/.34)+.45*np.exp(-(1-c)/.06); base=np.array([.285,.415,.655])*(1-.30*e[...,None]); base=base+low[...,None]*np.array([.34,.31,.26]); base=base+(low*near)[...,None]*np.array([1.25,.62,.24])+(near*np.exp(-e/.30))[...,None]*np.array([.42,.25,.14])
import cv2
def cl(seed,sx,sy,o=6):
    r=np.random.default_rng(seed); f=np.zeros((sh,sw),'f4'); a=1; k=0
    for i in range(o): g=r.random((int(sy*2**i)+2,int(sx*2**i)+2)).astype('f4'); g[:,-1]=g[:,0]; f+=a*cv2.resize(g,(sw,sh),interpolation=cv2.INTER_CUBIC); k+=a; a*=.55
    return f/k
f=cl(4,7,16)*.6+cl(9,16,46)*.4; m=np.clip((f-.47)/.20,0,1)**1.3*np.clip((e-.02)/.10,0,1)*(1-.35*np.clip(e,0,1)); tint=np.array([.44,.50,.62])+near[...,None]*np.array([.62,.34,.22])*np.exp(-e/.4)[...,None]; base=base*(1-.62*m[...,None])+tint*(.62*m[...,None]); base[dz<0]=np.array([.10,.10,.11]); im=bpy.data.images.new('sky',sw,sh,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'; px=np.ones((sh,sw,4),'f4'); px[...,:3]=base[::-1]; im.pixels.foreach_set(px.ravel()); im.update()
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; t=w.node_tree; n=t.nodes.new('ShaderNodeTexEnvironment'); n.image=im; mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.radians(-90)); tc=t.nodes.new('ShaderNodeTexCoord'); t.links.new(tc.outputs['Generated'],mp.inputs['Vector']); t.links.new(mp.outputs[0],n.inputs['Vector']); t.links.new(n.outputs[0],t.nodes['Background'].inputs[0])
box((-60,17.6,G-.4),(60,32,G-.02),mat('road',(.055,.056,.058),rough=.85))
# ---- seen from right behind the shutter
c=bpy.data.cameras.new('c'); c.sensor_fit='HORIZONTAL'; c.angle=math.radians(FOV); c.clip_start=.02; c.clip_end=900; co=link(bpy.data.objects.new('c',c)); co.location=(-.425,-1.2,1.6); co.rotation_euler=(math.radians(90+PITCH),0,0); s.camera=co; s.render.resolution_x,s.render.resolution_y=W,H
s.view_layers[0].use_pass_z=True; s.render.image_settings.media_type='MULTI_LAYER_IMAGE'; s.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; s.render.image_settings.color_depth='16'; s.render.filepath=out; t0=time.time(); bpy.ops.render.render(write_still=True); print('done',round(time.time()-t0,1),flush=True)
