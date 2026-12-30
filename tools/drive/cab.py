# what one sees of a car from its driver's seat, all round: one picture for every light that can fall into it, all of the same shape.
# cab.py outdir width samples [layers...] ; x to the right, y ahead, z up, the middle of the car at x 0. see README.md
import sys,math,time,bpy,numpy as np
from mathutils import Vector,Matrix
from PIL import Image,ImageDraw,ImageFont
OUT,W,SP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); WANT=sys.argv[4:] or ['front','dials','red','left','right','phone']
EYE=Vector((-.36,-.12,1.12)); AZ=(-65,75); EL=(-55,35)
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; cy=s.cycles; cy.device='CPU'; cy.samples=SP; cy.use_denoising=True; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.015; cy.max_bounces=5; cy.sample_clamp_indirect=4; s.view_settings.view_transform='Raw'; s.render.film_transparent=True; s.render.threads_mode='FIXED'; s.render.threads=2
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
def link(o): s.collection.objects.link(o); return o
def mat(n,col,rough=.6,bump=0,size=900,metal=0,emit=0,img=None,spec=.5,cloth=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; p=t.nodes['Principled BSDF']; L=t.links.new; p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; p.inputs['Specular IOR Level'].default_value=spec
    if cloth: p.inputs['Sheen Weight'].default_value=cloth; p.inputs['Sheen Roughness'].default_value=.5
    if bump:
        c=t.nodes.new('ShaderNodeTexCoord'); n_=t.nodes.new('ShaderNodeTexNoise'); n_.inputs['Scale'].default_value=size; n_.inputs['Detail'].default_value=3; b=t.nodes.new('ShaderNodeBump'); b.inputs['Distance'].default_value=bump; L(c.outputs['Object'],n_.inputs['Vector']); L(n_.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal'])
        d=t.nodes.new('ShaderNodeTexNoise'); d.inputs['Scale'].default_value=7; d.inputs['Detail'].default_value=6; r=t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.35; r.inputs[2].default_value=.7; r.inputs[3].default_value=rough-.10; r.inputs[4].default_value=rough+.12; L(c.outputs['Object'],d.inputs['Vector']); L(d.outputs[0],r.inputs[0]); L(r.outputs[0],p.inputs['Roughness'])
    if img is not None:
        i=t.nodes.new('ShaderNodeTexImage'); i.image=img; i.interpolation='Cubic'; i.extension='EXTEND'; L(i.outputs['Color'],p.inputs['Emission Color']); L(i.outputs['Color'],p.inputs['Base Color']); p.inputs['Emission Strength'].default_value=emit; m['glow']=emit
    return m
def mesh(n,V,F,m,uv=None,smooth=True):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(map(float,v)) for v in V],[],F); me.update()
    if uv:
        l=me.uv_layers.new()
        for lp in me.loops: l.data[lp.index].uv=tuple(uv[lp.vertex_index])
    if smooth:
        for p in me.polygons: p.use_smooth=True
    me.materials.append(m); return link(bpy.data.objects.new(n,me))
