# the car park under the arena, on the day it happened. park.py scene… [w=704 h=320 spp=24]
from lib import *
A=dict(a.split('=') for a in sys.argv[1:] if '=' in a); W_=[a for a in sys.argv[1:] if '=' not in a]; w,h,spp=int(A.get('w',1408)),int(A.get('h',640)),int(A.get('spp',48))
def stuff():
    f=mat('floor',(.17,.185,.18),.5); p=f.picture(TEX+'col_0.webp',2.4); g=f.picture(TEX+'dirt_0.webp',9.); f.color(f.mix(1.,f.mix(1.,(.40,.43,.42),p,'MULTIPLY'),g,'MULTIPLY')); wet=f.ramp(f.noise(.55,5,.58,.5),.47,.60); f.rough(f.ramp(wet,0,1,.44,.05)); d=f.ramp(wet,0,.8,1,.05); f.bump(f.math('MULTIPLY',f.noise(38,8,.7),d),.28,.008)
    c=mat('conc',(.42,.42,.41),.8); c.color(c.mix(1.,(.62,.62,.60),c.picture(TEX+'col_1.webp',2.6,'xz'),'MULTIPLY')); u=mat('concy',(.42,.42,.41),.8); u.color(u.mix(1.,(.62,.62,.60),u.picture(TEX+'col_1.webp',2.6,'yz'),'MULTIPLY')); t=mat('ceil',(.30,.30,.29),.9); t.color(t.mix(1.,(.50,.50,.49),t.picture(TEX+'col_2.webp',2.8),'MULTIPLY'))
    q=mat('wall',(.60,.60,.56),.75); q.color(q.mix(q.ramp(q.noise(1.6,7,.65),.35,.75,0,.55),q.mix(1.,(1.05,1.05,.99),q.picture(TEX+'col_3.webp',2.6,'xz'),'MULTIPLY'),(.30,.29,.26))); q.bump(q.noise(26,6,.6),.12,.004)
    b=mat('band',(.045,.12,.085),.45); b.times(b.ramp(b.noise(3,7,.65),.3,.75,.55,1.1)); b.rough(b.ramp(b.noise(2.2,3,.5),.3,.75,.48,.62)); mat('ink',(.05,.10,.075),.6); y=mat('yellow','#d9a41a',.5); y.times(y.ramp(y.noise(8,7,.7),.35,.62,.35,1.)); mat('black','#0e0f0f',.5); r=mat('red','#a3231a',.4); r.times(r.ramp(r.noise(5,6,.6),.3,.7,.6,1.)); s=mat('steel_','#7c8084',.4,metal=.8); l=mat('line',(.62,.62,.58),.5); l.times(l.ramp(l.noise(7,8,.72),.36,.60,.22,1.)); mat('white',(.8,.8,.78),.5)
def tube(x,y,z=2.50,k=1.,along='x',on=True,group='base',len_=1.2,power=16):
    a=(len_/2,.0) if along=='x' else (0,len_/2); box((x-a[0]-.03*(along=='y'),y-a[1]-.03*(along=='x'),z+.03),(x+a[0]+.03*(along=='y'),y+a[1]+.03*(along=='x'),z+.09),mat('white'),.005); m=Mat('tube','#ffffff',.4).glow(18*k if on else .02,(.86,1.,.93)); rod((x-a[0]*.97,y-a[1]*.97,z),(x+a[0]*.97,y+a[1]*.97,z),.014,m).visible_diffuse=False
    if on: lamp('AREA',(x,y,z-.03),power*k,(.84,1.,.93),to=(x,y,0),shape=(len_,.07) if along=='x' else (.07,len_),group=group)
def pillar(x,y,sign='가-07',r=.32,face=True,H=2.75):
    box((x-r,y-r,0),(x+r,y+r,H),mat('conc'),.012); box((x-r-.004,y-r-.004,0),(x+r+.004,y+r+.004,1.15),mat('band'),.012)
    for sx in (-1,1):
        for k in range(6): z=.06+k*.18; m=mat('yellow') if k%2 else mat('black'); box((x+sx*r-.035*(sx>0)-.007*(sx<0)-.0,y-r-.012,z),(x+sx*r+.007*(sx>0)+.035*(sx<0),y-r+.03,z+.18),m)
    if sign: words('B1',.24,mat('ink'),(x,y-r-.006,1.78)); words(sign,.13,mat('ink'),(x,y-r-.006,1.50))
