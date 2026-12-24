# the long man, third and fourth picture: alone in the ring; then from behind the people who came to see, who are fewer and fewer
from folk import *
part_=sys.argv[1]; mode=sys.argv[2] if len(sys.argv)>2 else 'all'; n={'a':30,'b':28}[part_]; fresh(640,480,12); s=bpy.context.scene; rng=np.random.default_rng(6)
RY=1.0; HW=2.55; CAN=plaster('canvas',.62,.16); D=wood(.10); 
box('canvas',(-HW-.35,RY-.05,-HW-.35),(HW+.35,RY,HW+.35),CAN,.02); ap=Mat('apron',.07,.95); V=[];F=[]; q=np.linspace(-1,1,90)
for k,(ax,sg) in enumerate((('x',1),('x',-1),('z',1),('z',-1))):
    o=len(V); 
    for j in(0,1):
        for u_ in q: w=(HW+.33+.025*math.sin(u_*70)*(j)+.012*math.sin(u_*31)); p=(sg*w,RY-.045-j*.93,u_*(HW+.33)) if ax=='x' else (u_*(HW+.33),RY-.045-j*.93,sg*w); V.append(p)
    F+=[(o+i,o+i+1,o+90+i+1,o+90+i) for i in range(89)]
mesh('apron',np.array(V),F,ap)
for sx in(-1,1):
    for sz in(-1,1): lathe('post',[(.05,0),(.05,RY+1.42),(.035,RY+1.45),(0,RY+1.46)],metal(.4,.4),20,at=(sx*(HW+.18),0,sz*(HW+.18))); lathe('pad',[(0,RY+.18),(.075,RY+.19),(.085,RY+.24),(.085,RY+1.34),(.07,RY+1.39),(0,RY+1.40)],leather(.30 if sx*sz>0 else .08),24,at=(sx*(HW+.06),0,sz*(HW+.06)))
rp=Mat('rope',.66,.85)
for i,y in enumerate((.42,.72,1.02,1.30)):
    for a,b in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))): t=np.linspace(0,1,24)[:,None]; A_=np.array([a[0]*HW,RY+y,a[1]*HW]); B_=np.array([b[0]*HW,RY+y,b[1]*HW]); tube('rope',A_*(1-t)+B_*t-np.array([0,1,0])*.035*4*t*(1-t),.0165,rp,12)
box('floor',(-9,-.1,-9),(12,0,9),concrete(.16)); W=plaster('hall',.22,.10); box('back',(-6.3,0,-9),(-6.2,6.5,9),W); box('sideL',(-7,0,-6.6),(12,6.5,-6.5),W); box('sideR',(-7,0,6.5),(12,6.5,6.6),W)
bn=Mat('banner',.42,.9); box('ban',(-6.19,4.0,-2.5),(-6.17,4.85,2.5),bn); words('전국 신인 권투 대회',.46,Mat('ink',.02,.7),(-6.16,4.42,0),(math.pi/2,0,math.pi/2),deep=.0005)
def hanging(at,power,r=.24,glow=24,size=.05,top=6.2,cone=0):
    en=Mat('enamel',.05,.35,coat=.3); e=bpy.data.objects.new('hang',None); link(e); e.location=bx((at[0],top,at[2])); d=at[1]-top; L_=[lathe('shade',[(.03,d+.20),(.05,d+.19),(r*.96,d+.02),(r,d),(r*.94,d+.004),(.045,d+.18)],en,40),lathe('in',[(r*.93,d+.012),(.04,d+.165)],Mat('white',.85,.6),40),tube('cord',[(0,0,0),(0,d+.19,0)],.006,Mat('cord',.02,.7))]; hot=Mat('hot',1,.5).glow(glow); b=lathe('bulb',[(max(.0005,.042*np.sin(t)),d+.055+.05*np.cos(t)) for t in np.linspace(0,np.pi,12)],hot,20); b.visible_shadow=False; l=lamp('POINT',(0,d+.045,0),power,size)
    for o in L_+[b,l]: o.parent=e
    return dict(e=e,l=l,hot=hot,power=power,glow=glow,obj=L_+[b],d=d)
