# guard, fourth picture: he holds his daughter, and he still has the gloves on
from wrap import *
from mathutils import Matrix
n=52; mode=sys.argv[1] if len(sys.argv)>1 else 'all'; fresh(640,480,14); s=bpy.context.scene
# the room behind him: a wall, a window with a thin curtain, all of it out of focus
P=plaster('wall',.40,.12); W0=-1.35; box('wall',(W0-.1,0,-3),(W0,3.2,.22),P); box('wall',(W0-.1,0,1.42),(W0,3.2,3),P); box('wall',(W0-.1,0,.2),(W0,.98,1.44),P); box('wall',(W0-.1,2.35,.2),(W0,3.2,1.44),P); w=wood(.5); 
for a,b in(((W0-.08,.98,.22),(W0+.02,1.03,1.42)),((W0-.06,1.03,.79),(W0-.02,2.35,.85)),((W0-.06,1.70,.22),(W0-.02,1.74,1.42)),((W0-.06,1.03,.22),(W0-.02,2.35,.28)),((W0-.06,1.03,1.36),(W0-.02,2.35,1.42))): box('fr',a,b,w,.004)
box('sky',(W0-.5,.6,-.2),(W0-.45,2.8,1.9),Mat('sky',.9,.9).glow(3.2,light=True)); cu=Mat('curtain',.85,.9); cu.p.inputs['Transmission Weight'].default_value=.0; T=np.linspace(0,1,120); V=[(W0+.05+.018*math.sin(q*70)+.01*math.sin(q*31+j),2.42-j*1.42,.14+q*.52) for j in(0,1) for q in T]; tr=cu.node('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(.8,.8,.8,1); mx=cu.node('ShaderNodeMixShader'); mx.inputs[0].default_value=.55; cu.L(cu.p.outputs[0],mx.inputs[1]); cu.L(tr.outputs[0],mx.inputs[2]); cu.L(mx.outputs[0],cu.t.nodes['Material Output'].inputs[0]); mesh('curtain',np.array(V),[(i,i+1,120+i+1,120+i) for i in range(119)],cu)
box('floor',(W0-.1,-.1,-3),(1.,0,3),terrazzo(.25)); box('skirt',(W0,0,-3),(W0+.015,.12,3),wood(.10))
# ---- the father
m=Man(1.73,FIGHTER,()); b=Boxer(m,RATE,gs=1.0,dye=.055,sweat=.35)
def breath(t): return math.sin(t*2*math.pi*.33)
def near(t): return sst(.05,1.05,t)
def father(t):
    R,h=m.rest(); br=breath(t); q=.10+.012*br
    for bn in('Spine','Spine1','Spine2'): m.turn(R,bn,about([0,0,1],-q/3))
    m.turn(R,'Neck',about([0,0,1],-.45)); m.turn(R,'LeftShoulder',about([1,0,0],-.05)); F={}
    lift=.004*br; m.reach(R,h,'Left',(.262,1.052+lift,-.035),(-.12,.90,-.62)); F['Left']=(u(np.array([.10,.03,1.])),.9)
    k=near(t); a=np.array([.225,1.470,.265]); c=np.array([.283,1.336,.076]); p=a*(1-k)+c*k+np.array([0,.006*br+.012*sst(2.1,2.7,t)*0,0]); m.reach(R,h,'Right',p,(.05,1.05,.62)); F['Right']=(u(np.array([.20,-.55,-.80])*(1-k)+np.array([.13,-.30,-.95])*k),.9); return R,h,F
# ---- the daughter
bm=newborn(); z=np.load('/home/claude/film/src/baby/wrap.npz'); yb=u([0,.10,-1.]); xb=u([.60,.80,0]); xb=u(xb-yb*(xb@yb)); zb=np.cross(xb,yb); Q=np.stack([xb,yb,zb],1); C0=np.array([.238,1.182,-.050]); M0=np.array([.02,.31,0.])
lin=Mat('linen',.74,.95,sheen=.3); lin.bump(lin.noise(900,2),.08,.0006); e=bpy.data.objects.new('bundle',None); link(e); bund=[]
for k in '12': o=mesh('w'+k,z['V'+k],z['F'+k].tolist(),lin,sub=1); fixn(o); q=o.modifiers.new('t','SOLIDIFY'); q.thickness=.0022; q.offset=1; o.modifiers.move(1,0); bund.append(o)
TOUCH=np.array([.390,1.262,-.086]); PALM=float(os.environ.get('PALM','.5'))
def small(t):
    k=sst(1.10,1.72,t); w=.10*math.sin(t*2.3+.6)*(1-k)+.05*math.sin(t*3.1)*k; R,h=lying(bm,min(1.,max(0,k+.03*w)),.66+.08*sst(.6,1.8,t),Q.T@(TOUCH-C0)+M0,PALM*k); 
    # the fingers open on the way and close a little on the leather
    o_=math.sin(math.pi*min(1,max(0,(t-1.0)/.8))); X=bm.fk(R,h); y=u(X[AT['LeftF1']]-X[AT['LeftHand']]); q=u(X[AT['LeftT1']]-X[AT['LeftF1']]); q=u(q-y*(q@y))
    for bn,kk in(('LeftF1',.30),('LeftF2',.5),('LeftF3',.4)): bm.turn(R,bn,about(q,(o_*.9-.35*k)*kk))
    return R,h
n0=40; R,h,F=father(0); settle(b,m,R,h,None,F,n0); PRE=len(b.F); KP=[]
for i in range(n*EV): t=i/RATE; R,h,F=father(t); b.add(R,h,None,F)
b.stage('g4',cloth=False); s.frame_end=len(b.F); 
for i in range(PRE+n*EV): R,h=small(max(0,(i-PRE)/RATE)); KP.append(bm.skin_(R,bm.fk(R,h)))
q=bm.parts['body']; hd=only(bm); kp=~hd[q['F']].any(1); ob=mesh('girl',KP[0],q['F'][kp],babyskin(bm),uv=(q['T'],q['FT'][kp],q['F'][kp])); down(bm,ob); play(ob,KP,'girl'); d=ob.modifiers.new('s','SUBSURF'); d.levels=0; d.render_levels=1; bund.append(ob)
for o in bund: o.parent=e
def each(i):
    t=i/FPS; p=C0+np.array([0,.0045*breath(t),0])-Q@M0; M=np.stack([bx(Q@np.array(v,float)) for v in((1,0,0),(0,0,-1),(0,1,0))],1); e.matrix_world=Matrix([[*M[k],float(bx(p)[k])] for k in range(3)]+[[0,0,0,1]]); bpy.context.view_layer.update()
each(0); lamp('AREA',(1.15,2.25,1.35),40,.9,(.22,1.2,-.05)); lamp('AREA',(-.9,1.9,.85),30,.8,(.2,1.25,0)); lamp('AREA',(1.3,2.0,-1.1),13,.7,(.25,1.2,-.15))
eye((1.10,1.44,-.035),(.25,1.196,-.024),46,3.2,.86)
X=m.fk(*father(1.8)[:2]); print('gloves at',np.round(X[AT['LeftHand']],3),np.round(X[AT['RightHand']],3)); R,h=small(2.); print('her hand',np.round(C0+Q@(bm.fk(R,h)[AT['LeftF2']]-M0),3))
if mode.startswith('test'):
    for i in [int(v) for v in mode[4:].split(',')]: step_to(1+PRE+i*EV); each(i); picture('/home/claude/film/t%02d.png'%i,14,(.42,.92,.36,.86),np.zeros((480,640),np.float32))
    sys.exit()
pics=None if mode=='all' else [int(v) for v in mode.split(',')]
take_shot('g4',n,list(b.o.values())+bund,PRE,spp=10,each=each,full=lambda i:True,pics=pics); sheet('g4',C=4,W=480,step=1 if pics else 4)