def pipes(y0,y1,x): # along the lane
    for q,rr,m in ((0,.052,'red'),(.17,.036,'red'),(.36,.028,'steel_')): rod((x+q,y0,2.47),(x+q,y1,2.47),rr,mat(m))
    for y in np.arange(y0+1,y1,2.4): box((x-.08,y-.012,2.40),(x+.42,y+.012,2.41),mat('steel_')); rod((x,y,2.41),(x,y,2.72),.006,mat('steel_')); rod((x+.36,y,2.41),(x+.36,y,2.72),.006,mat('steel_'))
def hydrant(x,y): # in the wall, with its small red lamp
    box((x-.42,y-.10,.55),(x+.42,y+.1,1.85),mat('red'),.01); box((x-.36,y-.108,.62),(x+.36,y-.099,1.42),mat('red'),.004); words('소화전',.17,mat('white'),(x,y-.112,1.60)); rod((x+.27,y-.13,1.05),(x+.27,y-.10,1.05),.022,mat('steel_')); ball((x,y-.10,2.02),.045,mat('lampr','#ff2a18').glow(5,'#ff2a18'))
def shell(y0=-6,y1=26,x0=-9,x1=9):
    box((x0,y0,-.1),(x1,y1,0),mat('floor')); box((x0,y0,2.75),(x1,y1,2.9),mat('ceil'))
    for y in np.arange(y0+.6,y1,5.2): box((x0,y-.17,2.40),(x1,y+.17,2.75),mat('conc'),.01)
# ---------- before the wall: here they played
def wall_scene():
    fresh(w,h,spp); stuff(); Y=5.75; shell(-14,Y+.2); box((-9,Y,1.15),(9,Y+.2,2.75),mat('wall')); box((-9,Y-.004,0),(9,Y+.2,1.15),mat('band')); box((-9,Y-.02,0),(9,Y,.10),mat('conc')); words('B1',1.15,mat('ink'),(-.62,Y-.002,1.88))
    pillar(-2.72,Y-.42,'가-07',.30); pillar(4.35,Y-.42,'가-08',.30); hydrant(2.72,Y); box((1.86,Y-.10,2.10),(2.02,Y,2.24),mat('white'),.01)
    for q,rr,m in ((2.55,.052,'red'),(2.38,.032,'red')): rod((-9,Y-.16,q),(9,Y-.16,q),rr,mat(m))
    for x in np.arange(-8.2,9,1.9): box((x-.012,Y-.24,2.30),(x+.012,Y,2.32),mat('steel_'))
    rod((-1.92,Y-.10,0),(-1.92,Y-.10,2.75),.055,mat('conc')); [box((x,Y-2.2,.002),(x+.10,Y-.1,.004),mat('line')) for x in (-6.2,-3.9,.95,3.55)]
    car('milano',(-5.35,Y-2.0,0),N+.04,'#30453f',.35,.5); car('kiri10',(5.95,Y-2.25,0),-N-.03,'#5e2622',.32,.45)
    tube(.35,Y-1.75,2.36,1.,'x',group='base',power=26); tube(-4.6,Y-1.75,2.36,1.,'x',on=False); lamp('AREA',(0,-3,2.4),6,(.75,.95,1.),to=(0,Y,.6),shape=(5,.4))
    # the car that comes, somewhere behind us on the left: far, then near
    for g,(cx,cy,p) in dict(far=((-6.2,-8.5,1100)),near=((-3.9,-1.0,520))).items():
        for sx in (-.68,.68): lamp('SPOT',(cx+sx,cy,.66),p,(1.,.93,.80),.05,to=(cx*.30+sx*1.6+.35,Y,.95),spot=math.radians(46),blend=.42,group=g)
    eye((0,0,.86),fov=38.6)