def switch(h,k): h['l'].data.energy=h['power']*k; h['hot'].p.inputs['Emission Strength'].default_value=h['glow']*k; 
LAMP=(.40,RY+2.03,.56) if part_=='b' else (.78,RY+2.04,.80); big=hanging(LAMP,400 if part_=='b' else 360,.27,40,.05)
# the dust in its light: a cone that is only seen a little, more where one looks through more of it
hz=Mat('haze',1,1); T_=hz.t; tr=hz.node('ShaderNodeBsdfTransparent'); em=hz.node('ShaderNodeEmission'); ad=hz.node('ShaderNodeAddShader'); lw=hz.node('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; f=hz.math('POWER',hz.math('SUBTRACT',1.,lw.outputs['Facing']),2.2); sep=hz.node('ShaderNodeSeparateXYZ'); hz.L(hz.coord(),sep.inputs[0]); fall=hz.ramp(sep.outputs[2],-1.95,-.05,.0,1.); hz.L(hz.math('MULTIPLY',hz.math('MULTIPLY',f,fall),.17),em.inputs[1]); hz.L(tr.outputs[0],ad.inputs[0]); hz.L(em.outputs[0],ad.inputs[1]); hz.L(ad.outputs[0],T_.nodes['Material Output'].inputs[0]); co=lathe('haze',[(.25,.0),(1.62,-1.95)],hz,64,at=(0,0,0)); co.location=bx(LAMP); co.visible_shadow=False; co.visible_diffuse=False; co.visible_glossy=False
# he
m=longman(2.55); L=Boxer(m,RATE,gs=1.16,sweat=.45,trunk=.5,long_=.42)
def alone(t):
    R,h=m.rest(); sh=.02*math.sin(t*1.3); h=h+np.array([0,RY-.012,sh*.6]); F={}; br_=.012*math.sin(t*2.1); [m.turn(R,b,about([0,0,1],-(.07+br_)/3)) for b in('Spine','Spine1','Spine2')]; up=sst(.30,.72,t)*(1-sst(1.30,1.75,t)); hit=sum(math.exp(-((t-a)/.06)**2) for a in(.88,1.14)); look=.55*(sst(1.3,1.8,t))
    m.turn(R,'Neck',about([0,0,1],-.12)); m.turn(R,'Head',about([0,1,0],look)); X=m.fk(R,h)
    for S,q in(('Left',-1),('Right',1)):
        m.reach(R,h,S,(-.02+.10*(q<0),RY+m.X0[AT['LeftFoot']][1],q*.21),(2,RY+.9,q*.35),leg=True); m.turn(R,S+'Foot',arc(R[AT[S+'Foot']]@(m.X0[AT[S+'ToeBase']]-m.X0[AT[S+'Foot']]),(.16,-.075,q*.06)))
        a=np.array([.07,RY+1.15,q*.35]); b_=np.array([.40,RY+1.62,q*(.225-.070*hit)]); m.reach(R,h,S,a*(1-up)+b_*up,(-.7,RY+1.4,q*(.75+.2*up))); F[S]=(u(np.array([.14,-1.,-q*.05])*(1-up)+np.array([.25,.55,-q*.60])*up),.85)
    return R,h,F
TU=(about([0,1,0],.10),np.array([0,0,0.])); R,h,F=alone(0); settle(L,m,R,h,TU,F); PRE=len(L.F); tt=lambda i: i/RATE if part_=='a' else 2.6+i/RATE
STEP=EV if part_=='a' else EV*2
for i in range(n*STEP): R,h,F=alone(tt(i)); L.add(R,h,TU,F)
L.stage('l'); s.frame_end=len(L.F)
if part_=='a':
    lamp('AREA',(4,5,-4),30,2.5,(0,RY+1,0)); eye((5.0,RY+.98,-1.45),(0,RY+1.045,.10),50,2.8,5.0)
    def each(i): t=i/FPS; a=.045*math.sin(t*1.9+.5); big['e'].rotation_euler=(a,a*.4,0); co.rotation_euler=(a,a*.4,0); d=bx(np.array(LAMP)); co.location=(d[0]+big['d']*math.sin(a*.4),d[1]-big['d']*math.sin(a),d[2])
    mv=list(L.o.values())+big['obj']+[co]; each(0)
else:
    # the people. a few are made, and sit there many times
    FEM='macrodetails/asian-female-young'; W1='outfit_toigo_male_double-breasted_suit'; W2='outfit_male_elegantsuit01'; base={MALE:1,YM+'averagemuscle-averageweight':1}; fat={MALE:1,YM+'averagemuscle-maxweight':1}; KIND=[(1.70,base,(W1,'hat_fedora01'),.5),(1.66,fat,(W2,'hat_fedora_cocked','hair_short04'),.45),(1.74,base,(W2,'hair_short02'),.6),(1.68,base,('outfit_male_casualsuit05','hair_short04'),.8),(1.64,fat,(W1,'hair_short01'),.4),(1.72,base,(W2,'hat_fedora01'),.75)]; CH=wood(.16); SEAT=.45; TEMPL=[]
    for k,(tall,sh,wear,tone) in enumerate(KIND):
        p=Man(tall,sh,wear); fo=Folk(p,{w_:tone for w_ in wear if not w_.startswith('hair')}); R,h=p.rest(); h=np.array([0,SEAT+.115,0]); r_=np.random.default_rng(k); 
        for b in('Spine','Spine1','Spine2'): p.turn(R,b,about([0,0,1],-(.10+.14*r_.random())/3))
        p.turn(R,'Neck',about([0,0,1],.05*r_.normal())); p.turn(R,'Head',about([0,1,0],.18*r_.normal())); X=p.fk(R,h)
        for S,q in(('Left',-1),('Right',1)): p.reach(R,h,S,(.44,p.X0[AT['LeftFoot']][1],q*.13),(1.1,.9,q*.22),leg=True); p.reach(R,h,S,(.33,.60,q*.13),(-.15,.62,q*.5))
        fo.add(R,h); fo.stage('p%d'%k); TEMPL.append(list(fo.o.values())); [setattr(o,'hide_render',True) for o in fo.o.values()]
    def chair(e):
        q=[]; 
        for z in(-.19,.19): q+=[box('cl',(-.21,0,z-.012),(-.18,.86,z+.012),CH,.004),box('cl',(.17,0,z-.012),(.20,.44,z+.012),CH,.004)]
        q+=[box('cs',(-.21,.435,-.20),(.21,.455,.20),CH,.005),box('cb',(-.215,.62,-.20),(-.195,.82,.20),CH,.005)]; 
        for o in q: o.parent=e
        return q
    P_=[]; EY=np.array([9.4,1.92,.55]); 
    for r_,x in enumerate((6.9,5.9,4.95)):
        for c_ in range(8 if r_ else 7):
            z=(c_-(3.5 if r_ else 3))*.68+.55+rng.normal(0,.03); e=bpy.data.objects.new('seat',None); link(e); e.location=bx((x+rng.normal(0,.04),0,z)); e.rotation_euler=(0,0,math.pi+rng.normal(0,.05)); chair(e); g=bpy.data.objects.new('one',None); link(g); g.parent=e; k=int(rng.integers(len(TEMPL))); sc=rng.uniform(.95,1.04); g.scale=(sc,)*3; L_=[]
            for o in TEMPL[k]: c=o.copy(); c.hide_render=False; link(c); c.parent=g; L_.append(c)
            P_.append(dict(g=g,o=L_,row=r_,c=c_,ph=rng.uniform(0,6.28)))
    side=[hanging((x,3.55,z),70,.19,22,.04) for x,z in((6.2,-1.9),(6.2,3.0),(1.2,-4.6),(1.2,5.0))]; order=rng.permutation(len(P_)); keep_=[i for i,p in enumerate(P_) if p['row']==1 and p['c']==3][0]; order=[i for i in order if i!=keep_]+[keep_]
    S_=[(0,len(P_),4),(5,13,4),(9,6,3),(12,2,2),(15,1,1),(18,0,0)]; OFF=23; moon=lamp('AREA',(-2.5,6.3,-6.0),16,2.2,(-5.5,2.4,0))
    def each(i):
        st=[q for q in S_ if q[0]<=i][-1]; left=set(order[len(P_)-st[1]:]); t=i*2/FPS
        for k,p in enumerate(P_):
            for o in p['o']: o.hide_render=k not in left
            p['g'].rotation_euler=(.018*math.sin(t*2.1+p['ph']),.014*math.sin(t*1.7+p['ph']*2),.05*math.sin(t*1.1+p['ph']*3))
        for k,h_ in enumerate(side): switch(h_,1. if k<st[2] else 0.)
        on=1. if i<OFF else 0.; switch(big,on); co.hide_render=on<.5; a=.03*math.sin(t*1.9); big['e'].rotation_euler=(a,0,0)
    each(0); eye(EY,(0,2.05,.10),37,4.,7.)
    mv=[]
pics=None if mode=='all' else [int(v) for v in mode.split(',')]
if part_=='b': EV2=EV; import shoot; shoot.EV=STEP
take_shot('l3'+part_,n,mv,PRE,spp=11 if part_=='a' else 24,each=each,full=(lambda i:False) if part_=='a' else (lambda i:True),pics=pics); sheet('l3'+part_,C=4,W=480,step=1 if pics else 3)
