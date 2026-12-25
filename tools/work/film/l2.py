# the long man, second picture: they open the door, they look up, they go out again. two of them, with a cut between
from folk import *
part_=sys.argv[1]; mode=sys.argv[2] if len(sys.argv)>2 else 'all'; n={'a':43,'b':17}[part_]; fresh(640,480,12); s=bpy.context.scene
# we stand behind him, low. a room under the hall, the door opposite
DX=3.35; P=plaster('wall',.36,.14); D=wood(.13); T=paint(.20,.45); DW,DH=.98,2.06; F=concrete(.22)
box('floor',(-4,-.1,-3.2),(DX+3,0,3.2),F); box('ceil',(-4,3.0,-3.2),(DX+3,3.1,3.2),P)
for a,b in((-3.2,-DW/2),(DW/2,3.2)): box('wall',(DX,1.10,a),(DX+.12,3.0,b),P); box('low',(DX-.004,0,a),(DX+.12,1.10,b),T); box('rail',(DX-.02,1.10,a),(DX,1.14,b),D,.004); box('skirt',(DX-.02,0,a),(DX,.12,b),D,.004)
box('over',(DX,DH,-DW/2),(DX+.12,3.0,DW/2),P); 
for z in(-DW/2-.07,DW/2): box('jamb',(DX-.03,0,z),(DX+.14,DH+.07,z+.07),D,.006)
box('lint',(DX-.03,DH,-DW/2),(DX+.14,DH+.07,DW/2),D,.006); box('side',(-4,0,-2.7),(DX,3.0,-2.6),P); box('side',(-4,0,2.6),(DX,3.0,2.7),P)
# the door swings into the room, its hinge on the right as we see it
dr=bpy.data.objects.new('door',None); link(dr); dr.location=bx((DX,0,-DW/2+.005)); br=metal(.55,.25); DD=[box('leaf',(0,.012,0),(.045,DH-.008,DW-.012),paint(.30,.4),.004)]
for a,b in((.16,.92),(1.06,1.90)): DD.append(box('panel',(-.006,a,.13),(0,b,DW-.14),paint(.26,.4),.010))
DD.append(lathe('knob',[(0,-.05),(.02,-.05),(.028,-.035),(.024,-.018),(.012,-.010),(.022,0),(0,0)],br,20,'x',(0,1.0,DW-.085)))
for o in DD: o.parent=dr
# the corridor outside, bright
box('cw',(DX+2.2,0,-3.2),(DX+2.3,3.0,3.2),plaster('cw',.7,.08)); box('cl',(DX+2.19,0,-3.2),(DX+2.2,1.2,3.2),paint(.45,.4)); pl=plaster('poster',.6,.3); lamp('AREA',(DX+1.1,2.9,0),150,1.1,(DX+1.1,0,0)); lamp('AREA',(DX+.9,2.6,-1.6),30,.8,(DX+1.6,1.2,0))
sg=box('sg',(DX-.035,DH+.13,-.30),(DX-.015,DH+.33,.30),paint(.65,.5),.004); words('선수 대기실',.115,Mat('ink',.015,.6),(DX-.037,DH+.228,0),(math.pi/2,0,-math.pi/2),deep=.0005)
# him: only from the shoulders down, dark against the room
m=longman(2.55); L=Boxer(m,RATE,gs=1.16,sweat=.3,trunk=.5,long_=.42); LX=np.array([.35,0,.10])
def wait(t,turn_=0.):
    R,h=m.rest(); h=h+np.array([0,-.012,0]); F={}; br_=.010*math.sin(t*2.2); [m.turn(R,b,about([0,0,1],-(.04+br_)/3)) for b in('Spine','Spine1','Spine2')]; up=0.
    if part_=='a': up=sst(.55,.95,t)*(1-sst(1.75,2.25,t))   # he lifts his gloves to greet
    X=m.fk(R,h)
    for S,q in(('Left',-1),('Right',1)):
        m.reach(R,h,S,(-.02,m.X0[AT['LeftFoot']][1],q*.22),(2,.9,q*.35),leg=True); m.turn(R,S+'Foot',arc(R[AT[S+'Foot']]@(m.X0[AT[S+'ToeBase']]-m.X0[AT[S+'Foot']]),(.16,-.075,q*.05)))
        a=np.array([.07,1.13,q*.345]); b_=np.array([.44,1.55,q*.17]); m.reach(R,h,S,a*(1-up)+b_*up,(-.7,1.35,q*(.75+.2*up))); F[S]=(u(np.array([.14,-1.,-q*.05])*(1-up)+np.array([.45,.80,-q*.25])*up),.8)
    return R,h,F
