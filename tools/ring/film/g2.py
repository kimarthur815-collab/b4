# guard, second picture: the telephone. gloves cannot hold a receiver very well
from shoot import *
part_=sys.argv[1]; mode=sys.argv[2] if len(sys.argv)>2 else 'all'; fresh(640,480,12); s=bpy.context.scene
P=plaster('wall',.42,.14); D=wood(.14); W0=-.0
box('wall',(-1.6,.0,-.1),(1.6,3,W0),P)
T=tiles(Mat('tile',.6,.2),(.15,.15),.005,'xz',.60,.14,.06); box('tilew',(-1.6,0,-.1),(1.6,1.02,.006),T); box('rail',(-1.6,1.02,0),(1.6,1.055,.022),D,.004)
# a shelf with the telephone on it
box('shelf',(-.24,1.20,0),(.24,1.225,.27),D,.005); 
for x in(-.17,.17): box('br',(x-.012,1.06,0),(x+.012,1.20,.018),D,.003); box('br',(x-.012,1.165,0),(x+.012,1.20,.20),D,.003)
bak=Mat('bakelite',.012,.16,spec=.6,coat=.5); bak.rough(bak.ramp(bak.noise(30,5,.6),.3,.75,.10,.32)); ch=metal(.7,.18); Y=1.225
def rr(a,b,r,n=8): # a square with round corners
    q=[]; 
    for cx,cz,t0 in((a-r,b-r,0),(-a+r,b-r,.5),(-a+r,-b+r,1.),(a-r,-b+r,1.5)):
        for i in range(n+1): t=(t0+.5*i/n)*np.pi; q.append((cx+r*np.cos(t),cz+r*np.sin(t)))
    return np.array(q)
def loft(name,rings,mat,cap=True,sub=0):
    n=len(rings[0]); V=np.concatenate(rings); F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)]; 
    if cap: F+=[list(range(n))[::-1],[(len(rings)-1)*n+i for i in range(n)]]
    return fixn(mesh(name,V,F,mat,sub=sub))
R=[]; 
for y,a,b,z0,r in((.0,.112,.108,.130,.030),(.012,.112,.108,.130,.030),(.022,.106,.103,.128,.034),(.060,.098,.092,.120,.036),(.092,.088,.066,.098,.034),(.108,.082,.050,.086,.030),(.114,.074,.042,.084,.028)): q=rr(a,b,r); R.append(np.c_[q[:,0],np.full(len(q),Y+y),z0+q[:,1]])
loft('phone',R,bak)
# the dial lies on the slope
from mathutils import Matrix,Vector; ang=math.radians(33); dc=np.array([0,Y+.066,.196]); dn=np.array([0,math.cos(ang),math.sin(ang)]); du=np.array([0,-math.sin(ang)*-1,-math.cos(ang)*1]); du=np.cross(dn,[1,0,0])*-1; dr=np.array([1.,0,0])
def disc(name,prof,mat,c=dc,n=48,holes=False):
    a=np.arange(n)/n*2*np.pi; V=np.concatenate([c+dn*h+r*(np.cos(a)[:,None]*dr+np.sin(a)[:,None]*du) for r,h in prof]); F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]; return fixn(mesh(name,V,F,mat))
disc('ringd',[(.058,-.010),(.060,.004),(.056,.007),(.052,.004)],bak); disc('numbers',[(.052,.0035),(.0005,.0035)],Mat('cream',.62,.45)); 
ink=Mat('ink',.01,.6)
for i in range(10): 
    t=math.radians(62+i*28); c=dc+dn*.0085+.0385*(math.cos(t)*dr+math.sin(t)*du); disc('hole',[(.0088,.0),(.0095,.0022),(.0075,.0022),(.0068,-.001)],ch,c,20); o=words(str((i+1)%10),.012,ink,c-dn*.0042); M=np.stack([bx(dr),bx(du),bx(dn)],1); o.matrix_world=Matrix([[*M[k],float(bx(c-dn*.0042)[k])] for k in range(3)]+[[0,0,0,1]])