def box(c,h,m,bev=.004,rot=None,seg=3):
    V=[(x*h[0],y*h[1],z*h[2]) for x in(-1,1) for y in(-1,1) for z in(-1,1)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; o=mesh('b',V,F,m); o.location=c
    if rot is not None: o.rotation_euler=rot if not isinstance(rot,Matrix) else rot.to_euler()
    if bev: k=o.modifiers.new('b','BEVEL'); k.width=min(bev,min(h)*.98); k.segments=seg; k.harden_normals=False
    return o
def tube(P,r,m,res=5):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; c.use_fill_caps=True; q=c.splines.new('POLY'); q.points.add(len(P)-1)
    for i,p in enumerate(P): q.points[i].co=(*map(float,p),1)
    c.materials.append(m); return link(bpy.data.objects.new('t',c))
def cyl(a,b,r,m,r2=None,n=40,bev=0):
    a,b=Vector(a),Vector(b); d=b-a; q=d.to_track_quat('Z','Y'); r2=r if r2 is None else r2; V=[];
    for k in range(n): t=k/n*2*math.pi; V+=[a+q@Vector((math.cos(t)*r,math.sin(t)*r,0)),b+q@Vector((math.cos(t)*r2,math.sin(t)*r2,0))]
    F=[(2*k,2*((k+1)%n),2*((k+1)%n)+1,2*k+1) for k in range(n)]+[tuple(2*k for k in range(n))[::-1],tuple(2*k+1 for k in range(n))]; o=mesh('c',V,F,m)
    k=o.modifiers.new('b','BEVEL'); k.width=bev or r*.08; k.segments=2; k.limit_method='ANGLE'; return o
def round_(P,n=2):
    for _ in range(n):
        Q=[P[0]]
        for a,b in zip(P,P[1:]): Q+=[tuple(.75*u+.25*v for u,v in zip(a,b)),tuple(.25*u+.75*v for u,v in zip(a,b))]
        P=Q+[P[-1]]
    return P
# a profile (ahead, up) drawn across the car. f(x): how far it is moved there: ahead, up
def sweep(P,x0,x1,m,n=48,f=lambda x:(0,0),caps=False):
    V=[];F=[]; k=len(P)
    for i in range(n+1):
        x=x0+(x1-x0)*i/n; dy,dz=f(x); V+=[(x,y+dy,z+dz) for y,z in P]
    for i in range(n):
        for j in range(k-1): a=i*k+j; F.append((a,a+1,a+k+1,a+k))
    if caps: F+=[tuple(range(k)),tuple(range(n*k,n*k+k))[::-1]]
    return mesh('s',V,F,m)
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def picture(n,im): i=bpy.data.images.new(n,im.width,im.height); a=np.asarray(im.convert('RGBA')).astype('f4')/255; i.pixels.foreach_set(a[::-1].ravel()); i.update(); i.pack(); return i
# ---------- what it is made of
dash=mat('dash',(.030,.030,.032),.62,.00022); low=mat('low',(.040,.038,.036),.66,.00025); soft=mat('soft',(.21,.20,.185),.92,.0006,420,cloth=.3); trim=mat('trim',(.13,.125,.118),.60,.00018); black=mat('black',(.010,.010,.011),.42); gloss=mat('gloss',(.012,.012,.013),.16); chrome=mat('chrome',(.55,.55,.55),.22,metal=1); rubber=mat('rubber',(.012,.012,.012),.85,.0002); paint=mat('paint',(.42,.425,.415),.30,metal=.35)
# ---------- the dashboard, and over the dials a hood
bow=lambda x:(-.030*(x/.7)**2,-.010*(x/.7)**4)
P=round_([(.905,.880),(.80,.902),(.66,.903),(.545,.898),(.500,.885),(.478,.858),(.476,.80),(.492,.73),(.530,.64),(.60,.52),(.62,.30)],3); sweep(P,-.735,-.606,dash,10,bow); sweep(P,-.124,.735,dash,44,bow); sweep(round_([(.62,.792),(.520,.790),(.488,.784),(.480,.765),(.492,.72),(.530,.64),(.60,.52),(.62,.30)],3),-.612,-.118,dash,30,bow); sweep(P[:34],-.606,-.124,dash,30,lambda x:(.17,-.004)) # below the dials, and behind their hood
def hood(x): return .972-.030*abs((x+.365)/.250)**5
N=40; V=[];F=[]; YS=[.735,.70,.62,.52,.482,.472,.478]; DZ=[-.060,-.028,-.006,0,-.003,-.012,-.020]
for y,d in zip(YS,DZ):
    for i in range(N+1):
        x=-.615+.500*i/N; e=min(1,(i/N)/.06,(1-i/N)/.06); z=hood(x)+d-.085*(1-math.sqrt(max(0,1-(1-e)**2))); V.append((x,y+bow(x)[0],z))
for r in range(len(YS)-1):
    for i in range(N): a=r*(N+1)+i; F.append((a,a+1,a+N+2,a+N+1))
o=mesh('hood',V,F,dash); k=o.modifiers.new('s','SOLIDIFY'); k.thickness=.009; k.offset=-1
# ---------- the dials, drawn as they are printed
S=4; im=Image.new('RGB',(860*S//2,300*S//2),(3,3,3)); d=ImageDraw.Draw(im); C=(255,196,120); D2=(255,90,40); f=lambda n:ImageFont.truetype(FONT,n*S//2,index=1)
def dial(cx,cy,r,lo,hi,step,a0,a1,big,val,red=None,sub=5,txt=26):
    cx,cy,r=[v*S/2 for v in(cx,cy,r)]; n=int((hi-lo)/step)*sub
    for i in range(n+1):
        a=math.radians(a0+(a1-a0)*i/n); m=i%sub==0; c,s_=math.cos(a),math.sin(a); r0=r*(.86 if m else .92); v=lo+(hi-lo)*i/n; col=D2 if red and v>=red else C
        d.line([(cx+c*r0,cy+s_*r0),(cx+c*r,cy+s_*r)],fill=col,width=int(S*(1.6 if m else .8)))
        if m: d.text((cx+c*r*.70,cy+s_*r*.70),str(int(round(v/big))),fill=col,font=f(txt),anchor='mm')
    d.ellipse([cx-r*.10,cy-r*.10,cx+r*.10,cy+r*.10],fill=(24,22,20))
dial(262,152,118,0,8000,1000,140,400,1000,900,6500); dial(598,152,118,0,200,20,140,400,1,0,None,4,22); d.text((262*S/2,205*S/2),'x1000r/min',fill=C,font=f(13),anchor='mm'); d.text((598*S/2,112*S/2),'km/h',fill=C,font=f(15),anchor='mm'); d.rectangle([548*S/2,196*S/2,648*S/2,220*S/2],fill=(16,14,12)); d.text((598*S/2,208*S/2),'174444',fill=(230,180,120),font=f(19),anchor='mm')
dial(66,150,50,0,2,1,215,325,1,.62,None,4,1) if False else None
for cx,a,b,v in((66,'E','F',.10),(794,'C','H',.46)):
    c0=[cx*S/2,170*S/2]; r=52*S/2
    for i in range(9): t=math.radians(215+110*i/8); d.line([(c0[0]+math.cos(t)*r*.88,c0[1]+math.sin(t)*r*.88),(c0[0]+math.cos(t)*r,c0[1]+math.sin(t)*r)],fill=C,width=S)
    d.text((c0[0]-r*.95,c0[1]+r*.05),a,fill=D2 if a=='E' else C,font=f(19),anchor='mm'); d.text((c0[0]+r*.95,c0[1]+r*.05),b,fill=C,font=f(19),anchor='mm'); t=math.radians(215+110*v); d.line([(c0[0],c0[1]),(c0[0]+math.cos(t)*r*.92,c0[1]+math.sin(t)*r*.92)],fill=(255,70,30),width=int(S*2))
    d.ellipse([c0[0]-r*.12,c0[1]-r*.12,c0[0]+r*.12,c0[1]+r*.12],fill=(24,22,20))
# a warning lamp that has been on for a long time
d.polygon([(430*S/2-15*S/2,96*S/2),(430*S/2+15*S/2,96*S/2),(430*S/2,70*S/2)],outline=(255,40,20),width=S); d.text((430*S/2,89*S/2),'!',fill=(255,40,20),font=f(14),anchor='mm'); d.text((430*S/2,262*S/2),'●',fill=(255,30,16),font=f(12),anchor='mm')
DIALS=lambda c,u,v,hw,hh:[[round(q,4) for q in c+u*hw*((a-430)/430)+v*hh*((150-b)/150)] for a,b in((262,152),(598,152))]
face=mat('face',(0,0,0),.35,img=picture('dials',im),emit=2.2); a=math.radians(16); u=Vector((1,0,0)); v=Vector((0,math.sin(a),math.cos(a))); c=Vector((-.365,.602,.840)); hw,hh=.232,.081; mesh('face',[c-u*hw-v*hh,c+u*hw-v*hh,c+u*hw+v*hh,c-u*hw+v*hh],[(0,1,2,3)],face,[(0,0),(1,0),(1,1),(0,1)],False); print('dials',DIALS(c,u,v,hw,hh),'up',[round(q,4) for q in v]); box((-.365,.56,.757),(.245,.07,.006),black,.003,(math.radians(-6),0,0)); [box((-.365+q*.240,.56,.85),(.006,.09,.095),black,.003) for q in(-1,1)]
# ---------- the column, its levers, the key
cyl((-.36,.40,.815),(-.36,.62,.735),.052,low,.060,bev=.012); [tube([(-.36+q*.045,.435,.800),(-.36+q*.115,.425,.812),(-.36+q*.170,.415,.818)],.0062,black) for q in(-1,1)]; [cyl((-.36+q*.150,.418,.8155),(-.36+q*.195,.411,.820),.0095,black,.0085) for q in(-1,1)]; cyl((-.285,.47,.745),(-.262,.452,.742),.014,chrome,.013); box((-.246,.440,.738),(.010,.004,.013),black,.003); tube([(-.243,.436,.728),(-.240,.434,.700),(-.244,.437,.672)],.0022,chrome); box((-.243,.436,.655),(.012,.003,.019),mat('tag',(.40,.12,.03),.4),.003)
# ---------- the middle: two vents, a clock, the radio, three knobs
def vent(cx,cz,w,h,y,r=0):
    box((cx,y+.012,cz),(w,.010,h),black,.003); [box((cx,y-.001,cz+t),(w-.006,.010,.0016),low,.001,(math.radians(-24),0,0)) for t in np.linspace(-h+.010,h-.010,5)]; [box((cx+q*w,y,cz),(.0045,.012,h+.004),low,.003) for q in(-1,1)]; [box((cx,y,cz+q*h),(w+.004,.012,.0045),low,.003) for q in(-1,1)]; box((cx+.006,y-.010,cz),(.004,.008,.008),black,.002)
P=round_([(.52,.880),(.462,.868),(.446,.85),(.446,.70),(.460,.60),(.52,.40)],2); sweep(P,-.135,.150,low,12,caps=True); [vent(q,.822,.058,.030,.441) for q in(-.060,.075)]; vent(-.660,.835,.050,.034,.448); vent(.640,.835,.055,.034,.448)
cl=Image.new('RGB',(320,96),(4,5,4)); dd=ImageDraw.Draw(cl); dd.text((160,46),'4:44',fill=(110,255,190),font=ImageFont.truetype(FONT,74,index=1),anchor='mm'); lcd=mat('lcd',(0,0,0),.3,img=picture('clock',cl),emit=1.5); box((.0075,.440,.768),(.060,.006,.015),gloss,.003); mesh('lcd',[(-.030,.4332,.757),(.045,.4332,.757),(.045,.4332,.779),(-.030,.4332,.779)],[(0,1,2,3)],lcd,[(0,0),(1,0),(1,1),(0,1)],False); box((-.095,.440,.768),(.017,.006,.012),mat('haz',(.35,.02,.015),.4),.003)
box((.0075,.440,.715),(.092,.010,.027),gloss,.003); [cyl((q,.432,.706),(q,.412,.706),.0125,black,.0115) for q in(-.070,.085)]; box((.0075,.4295,.727),(.050,.002,.0065),black,.001); [box((-.040+.0158*i,.4285,.703),(.0062,.003,.0045),low,.001) for i in range(7)]; rl=Image.new('RGB',(256,64),(5,4,3)); dd=ImageDraw.Draw(rl); dd.text((128,31),'FM 89.1',fill=(255,150,60),font=ImageFont.truetype(FONT,40,index=1),anchor='mm'); fm=mat('fm',(0,0,0),.3,img=picture('fm',rl),emit=1.1); mesh('fm',[(-.030,.4292,.7125),(.045,.4292,.7125),(.045,.4292,.7185),(-.030,.4292,.7185)],[(0,1,2,3)],fm,[(0,0),(1,0),(1,1),(0,1)],False)
[(cyl((q,.446,.640),(q,.424,.640),.0185,black,.0165),box((q,.4225,.650),(.0016,.002,.007),mat('w%d'%i,(.6,.6,.58),.5),0)) for i,q in enumerate((-.062,.0075,.077))]
box((.430,.474,.70),(.200,.004,.0012),black,0); box((.430,.470,.735),(.032,.006,.009),black,.003) # the box for gloves
# ---------- a telephone in a holder, dark
ph=Matrix.Rotation(math.radians(18),4,'Z')@Matrix.Rotation(math.radians(-14),4,'X'); pc=Vector((-.020,.500,.975)); o=box(pc,(.0375,.0045,.0765),gloss,.004,ph,4); [box(pc+ph.to_3x3()@Vector((q*.040,.002,-.02)),(.0045,.010,.016),black,.003,ph) for q in(-1,1)]; tube([pc+Vector((0,.012,-.03)),(-.012,.545,.925),(-.010,.560,.895)],.008,black); cyl((-.010,.560,.893),(-.010,.560,.903),.030,black,.024)
print('phone',[round(q,4) for q in pc],[[round(q,4) for q in r] for r in ph.to_3x3()])
# ---------- the frame of the windscreen, the roof, the shades
def strut(a,b,w,t,m,up=(0,1,0),n=14,curve=.012):
    a,b=Vector(a),Vector(b); d=(b-a).normalized(); s1=d.cross(Vector(up)).normalized(); s2=s1.cross(d).normalized(); V=[];F=[]; K=20
    for i in range(n+1):
        u=i/n; c=a.lerp(b,u)+s2*curve*math.sin(math.pi*u); 
        for k in range(K): t_=2*math.pi*k/K; q=lambda v:math.copysign(abs(v)**.62,v); V.append(c+s1*q(math.cos(t_))*w+s2*q(math.sin(t_))*t)
    for i in range(n):
        for k in range(K): F.append((i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k))
    return mesh('strut',V,F,m)
for q in(-1,1): strut((q*.735,.86,.86),(q*.585,.30,1.325),.034,.020,trim); strut((q*.748,.88,.86),(q*.600,.31,1.325),.030,.012,rubber); tube([(q*.590,.30,1.330),(q*.600,.05,1.352),(q*.605,-.45,1.352),(q*.600,-.9,1.32)],.022,trim)
strut((-.600,.292,1.330),(.600,.292,1.330),.030,.022,trim,(0,0,1),30,.004); V=[];F=[]; NX,NY=24,20
for j in range(NY+1):
    for i in range(NX+1): x=-.62+1.24*i/NX; y=.29-1.6*j/NY; V.append((x,y,1.338+.045*(1-(x/.62)**2)**.5*min(1,(j/NY)*5)**.6 if abs(x)<.62 else 1.338))
for j in range(NY):
    for i in range(NX): a=j*(NX+1)+i; F.append((a,a+1,a+NX+2,a+NX+1))
mesh('roof',V,F,soft)
for q,t in((-1,-8),(1,-8)): box((q*.330,.205,1.327),(.205,.080,.0085),soft,.008,(math.radians(t),0,0),5); tube([(q*.10,.262,1.330),(q*.535,.262,1.330)],.006,trim)
tube([(-.735,.89,.892),(-.40,.945,.905),(0,.965,.908),(.40,.945,.905),(.735,.89,.892)],.012,rubber) # the seal at the foot of the glass
tube([(-.60,.955,.893),(-.20,.985,.902),(.02,.990,.900)],.0045,black); tube([(-.02,.990,.905),(.32,.978,.905),(.58,.945,.898)],.0045,black)
# ---------- the mirror: only what holds the glass
mc=Vector((.020,.395,1.246)); n=((EYE-mc).normalized()+(Vector((0,-1.75,1.13))-mc).normalized()).normalized(); r=Vector((-n.y,n.x,0)).normalized()*-1; r=Vector((0,0,1)).cross(n).normalized(); u=n.cross(r); R3=Matrix((r,-n,u)).transposed(); print('mirror',[round(q,5) for q in mc],'n',[round(q,5) for q in n],'r',[round(q,5) for q in r],'u',[round(q,5) for q in u])
def rr(hw,hh,rad,k=8): return [(sx*(hw-rad)+rad*math.cos(math.radians(a0+90*i/k)),sy*(hh-rad)+rad*math.sin(math.radians(a0+90*i/k))) for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for i in range(k+1)]
A=rr(.132,.038,.020); B=rr(.124,.031,.015); C_=rr(.112,.026,.018); V=[mc+R3@Vector((x,0,z)) for x,z in B]+[mc+R3@Vector((x,-.0035,z)) for x,z in A]+[mc+R3@Vector((x,.010,z)) for x,z in A]+[mc+R3@Vector((x,.036,z)) for x,z in C_]; K=len(A); F=[(q*K+i,q*K+(i+1)%K,(q+1)*K+(i+1)%K,(q+1)*K+i) for q in range(3) for i in range(K)]+[tuple(range(3*K,4*K))]; mesh('mirror',V,F,black); mesh('glass',[mc+R3@Vector((x,0,z)) for x,z in B],[tuple(range(K))],mat('mir',(.004,.004,.004),.9),smooth=False)
tube([mc+R3@Vector((0,.034,.004)),(.012,.375,1.300),(.010,.350,1.336)],.0085,black); cyl((.010,.352,1.326),(.010,.345,1.340),.024,black,.028)
# ---------- the doors, up to where the glass begins
for q in(-1,1):
    P=round_([(q*.790,.905),(q*.760,.912),(q*.728,.906),(q*.715,.886),(q*.708,.80),(q*.700,.62),(q*.690,.36)],2); V=[];F=[]; k=len(P); L_=[.88,.70,.45,.1,-.3,-.7,-1.1]
    for y in L_: V+=[(x,y,z) for x,z in P]
    for i in range(len(L_)-1):
        for j in range(k-1): a=i*k+j; F.append((a,a+1,a+k+1,a+k))
    mesh('door',V,F,low); cyl((q*.742,-.42,.905),(q*.742,-.42,.945),.0055,black); box((q*.694,.12,.70),(.030,.20,.018),low,.012); tube([(q*.765,.88,.912),(q*.765,-1.1,.912)],.006,rubber)
# where the feet are it is only dark
pit=mat('pit',(.004,.004,.004),.95); box((0,-.3,.33),(.80,1.0,.02),pit,0); box((0,.925,.32),(.765,.012,.555),pit,0); [box((q*.72,-.3,.5),(.02,1.0,.2),pit,0) for q in(-1,1)]
# the looking glass outside, on the left: dark
box((-.905,.660,.985),(.085,.030,.052),black,.018,(0,0,math.radians(18)),5); box((-.805,.690,.940),(.05,.018,.022),black,.01)
# ---------- the bonnet
V=[];F=[]; NX,NY=36,22
for j in range(NY+1):
    y=1.00+1.10*j/NY
    for i in range(NX+1): x=-.78+1.56*i/NX; V.append((x,y,.888-.060*(j/NY)**1.5-.075*(j/NY)**9-.030*(x/.78)**4+.010*math.exp(-((abs(x)-.42)/.05)**2)))
for j in range(NY):
    for i in range(NX): a=j*(NX+1)+i; F.append((a,a+1,a+NX+2,a+NX+1))
mesh('bonnet',V,F,paint)
# ---------- from where it is seen
c=bpy.data.cameras.new('c'); c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; c.longitude_min,c.longitude_max=[math.radians(v) for v in AZ]; c.latitude_min,c.latitude_max=[math.radians(v) for v in EL]; c.clip_start=.02; co=link(bpy.data.objects.new('c',c)); co.location=EYE; co.rotation_euler=(math.pi/2,0,0); s.camera=co; s.render.resolution_x=W; s.render.resolution_y=round(W*(EL[1]-EL[0])/(AZ[1]-AZ[0])); s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='16'
def area(at,to,size,power,spread=180): l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=size; l.energy=power; l.spread=math.radians(spread); o=link(bpy.data.objects.new('a',l)); o.location=at; o.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler(); return o
GL=[m for m in bpy.data.materials if m.get('glow')]
def glow(v):
    for m in GL: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=m['glow']*v
LIGHT={'front':lambda:area((0,5.0,1.0),(0,0,1.05),(5.,2.0),420),'dials':lambda:None,'red':lambda:area((0,-2.6,1.12),(0,.6,1.05),(1.5,.34),46),'left':lambda:area((-3.2,1.6,1.9),(-.1,.4,1.0),(.9,.5),150),'right':lambda:area((3.2,1.9,1.9),(0,.4,1.0),(.9,.5),150),'phone':lambda:area(pc+ph.to_3x3()@Vector((0,-.0062,0)),pc+ph.to_3x3()@Vector((0,-1,0)),(.066,.140),.42)}
for n in WANT:
    glow(1 if n=='dials' else 0); L=LIGHT[n](); s.render.filepath=f'{OUT}/{n}.exr'; t0=time.time(); bpy.ops.render.render(write_still=True); print(n,round(time.time()-t0,1),flush=True)
    if L: bpy.data.objects.remove(L)