R,h,F=wait(0); mv=(about([0,1,0],0),LX); settle(L,m,R,h,mv,F); PRE=len(L.F)
for i in range(n*EV): t=i/RATE; R,h,F=wait(t); L.add(R,h,mv,F)
L.stage('l'); s.frame_end=len(L.F)
# the one who comes
WALK='07_01'
if part_=='a':
    om=Man(1.70,{MALE:1,YM+'maxmuscle-averageweight':1.,'torso/torso-vshape-incr':.3},('hair_short01','shoes_shoes05')); O=seeing(Boxer(om,RATE,trunk=.08,sweat=.3)); w=Move(om,WALK,30); V_=w.h[-1][0]/((w.n-1)*w.dt); print('walks',round(V_,2),'m/s')
    # opens .0-.35, in by .95, looks up .95-1.45, out by 2.15, shut at 2.5
    def way(t): return 1.86*sst(.06,1.08,t), 1.86*sst(1.58,2.36,t)
    gone=lambda t:0.
    def comer(t):
        a,b_=way(t); d=a-b_; T=(a if t<1.6 else a-b_*.96)/V_; R,h=w.at(max(0,T)); h=h.copy(); h[[0,2]]=0; k=sst(.88,1.42,t); st=sst(.85,1.1,t)*(1-sst(1.62,1.8,t)); Rs,hs=om.rest(); 
        for S,q in(('Left',-1),('Right',1)): om.reach(Rs,hs+[0,-.012,0],S,(.10*q,om.X0[AT['LeftFoot']][1],q*.11),(2,.5,q*.2),leg=True); om.turn(Rs,S+'Foot',arc(Rs[AT[S+'Foot']]@(om.X0[AT[S+'ToeBase']]-om.X0[AT[S+'Foot']]),(.13,-.055,q*.05)))
        R=blend(R,Rs,st); h=h*(1-st)+(hs+[0,-.012,0])*st; F={}
        for b,g in(('Spine',.05),('Spine1',.08),('Spine2',.08)): om.turn(R,b,about([0,0,1],g*k))
        om.turn(R,'Neck',about([0,0,1],.30*k)); om.turn(R,'Head',about([0,0,1],.42*k)); X=om.fk(R,h); push=sst(-.2,.0,t)*(1-sst(.35,.7,t))
        for S,q in(('Left',-1),('Right',1)):
            up=1-.0*k; p=np.array([.30,1.12,q*.13])*(1-k)+np.array([.20,1.00,q*.20])*k; p=p+np.array([0,.02*math.sin(T*9+q),0]); 
            if S=='Left': p=p*(1-push)+np.array([.46,1.12,-.20])*push
            om.reach(R,h,S,p,(-.25,.85,q*.55)); F[S]=(u(np.array([.55,.65,-q*.30])*(1-k)+np.array([.55,.2,-q*.2])*k),.8)
        return R,h,F,DX+1.20-d
    def door(t): return 1.45*sst(-.05,.42,t)*(1-sst(2.12,2.50,t))
else:
    om=Man(1.84,{MALE:1,YM+'maxmuscle-maxweight':1.},('hair_short02','shoes_shoes05')); O=seeing(Boxer(om,RATE,trunk=.75,sweat=.3))
    def comer(t):
        R,h=om.rest(); h=h+[0,-.012,0]; k=sst(.22,.42,t); F={}
        for S,q in(('Left',-1),('Right',1)): om.reach(R,h,S,(.08*q,om.X0[AT['LeftFoot']][1],q*.13),(2,.5,q*.2),leg=True)
        for b,g in(('Spine',.02),('Spine1',.03),('Spine2',.03)): om.turn(R,b,about([0,0,1],-.10+g*k*4))
        om.turn(R,'Neck',about([0,0,1],.32*k)); om.turn(R,'Head',about([0,0,1],.42*k)); 
        for S,q in(('Left',-1),('Right',1)): om.reach(R,h,S,(.34,1.16,q*.17) if S=='Right' else (.52,1.15,-.26),(-.25,.9,q*.6)); F[S]=(u(np.array([.45,.75,-q*.25])),.8)
        return R,h,F,DX+.62+.25*sst(.42,.7,t)
    def door(t): return 1.25*sst(-.02,.20,t)*(1-sst(.52,.66,t))
TU=about([0,1,0],math.pi); R,h,F,x=comer(0); settle(O,om,R,h,(TU,np.array([x,0,.02])),F)
for i in range(n*EV): R,h,F,x=comer(i/RATE); O.add(R,h,(TU,np.array([x,0,.02])),F)
for i in range(PRE-(len(O.F)-n*EV)): O.F.insert(0,O.F[0])
O.stage('c'); 
def each(i): dr.rotation_euler=(0,0,door(i/FPS)); bpy.context.view_layer.update()
each(0); lamp('SPOT',(-.6,2.9,-1.9),210,.10,(DX,.9,.2),spot=1.25,blend=.8); lamp('AREA',(1.6,2.9,2.0),12,1.2,(1.5,0,0)); lamp('AREA',(-1.5,2.6,-1.8),9,1.2,(.35,1.2,.1)); lamp('SPOT',(-.2,2.75,1.2),70,.15,(DX-.5,1.45,0),spot=.42,blend=.9)
eye((-1.50,.62,-.52),(DX,1.16,.03),31)
pics=None if mode=='all' else [int(v) for v in mode.split(',')]
take_shot('l2'+part_,n,list(L.o.values())+list(O.o.values())+DD,PRE,spp=14,each=each,full=lambda i:True,pics=pics); sheet('l2'+part_,C=4,W=480,step=1 if pics else 4)