disc('wheel',[(.051,.007),(.0515,.0085),(.049,.0095),(.0295,.0095),(.0285,.0085)],Mat('clear',.03,.1,spec=.6,coat=.4)) if False else None; disc('hub',[(.027,.006),(.026,.012),(.004,.0135),(.0005,.0135)],ch); disc('rim',[(.0525,.005),(.0535,.009),(.0505,.0105),(.0495,.008)],ch); box('stop',(.030,Y+.046,.236),(.046,Y+.050,.250),ch,.001)
# the cradle
for x in(-.058,.058): 
    for z in(.062,.106): lathe('prong',[(0,.0),(.008,0),(.0075,.034),(.005,.040),(0,.042)],bak,16,at=(x,Y+.108,z))
def handset():
    e=bpy.data.objects.new('handset',None); link(e); t=np.linspace(-1,1,22); H=[]
    for q in t: r=rr(.0115+.003*abs(q)**3,.0125+.003*abs(q)**3,.006,4); H.append(np.c_[np.full(len(r),q*.078)+0*r[:,0],.030-.020*abs(q)**2.4+r[:,0],r[:,1]])
    L=[loft('grip',H,bak,sub=1)]
    for x,k in((-.088,1),(.088,1)): o=lathe('cup',[(0,.020),(.012,.019),(.021,.010),(.0275,-.006),(.0285,-.016),(.026,-.020),(.0245,-.020),(.022,-.0165),(0,-.0165)],bak,36,at=(0,0,0)); o.location=bx((x,.004,0)); o.rotation_euler=(0,(-.22 if x<0 else .22),0); L.append(o)
    for o in L: o.parent=e
    return e
hs=handset(); HOME=np.array([0,Y+.150,.084])
def put(e,p,R3): M=np.stack([bx(R3@np.array(v)) for v in((1,0,0),(0,0,-1),(0,1,0))],1); e.matrix_world=Matrix([[*M[k],float(bx(p)[k])] for k in range(3)]+[[0,0,0,1]])
cordm=Mat('cordm',.015,.4); cur=tube('coil',np.zeros((760,3)),.0021,cordm,8)
def cord(a,b,slack,sw=0.):
    """a coil from the telephone to the receiver, hanging"""
    k=np.linspace(0,1,760); d=b-a; l=np.linalg.norm(d); mid=a[None]*(1-k)[:,None]+b[None]*k[:,None]; sag=max(slack-l,0)*.62; mid[:,1]-=sag*4*k*(1-k); mid[:,0]+=sw*4*k*(1-k); T=np.gradient(mid,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); ref=np.array([0,0,1.]); X=np.cross(T,ref); X/=np.maximum(np.linalg.norm(X,axis=1,keepdims=True),1e-6); Z=np.cross(T,X); w=k*2*np.pi*46; r=.0075*np.minimum(1,np.minimum(k,1-k)*24); P=mid+(X*np.cos(w)[:,None]+Z*np.sin(w)[:,None])*r[:,None]; cur.data.splines[0].points.foreach_set('co',np.c_[bx(P),np.ones(len(P))].astype(np.float32).ravel()); cur.data.update_tag()
