# guard, first picture: the changing room before the final. he sits with his back to us, the lamp swings
from shoot import *
n=47; mode=sys.argv[1] if len(sys.argv)>1 else 'all'; fresh(640,480,9); s=bpy.context.scene
def lockers(x,z0,z1,h=1.86,d=.45,w=.38,face=-1):
    M=paint(.30,.42); dark=Mat('slot',.01,.9); br=metal(.5,.3); k=int(round((z1-z0)/w))
    box('carcass',(x,0,z0),(x+d,h,z1),M)
    for i in range(k):
        a=z0+i*w; b_=a+w; r=(i*37%11)/11; o=box('ldoor',(0,.10,.012),(.018,h-.04,w-.012),M,.004,at=(x-.018,0,a)); 
        if r>.75: o.rotation_euler=(0,0,.10)
        for j in range(6): box('v',(x-.0195,h-.20-j*.028,a+.09),(x-.0175,h-.188-j*.028,b_-.09),dark)
        for j in range(4): box('v',(x-.0195,.20+j*.028,a+.09),(x-.0175,.212+j*.028,b_-.09),dark)
        box('lh',(x-.032,.98,b_-.075),(x-.018,1.10,b_-.050),br,.003); box('plate',(x-.021,h-.36,a+.13),(x-.018,h-.32,b_-.13),Mat('lab',.7,.7))
def room():
    P=plaster('wall',.34,.16); F=concrete(.24); box('floor',(-4,-.1,-3),(2.2,0,3),F); box('back',(2.0,0,-3),(2.1,3.0,3),P); box('left',(-4,0,-2.35),(2.2,3.0,-2.25),P); box('right',(-4,0,2.6),(2.2,3.0,2.7),P); box('ceil',(-4,2.9,-3),(2.2,3.0,3),plaster('c',.3,.1)); lockers(1.52,-2.2,-.30)
    # a pipe along the wall, a hook with a towel
    br=metal(.35,.45); tube('pipe',[(1.93,2.55,-3),(1.93,2.55,3)],.028,br); tube('pipe',[(1.93,2.55,1.9),(1.93,0,1.9)],.022,br)
    W=wood(.13); 
    for x in(-.20,-.03,.14): box('seat',(x,.42,-1.7),(x+.155,.46,1.35),W,.006)
    for z in(-1.45,1.1):
        for x in(-.17,.24): box('leg',(x-.025,0,z-.03),(x+.025,.42,z+.03),W,.004)
        box('cross',(-.17,.10,z-.02),(.24,.15,z+.02),W,.004)
    # the bucket and the bottle of the second
    z=metal(.45,.35); lathe('bucket',[(0,0.004),(.115,.004),(.118,.0),(.150,.27),(.156,.272),(.152,.262),(.118,.012)],z,40,at=(.10,.46,.98)); lathe('bottle',[(0,0),(.036,0),(.038,.01),(.038,.16),(.014,.20),(.014,.235),(.017,.236),(.017,.25),(0,.25)],Mat('glass',.05,.08,spec=.8),24,at=(-.10,.46,.72))
def towel():
    U=np.linspace(0,1,34); Q=[]; rng=np.random.default_rng(3)
    for v in np.linspace(0,1,40):
        for q in U: Q.append((.06*np.sin(q*17+1.2*v)*(.3+v)+.03*np.sin(q*31+v*3)*v,-v*.62-.05*abs(q-.5)*(1-v),(q-.5)*(.12+.20*v)))
    F=[(j*34+i,j*34+i+1,(j+1)*34+i+1,(j+1)*34+i) for j in range(39) for i in range(33)]; o=mesh('towel',np.array(Q)+[1.90,1.72,1.02],F,Mat('terry',.66,.95,sheen=.4),sub=1); lathe('hook',[(0,0),(.012,0),(.012,.05),(0,.05)],metal(.5,.3),16,'x',(1.94,1.735,1.02)); return o
