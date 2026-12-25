# the long man, first picture: he is to be weighed and measured. the pole is too short
from folk import *
n=55; mode=sys.argv[1] if len(sys.argv)>1 else 'all'; fresh(640,480,12); s=bpy.context.scene
P=plaster('wall',.46,.14); W0=-.42; box('wall',(W0-.1,0,-4),(W0,3.6,4),P); D=wood(.14); box('rail',(W0,1.02,-4),(W0+.02,1.07,4),D,.004); T=paint(.26,.45); box('low',(W0-.0,0,-4),(W0+.008,1.02,4),T); box('skirt',(W0,0,-4),(W0+.02,.13,4),D,.004); box('floor',(W0-.1,-.1,-4),(6,0,4),wood(.15,.6)); box('left',(W0,0,2.3),(6,3.6,2.4),P)
# the board with the marks: it ends at two metres
ink=Mat('ink',.015,.6); pap=paint(.72,.5); box('board',(W0+.008,.90,-.02),(W0+.030,2.095,.66),pap,.004); X=W0+.0315
for i in range(0,111): 
    y=.90+i*.01; l=.15 if i%10==0 else .09 if i%5==0 else .055; box('tick',(X-.002,y-.0012,.0),(X,y+.0012,.0+l),ink); 
    if i%10==0: box('line',(X-.002,y-.0010,.0),(X,y+.0010,.65),ink)
for v in range(100,201,10): words(str(v),.075,ink,(X+.001,v/100+.038,.52),(math.pi/2,0,math.pi/2),deep=.0004)
# the scale he stands on
en=paint(.50,.3); br=metal(.6,.25); dk=Mat('rubber',.03,.8); box('base',(-.30,0,-.28),(.34,.085,.26),en,.012); box('mat',(-.24,.085,-.23),(.29,.098,.21),dk,.004); PZ=-.355
box('post',(-.12,.0,PZ-.035),(-.04,1.36,PZ+.035),en,.01); box('head',(-.13,1.36,PZ-.05),(.0,1.43,PZ+.30),en,.01); tube('beam',[(-.02,1.50,PZ-.03),(-.02,1.50,PZ+.30)],.007,br); box('w1',(-.04,1.475,PZ+.17),(.0,1.525,PZ+.21),br,.004); tube('rod',[(-.08,1.36,PZ),(-.08,2.035,PZ)],.011,br); lathe('knob',[(0,.03),(.016,.02),(.018,.005),(.012,-.01),(0,-.01)],br,20,at=(-.08,2.04,PZ))
bar=bpy.data.objects.new('bar',None); link(bar); B=[box('slide',(-.105,-.03,PZ-.022),(-.055,.03,PZ+.022),br,.004),box('arm',(-.095,-.006,PZ),(-.065,.006,PZ+.27),br,.002),box('flat',(-.13,-.007,PZ+.10),(-.02,-.001,PZ+.34),br,.002)]
for o in B: o.parent=bar
# the long man himself: he stands as he was told to
m=longman(2.55); L=Boxer(m,RATE,gs=1.16,sweat=.35,trunk=.5,long_=.42); print('shoulders at',m.X0[AT['LeftArm']][1],'chin',m.X0[AT['Head']][1])
def stand(t):
    dip=sst(2.45,3.15,t); R,h=m.rest(); h=h+np.array([-.10+.03*dip,.098-.13*dip-.012,0]); F={}; br=.010*math.sin(t*2.2); [m.turn(R,bn,about([0,0,1],-(.05+br+.07*dip)/3)) for bn in('Spine','Spine1','Spine2')]; m.turn(R,'Neck',about([0,0,1],-.12-.10*sst(1.2,2.0,t))); X=m.fk(R,h)
    for S,q in(('Left',-1),('Right',1)): 
        hp=X[AT[S+'UpLeg']]; m.reach(R,h,S,(-.09,.098+m.X0[AT['LeftFoot']][1],q*.105),(2,.9,q*.2),leg=True); m.turn(R,S+'Foot',arc(R[AT[S+'Foot']]@(m.X0[AT[S+'ToeBase']]-m.X0[AT[S+'Foot']]),(.16,-.075,q*.05)))
        m.reach(R,h,S,(-.01+.10*dip,1.175-.10*dip+.006*math.sin(t*2.2+q),q*(.315-.10*dip)),(-.9,1.6,q*.70)); F[S]=(u(np.array([.16+.25*dip,-1.,-q*(.06+.20*dip)])),.8)
    return R,h,F