# ---------- the place itself: the car that has stopped, and what lies before it
CAR='#83888a'
def lamps_of(e,L,at,yaw,on=True,beam=1500,group='head',haz='haz',other=None): # other: what the lamp on its right belongs to, if that is broken
    c,s_=math.cos(yaw),math.sin(yaw); W=lambda x,y,z:(at[0]+x*c-y*s_,at[1]+x*s_+y*c,at[2]+z); F=2.185
    for sy in (-.62,.62):
        side=other if other and sy<0 else group
        for d in (0,.17): o=ball(W(F-.035,sy-(d if sy>0 else -d)*.9,.625),.062,Mat('lamp_','#fff4dc').glow(150 if d==0 else 60,'#fff0d2'),(1,1,1),24); o.visible_diffuse=False; GROUP.setdefault(side,[]).append((o,0))
        l=lamp('SPOT',W(F+.06,sy,.625),beam,(1.,.92,.78),.05,to=W(F+8,sy*1.35,.10),spot=math.radians(62),blend=.85,group=side)
        for x,y,z,k in ((F-.14,sy*1.22,.60,1),(-2.10,sy*1.10,.70,1)): o=ball(W(x,y,z),.040,Mat('amber','#ff9a1c').glow(75,'#ff8a10'),(1,1.7,1),20); o.visible_diffuse=False; GROUP.setdefault(haz,[]).append((o,0)); q=W(x+(.35 if x>0 else -.35),y*1.25,z+.05); lamp('POINT',q,58,(1.,.42,.05),.06,group=haz)
        o=ball(W(-2.13,sy*.86,.70),.045,Mat('tail','#ff2010').glow(16,'#ff1808'),(1,1.8,1),20); GROUP.setdefault(group,[]).append((o,0))
def hall_(Y0=-4,Y1=30,far=True): # looking along the lane: bays on both sides, a wall at the far end
    shell(Y0,Y1,-10,10); box((-10,Y1-.2,0),(10,Y1,2.75),mat('conc'))
    for x in (-10,10): box((x-.1,Y0,1.15),(x+.1,Y1,2.75),mat('concy')); box((x-.104,Y0,0),(x+.104,Y1,1.15),mat('band'))
    for k,y in enumerate((3.2,9.2,15.2,21.2)):
        for x in (-4.25,4.25): pillar(x,y,('가-0%d' if x<0 else '나-0%d')%(k+5))
    for y in (6.2,12.2,18.2,24.2):
        for x in (-7.1,7.1): 
            for q in (-2.9,0,2.9): box((x-2.6,y+q-.05,.002),(x+2.6,y+q+.05,.004),mat('line'))
    pipes(Y0,Y1,-2.6); box((1.6,Y0,2.30),(2.7,Y1,2.62),mat('steel_'),.02)
def parked(): 
    car('kiri10',(7.0,7.6,0),math.pi+.03,'#2b3440',.32,.5); car('milano',(-7.2,13.6,0),.02,'#7a7c74',.4,.6); car('shvan',(6.9,13.7,0),math.pi-.02,'#6f7068',.45,.6); car('kiri10',(-7.0,19.5,0),0,'#4a1f1c',.35,.5); car('milano',(7.1,19.7,0),math.pi,'#27323a',.4,.5)
CX,CY,CA=-1.55,7.6,math.radians(-35)
def shards(x,y,n=70,seed=4): # of the lamp and the flasher
    g=np.random.default_rng(seed); G=[mat('sh_w','#dfe6e8',.08,spec=.8),mat('sh_a','#d8791a',.12,spec=.7)]
    for i in range(n):
        r=abs(g.normal(0,.55))+.05; a=g.uniform(0,6.28); s=g.uniform(.008,.032); c=np.array([x+r*math.cos(a),y+r*math.sin(a),.004]); q=g.uniform(0,6.28,3); V=[c+[s*math.cos(q[0]+k*2.1),s*.7*math.sin(q[0]+k*2.1),g.uniform(0,.012)] for k in range(3)]; mesh('sh',V,[(0,1,2)],G[i%3==0],smooth=False)