def poster():
    pap=Mat('paper',.60,.8); f=pap.noise(6,6,.6); pap.grey(pap.ramp(f,.3,.75,.46,.66)); x=1.995; ink=Mat('ink',.02,.7); red=Mat('ink2',.10,.7); box('poster',(x-.004,1.02,.20),(x,2.02,.92),pap); r=(math.pi/2,0,-math.pi/2)
    words('신인왕전',.165,ink,(x-.006,1.90,.56),r,deep=.0004); words('결승',.30,red,(x-.006,1.66,.56),r,deep=.0004); 
    # two who box, cut out of black paper
    for sx in(-1,1):
        K=[(0,.30),(.045,.31),(.055,.27),(.035,.235),(.075,.22),(.125,.255),(.165,.245),(.17,.215),(.13,.205),(.085,.165),(.07,.10),(.085,.02),(.10,-.10),(.115,-.12),(.06,-.12),(.045,-.02),(.02,.03),(-.02,-.02),(-.05,-.12),(-.11,-.12),(-.085,-.10),(-.06,0),(-.055,.10),(-.05,.20),(-.03,.235),(-.04,.27)]
        V=np.array([(x-.0065,1.285+b,.56-sx*(.155-a*sx*0)+sx*a*.92) for a,b in K]); mesh('man',V,[list(range(len(K)))],ink,smooth=False)
    words('오늘 저녁 7시 · 서울운동장 특설링',.044,ink,(x-.006,1.09,.56),r,deep=.0004)
def bulb():
    en=Mat('enamel',.06,.3,coat=.4); e=bpy.data.objects.new('swing',None); link(e); e.location=bx((.62,2.9,-.05)); P=[lathe('shade',[(.03,-1.02),(.05,-1.03),(.17,-1.13),(.172,-1.137),(.165,-1.135),(.045,-1.04)],en,40),lathe('bulb',[(max(.0005,.032*np.sin(t)),-1.115+.036*np.cos(t)) for t in np.linspace(0,np.pi,14)],Mat('hot',1,.5).glow(60),20)]; c=tube('cord',[(0,0,0),(0,-1.03,0)],.004,Mat('cord',.02,.7)); P[1].visible_shadow=False
    l=lamp('POINT',(0,-1.125,0),105,.028); 
    for o in P+[c,l]: o.parent=e
    return e
room(); towel(); poster(); e=bulb(); lamp('AREA',(-3.6,2.3,2.2),7,1.4,(0,.8,0))
m=Man(1.73,FIGHTER,('hair_short04','shoes_shoes05')); b=Boxer(m,RATE,trunk=.55,sweat=.45); X0=m.X0; sc=1.
def sit(t):
    """seen from the room: he sits with his face to the lockers"""
    R,h=m.rest(); br=.012*np.sin(t*2*np.pi*.42); pound=sum(np.exp(-((t-a)/.075)**2) for a in(1.55,2.02)); far=sst(1.15,1.42,t)*(1-sst(2.15,2.6,t)); lis=sst(2.45,2.75,t)
    h=np.array([0,.46+.118,0]); lean=.34+br*.6-.10*far-.10*lis
    for bn,k in(('Spine',.34),('Spine1',.33),('Spine2',.33)): m.turn(R,bn,about([0,0,1],-lean*k))
    m.turn(R,'Hips',about([0,0,1],.10)); m.turn(R,'Neck',about([0,0,1],-.30+.26*lis+.06*far)); m.turn(R,'Head',about([0,0,1],-.22+.22*lis)); m.turn(R,'Head',about([0,1,0],.62*lis)); m.turn(R,'Neck',about([0,1,0],.35*lis)); m.turn(R,'Spine2',about([0,1,0],.10*lis))
    F={}
    for S,q in(('Left',-1),('Right',1)):
        m.reach(R,h,S,(.44,X0[AT['LeftFoot']][1],q*.21),(1.1,.75,q*.30),leg=True); m.turn(R,S+'Foot',arc(R[AT[S+'Foot']]@(X0[AT[S+'ToeBase']]-X0[AT[S+'Foot']]),(.13,-.055,q*.035)))
        rest_=np.array([.40+.01*np.sin(t*1.3+q),.655,q*.185]); mid=np.array([.40,.93,q*(.150-.062*pound)]); p=rest_*(1-far)+mid*far; m.reach(R,h,S,p,(-.10,.62,q*(.55+.12*far)))
        F[S]=(u(np.array([.75,-.55,q*-.10])*(1-far)+np.array([.15,.75,-q*.55])*far),.55)
    return R,h,F
R,h,F=sit(0); settle(b,m,R,h,None,F); PRE=len(b.F)
for i in range(n*EV): R,h,F=sit(i/RATE); b.add(R,h,None,F)
b.stage('g1'); s.frame_end=len(b.F)
def swing(i): t=i/FPS; e.rotation_euler=(.17*math.cos(t*2*math.pi/2.02+.4)*math.exp(-t*.06),.045*math.sin(t*2*math.pi/2.02),0)
swing(0); eye((-1.95,1.10,-1.05),(.55,.98,.10),30)
pics=None if mode=='all' else [int(v) for v in mode.split(',')]
take_shot('g1',n,list(b.o.values()),PRE,each=swing,full=lambda i:True,pics=pics); sheet('g1',step=1 if pics else 4)