ROOT=np.array([-.108,Y+.022,.150]); lampA=lamp('SPOT',(.75,2.35,1.55),150,.05,(0,1.28,.08),spot=.72,blend=.7); lamp('AREA',(-1.6,1.9,1.7),14,1.6,(0,1.2,0))
# a notice on the wall
pap=Mat('paper',.62,.8); box('note',(-.47,1.42,0),(-.30,1.66,.002),pap); 
for i,t in enumerate(('통화는','짧게')): words(t,.052,ink,(-.385,1.575-i*.07,.003),(math.pi/2,0,0),deep=.0003)
m=Man(1.73,FIGHTER,()); b=Boxer(m,RATE,gs=1.0,dye=.055)
rot=lambda ax,a:about(ax,a)
if part_=='a':
    n=29; ring=lambda t:1. if t<.95 else 0.
    TURN=about([0,1,0],math.pi*.93); PL=np.array([.735,0,.36]); inn=lambda p,t=9.:TURN.T@(np.asarray(p)-PL-np.array([come(t),0,0])); come=lambda t:1.05*(1-sst(.12,.62,t))
    def hold(t): # where the receiver is
        k=sst(1.10,1.72,t); r=ring(t); sh=r*np.array([.0012*math.sin(t*190),.0016*abs(math.sin(t*171)),0]); return HOME+sh+np.array([.52*k**1.3,.30*math.sin(k*1.9)*1.0,.16*k]), rot([0,0,1],r*.018*math.sin(t*181)+.12*sst(1.02,1.16,t)+.75*k)
    def man(t):
        R,h=m.rest(); h=np.array([0,h[1]-.02,0]); lean=.42*(1-.55*sst(1.1,1.7,t)); 
        for bn in('Spine','Spine1','Spine2'): m.turn(R,bn,about([0,0,1],-lean/3))
        p,Q=hold(t); k=sst(.50,.98,t); F={}
        for S,q in(('Left',-1),('Right',1)): # his left is the one on the left end of the receiver, near us
            e=-1 if S=='Right' else 1; tgt=p+Q@np.array([-.040+.0*q,-.012,0])+np.array([.085,-.055,.062*e+.0]); away=np.array([.42,1.02,.36+.20*e]); away=away+np.array([come(t),0,0]); w=away*(1-k)+tgt*k; m.reach(R,h,S,inn(w,t),inn(w,t)+np.array([-.25,-.42,q*.20])); F[S]=(u(TURN.T@np.array([-.80,.42,-.42*e])),.85)
        return R,h,F
else:
    n=15; Lc=.40
    def hold(t): th=.55*math.cos(t*2*math.pi/1.30-.35)*math.exp(-t*.35); d=np.array([math.sin(th),-math.cos(th),0]); top=np.array([-.13,Y+.01,.292]); p=top+d*(Lc+.105); return p,rot([0,0,1],th*1.15+math.pi/2)@rot([1,0,0],.35*math.sin(t*3.1))
if part_=='a':
    MV=lambda t:(TURN,PL+np.array([come(t),0,0])); R,h,F=man(0); settle(b,m,R,h,MV(0),F); PRE=len(b.F)
    for i in range(n*EV): R,h,F=man(i/RATE); b.add(R,h,MV(i/RATE),F)
    b.stage('g2',cloth=False); s.frame_end=len(b.F)
    for k in list(b.o):
        if k not in('body','Left','Right'): b.o[k].hide_render=True; del b.o[k]
    b.o['body'].visible_camera=True
def each(i):
    t=i/FPS; p,Q=hold(t); put(hs,p,Q); bot=p+Q@np.array([-.088,-.012,0]); 
    if part_=='a': cord(ROOT,bot,.42)
    else: top=np.array([-.13,Y+.006,.285]); d=bot-top; cord(top,p+Q@np.array([-.085,.0,0]),Lc*.92)
    bpy.context.view_layer.update()
each(0)
if part_=='a': eye((-.10,1.50,1.10),(.015,1.345,.08),44,5.6,1.05)
else: eye((.34,1.30,1.25),(-.04,1.06,.12),40,5.6,1.25)
pics=None if mode=='all' else [int(v) for v in mode.split(',')]
mv_=[o for o in bpy.data.objects if o.parent==hs]+[cur]+(list(b.o.values()) if part_=='a' else [])
take_shot('g2'+part_,n,mv_,PRE if part_=='a' else 0,spp=14,each=each,full=lambda i:True,pics=pics); sheet('g2'+part_,C=4,W=480,step=1 if pics else 4)