def site_scene(with_car=True):
    fresh(w,h,spp); stuff(); hall_(); parked()
    if with_car:
        e,L=car('kiri86',(CX,CY,0),CA,CAR,.28,.30); lamps_of(e,L,(CX,CY,0),CA,beam=1000,other='head2'); shards(CX+math.cos(CA)*2.5,CY+math.sin(CA)*2.5)
        d=np.array([math.cos(CA),math.sin(CA)]); n=np.array([-d[1],d[0]]); t=np.linspace(0,1,26) # from where it had to brake
        for sy in (-.70,.70): R=np.array([CX,CY])+n*sy-d*1.15; pts=[R-d*(5.8*(1-u))+n*(2.3*(1-u)**2) for u in t]; skid(pts,.21,.97)
        boot((.50,3.75,0),[('X',-3),('Z',-24)],scale=1.22); lamp('AREA',(1.6,1.2,1.7),9,(.86,.95,1.),to=(.50,3.75,.1),shape=(.5,.3)); umbrella((2.18,5.85,0),(math.radians(148),math.radians(16),math.radians(30)),'#a89f8c')
    for y,on in ((2.0,0),(8.0,0),(14.,1),(20.,1),(26.,1)): tube(-.6,y,2.40,.55 if y<20 else 1.,'y',on=bool(on),group='base',power=26)
    lamp('AREA',(3.0,1.0,2.5),13,(.70,.92,1.),to=(.6,6,.3),shape=(3,1.2)); lamp('AREA',(-6.0,9.6,2.6),26,(.76,.95,1.),to=(-4.4,8.6,0),shape=(2.5,.3)); lamp('AREA',(0,-2,2.2),3.2,(.75,.9,1.),to=(0,8,.5),shape=(6,.6))
    lamp('AREA',(9.2,2.4,1.5),420,(1.,.03,.02),to=(-1,7,.8),shape=(.5,.4),group='red'); lamp('AREA',(9.2,3.4,1.5),420,(.03,.12,1.),to=(-1,7,.8),shape=(.5,.4),group='blue')
    lamp('SPOT',(-1.3,-1.2,1.35),900,(1.,.93,.78),.04,to=(.4,9,.7),spot=math.radians(96),blend=.6,group='torch')
    eye((0,0,1.60),(0,7,.72),38.6)
def low_scene():
    fresh(w,h,spp); stuff(); hall_(); parked(); 
    for y,on in ((2.0,0),(8.0,1),(14.,0),(20.,1),(26.,1)): tube(-.6,y,2.40,1.,'y',on=bool(on),group='base',power=30)
    lamp('AREA',(0,1,2.3),4,(.75,.9,1.),to=(0,6,0),shape=(3,1)); lamp('AREA',(4.6,2.0,.5),200,(1.,.42,.05),to=(-1,3,.1),shape=(.4,.2),group='haz')
    for g,cy,p in (('far',21.,900),('near',9.5,800)):
        for sx in (-.62,.62): lamp('SPOT',(-.55+sx,cy,.62),p,(1.,.93,.80),.05,to=(-.55+sx*1.1,0,.02),spot=math.radians(50),blend=.8,group=g)
    eye((0,0,.17),fov=38.6)
def front_scene(): # the car alone, from in front and low down: it is laid over the picture, nearer and nearer
    fresh(640,480,spp); stuff(); bpy.context.scene.render.film_transparent=True; e,L=car('kiri86',(0,2.19,0),-N,CAR,.28,.30); lamps_of(e,L,(0,2.19,0),-N,beam=0)
    lamp('AREA',(0,-1.0,2.6),30,(.84,1.,.93),to=(0,1.2,.6),shape=(1.2,.2)); lamp('AREA',(2.5,-2.5,1.4),10,(.7,.85,1.),to=(0,.8,.6),shape=(1,1)); c=eye((0,-9.0,.30),(0,0,.60),13.2)
if __name__=='__main__':
    for k in W_:
        if k=='wall': wall_scene(); [shot('wall_'+g,on) for g,on in (('base',['base']),('far',['far']),('near',['near']))]
        if k=='site': site_scene(); [shot('site_'+g,[g]) for g in A.get('g','base,head,haz,red,blue').split(',')]
        if k=='boot': site_scene(); c=eye((.02,1.95,.34),(.38,3.9,.27),30.); c.data.dof.use_dof=True; c.data.dof.focus_distance=1.86; c.data.dof.aperture_fstop=4.; [shot('boot_'+g,[g]) for g in A.get('g','base,head,head2,haz,red,blue').split(',')]
        if k=='lane': site_scene(False); [shot('lane_'+g,[g]) for g in A.get('g','base,torch').split(',')]
        if k=='low': low_scene(); [shot('low_'+g,[g]) for g in A.get('g','base,far,near,haz').split(',')]
        if k=='front': front_scene(); shot('front',['base','head'])