R,h,F=stand(0); settle(L,m,R,h,None,F); 
# the official: hat, double-breasted suit. his back to us
om=Man(1.58,{MALE:1,YM+'averagemuscle-maxweight':.55,YM+'averagemuscle-averageweight':.45},('outfit_toigo_male_double-breasted_suit','hat_fedora_cocked','hair_short04','shoes_shoes06')); O=Folk(om,{'outfit_toigo_male_double-breasted_suit':.55,'hat_fedora_cocked':.75}); OX=np.array([.46,0,-.56]); TU=about([0,1,0],math.pi-.50)
OFF=2.55; DROP=2.0
def official(t):
    R,h=om.rest(); up=sst(1.35,2.05,t); push=sst(.05,1.0,t); jolt=.012*math.exp(-((t-1.06)/.05)**2)
    h=h+np.array([-.03*up,-.012*up,0]); 
    for bn,k in(('Spine',.3),('Spine1',.35),('Spine2',.35)): m_=k*(.06-.34*up); om.turn(R,bn,about([0,0,1],-m_))
    om.turn(R,'Neck',about([0,0,1],.10+.34*up-.12*(1-push))); om.turn(R,'Head',about([0,0,1],.05+.42*up)); X=om.fk(R,h)
    for S,q in(('Left',-1),('Right',1)): om.reach(R,h,S,(-.02-.03*up,om.X0[AT['LeftFoot']][1],q*.12),(2,.5,q*.2),leg=True); om.turn(R,S+'Foot',arc(R[AT[S+'Foot']]@(om.X0[AT[S+'ToeBase']]-om.X0[AT[S+'Foot']]),(.13,-.055,q*.05)))
    y=barY(t); hand=TU.T@(np.array([-.05,y-.02,PZ-.01])-OX); let=sst(1.75,2.1,t); down_=np.array([.10,.86,-.30]); hand=hand*(1-let)+down_*let; hand=hand-u(hand-om.fk(R,h)[AT['LeftArm']])*.10; om.reach(R,h,'Left',hand,(-.3,.7,-.7)); 
    om.reach(R,h,'Right',(.23,1.02,.10),(-.25,.75,.55)); 
    for S,q in(('Left',-1),('Right',1)): # fingers round what they hold
        X=om.fk(R,h); y_=u(X[AT[S+'F1']]-X[AT[S+'Hand']]); t_=u(X[AT[S+'T1']]-X[AT[S+'F1']]); t_=u(t_-y_*(t_@y_)); 
        for b_,k in(('F1',.7),('F2',1.0),('F3',.7)): om.turn(R,S+b_,about(t_,q*k*(1-.55*let*(S=='Left'))))
    return R,h
def barY(t): k=sst(.0,1.0,t); return 1.60+.385*k+.004*math.sin(t*60)*math.exp(-((t-1.05)/.07)**2)
PRE=len(L.F)
for i in range(PRE): O.add(*official(0),(TU,OX))
for i in range(n*EV): t=i/RATE; L.add(*stand(t)[:2],None,F); O.add(*official(t),(TU,OX))
L.stage('l1'); 
# the hat: on his head until it falls
hat='hat_fedora_cocked'; O.stage('o'); s.frame_end=len(L.F); ho=O.o[hat]; q=om.parts[hat]; f0=PRE+int(DROP*RATE); P0=[]
def hat_at(i): R,h,mv=O.F[i]; return om.skin_(R,om.fk(R,h),hat)@mv[0].T+mv[1]
H0=hat_at(f0); H1=hat_at(f0-3); c0=H0.mean(0); v0=(c0-H1.mean(0))/(3/RATE)+np.array([.55,.35,-.10]); P_=[]; ax=u(np.array([-.12,0,1.])); LOW=(H0-c0)[:,1].min()
def fall(t):
    a=-5.6*t; Q=about(ax,-a*1.0); y=c0[1]+v0[1]*t-4.9*t*t; return Q,np.array([c0[0]+v0[0]*t,y,c0[2]+v0[2]*t])
land=None
for i in range(len(O.F)):
    if i<=f0: P_.append(hat_at(i)); continue
    t=(i-f0)/RATE; Q,c=fall(t); A=(H0-c0)@Q.T; 
    if land is None and c[1]+A[:,1].min()<=.0: land=t; print('the hat is down after',round(DROP+t,2)); LQ=Q; Lc=c.copy()
    if land is not None:
        w=t-land; # it lands on its brim, tips over and lies down, rocking
        ang=math.atan2(*(LQ@np.array([0,1,0]))[[0,1]]); want=math.pi if abs(ang)>math.pi/2 else 0.; e_=math.exp(-w*7)*math.cos(w*17); Q2=about(ax,-(0)) ; tilt=(ang-want*np.sign(ang if ang else 1))*e_; Q=about([0,0,1],-(want*np.sign(ang if ang else 1)+tilt)); A=(H0-c0)@Q.T; c=np.array([Lc[0]+.16*(1-math.exp(-w*4)),-A[:,1].min(),Lc[2]-.02*(1-math.exp(-w*4))])
    P_.append(A+c)
ho.modifiers.remove(ho.modifiers['play']); play(ho,P_,'ohat2')
# a board to write on, in his other hand
cb=box('clip',(-.11,-.15,-.004),(.11,.15,.004),wood(.25),.003); pp=box('sheet',(-.10,-.14,-.0055),(.10,.12,-.004),Mat('sh',.8,.8)); pp.parent=cb
from mathutils import Matrix
def each(i):
    t=i/FPS; bar.location=(0,0,barY(t)); f=PRE+i*EV; R,h,mv=O.F[min(f,len(O.F)-1)]; X=om.fk(R,h)@mv[0].T+mv[1]; H_=X[AT['RightHand']]; F1=X[AT['RightF1']]; y=u(F1-H_); p=H_+y*.10+np.array([0,.03,0]); zz=u(mv[0]@np.array([.75,.66,0])); xx=u(np.cross([0,1,0],zz)); yy=np.cross(zz,xx); M=np.stack([bx(xx),bx(yy)*1.,bx(zz)],1); M=np.stack([bx(xx),bx(-zz),bx(yy)],1); cb.matrix_world=Matrix([[*M[k],float(bx(p)[k])] for k in range(3)]+[[0,0,0,1]]); bpy.context.view_layer.update()
each(0); lamp('SPOT',(2.5,3.5,1.5),620,.12,(-.1,1.25,-.02),spot=.98,blend=.85); lamp('AREA',(3.0,2.2,-2.6),16,1.8,(0,1.2,0)); lamp('AREA',(1.5,3.4,-1.),14,1.8,(0,1.0,0))
eye((3.30,1.12,.16),(0,1.030,-.10),33.5)
pics=None if mode=='all' else [int(v) for v in mode.split(',')]
take_shot('l1',n,list(L.o.values())+list(O.o.values())+B+[cb,pp],PRE,spp=14,each=each,full=lambda i:False,pics=pics); sheet('l1',C=4,W=480,step=1 if pics else 4)
