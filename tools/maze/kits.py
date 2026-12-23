# every solid thing once: cars and props from the first car park, plus ceiling pipes, lamps and signs cut to one 4.05 m cell
import sys,pickle,json,numpy as np,cv2,base64,os
sys.path.append('/home/claude/work/pk'); sys.path.append('/home/claude/work')
import light
from scene import mbox,tube,merge,elbow,RED,PVC,GALV
H=4.05; CE=json.load(open('cells.json')); S=pickle.load(open('/home/claude/work/pk/scene.pkl','rb')); M=[]; rg=np.random.default_rng(3)
def part(v,i,col,spec=0.,gloss=0.,kind=0,ly=255,em=0): v=np.asarray(v,float); n=len(v); return dict(v=v,i=np.asarray(i).reshape(-1,3),c=np.tile(np.array(col,float),(n,1)) if np.ndim(col)==1 else np.asarray(col,float),s=np.broadcast_to(np.atleast_1d(spec),(n,)).astype(float),g=np.broadcast_to(np.atleast_1d(gloss),(n,)).astype(float),k=np.broadcast_to(np.atleast_1d(kind),(n,)).astype(int),l=np.broadcast_to(np.atleast_1d(ly),(n,)).astype(int),e=np.full(n,em))
def model(name,P,lod=None,ao=False,foot=False):
    o=0;I=[]
    for p in P: I.append(p['i']+o); o+=len(p['v'])
    cat=lambda k: np.concatenate([p[k] for p in P]); I=np.concatenate(I); L=[I] if lod is None else [np.concatenate([l]+[q for q in ()]) for l in lod]; M.append(dict(name=name,v=cat('v'),c=cat('c'),s=cat('s'),g=cat('g'),k=cat('k'),l=cat('l'),e=cat('e'),lod=L,ao=ao,foot=foot)); return M[-1]
def quad(name,c,u,v,w,h,col=(1,1,1),flip=False):
    x,y,W_,H_=CE[name]; c=np.array(c,float);u=np.array(u,float);v=np.array(v,float); N=np.cross(u,v); V=[]
    for a,b in((0,0),(1,0),(1,1),(0,1)): V.append(np.r_[c+u*(a-.5)*w+v*(b-.5)*h,N,(x+1+(1-a if flip else a)*(W_-2))/2048,(y+1+(1-b)*(H_-2))/2048])
    return np.array(V),np.array([[0,1,2],[0,2,3]])
# ---- cars and props
names=['kiri10','kiri86','milano','shvan','cover','ext','wheel','bag','box','truck','util','cam','tyre','wet','crate','ladder','power']; seen={}
for o in S['OB']:
    if 'src' not in o or o['src'][0] in seen: continue
    nm=names[len(seen)]; seen[o['src'][0]]=nm; lv=np.asarray(o['src'][1],float); n=len(lv); vc=o['vc'] if o.get('vc') is not None else np.tile(np.array(o['col'])[:3],(n,1)); P=[part(lv,o['lod'][0],vc,o['spec'],o['gloss'],o['cls'],o['ly'])]; lod=[np.asarray(l) for l in o['lod']]
    if nm=='kiri86': # the exhaust tips lost their shape when the car was thinned out: two plain pipes instead
        z=lambda q:(q[:,0]<-1.84)&(q[:,1]>.28)&(q[:,1]<.36)&(abs(q[:,2])>.33)&(abs(q[:,2])<.46); lod=[l[~z(lv[l].reshape(-1,lv.shape[1])).reshape(-1,3).all(1)] for l in lod]
        for sg in(1,-1): v,t=tube((-1.80,.318,sg*.395),(-2.12,.318,sg*.395),.026,12,.4); b=sum(len(p['v']) for p in P); P.append(part(v,t,(.30,.30,.30),.4,.55,3)); lod=[np.concatenate([l,t.reshape(-1,3)+b]) if q<2 else l for q,l in enumerate(lod)]; a=np.arange(12)/12*2*np.pi; v=np.array([[-2.112,.318,sg*.395,-1,0,0,0,0]]+[[-2.112,.318+.025*np.cos(k),sg*.395+.025*np.sin(k),-1,0,0,0,0] for k in a]); t=np.array([[0,1+k,1+(k+1)%12] for k in range(12)]+[[0,1+(k+1)%12,1+k] for k in range(12)]); b=sum(len(p['v']) for p in P); P.append(part(v,t,(.004,)*3)); lod=[np.concatenate([l,t+b]) if q<2 else l for q,l in enumerate(lod)]
    if 'paint' in o: # plates belong to the car; which number is chosen when it is parked
        hl=np.ptp(lv[:,0])/2
        for sg in(1,-1):
            m=(abs(lv[:,2])<.32)&(abs(lv[:,1]-.46)<.12); xm=(lv[m,0]*sg).max()*sg if m.any() else sg*hl; q,qi=quad('p0',(xm+sg*.012,.46,0),np.cross([0,1,0],[sg,0,0]),(0,1,0),.52,.112); b=sum(len(p['v']) for p in P); P.append(part(q,qi,(.75,)*3,.04,.45,7,1)); lod=[np.concatenate([l,qi+b]) for l in lod]
    model(nm,P,lod,True,nm not in('cam','power','util'))
print([ (m['name'],len(m['v']),[len(l) for l in m['lod']]) for m in M])
# ---- one cell of ceiling, x 0..H along the pipe, z = 0 on its axis
box=lambda c,s,seg=.6: mbox(c,s,seg)
model('rail',[part(*box((H/2,2.655,0),(H,.045,.07),1.),(.60,.60,.57),.04,.3),part(*tube((H/2,2.68,0),(H/2,3.45,0),.005,5,.8),GALV,.3,.3,3)])
body=merge(mbox((H/2,2.61,0),(1.26,.045,.10),.35),mbox((H/2-.605,2.572,0),(.030,.05,.045),.2),mbox((H/2+.605,2.572,0),(.030,.05,.045),.2)); tb=lambda: tube((H/2-.59,2.566,0),(H/2+.59,2.566,0),.0135,8,.3)
model('lamp0',[part(*body,(.72,.72,.68),.04,.35),part(*tb(),(.42,.42,.40),.04,.6)]); model('lamp1',[part(*body,(.72,.72,.68),.04,.35),part(*tb(),(1,1,1),0,0,4,em=1)]); model('lamp2',[part(*body,(.72,.72,.68),.04,.35),part(*tb(),(1,1,1),0,0,4,em=2)])
model('main',[part(*tube((0,2.735,0),(H,2.735,0),.057,14,.7),RED,.04,.45),part(*merge(tube((1.2,2.79,0),(1.2,3.45,0),.005,5,.8),tube((1.18,2.735,0),(1.22,2.735,0),.062,12,.2)),GALV,.3,.3,3)])
model('branch',[part(*merge(tube((0,2.775,0),(H,2.775,0),.021,8,1.),*[tube((x,2.775,0),(x,2.70,0),.013,6,.2) for x in(.9,3.3)]),RED,.04,.35),part(*box((2.,2.82,0),(.012,.30,.012)),GALV,.3,.3,3)])
model('waste',[part(*tube((0,2.62,0),(H,2.62,0),.08,14,.7),PVC,.04,.35),part(*merge(tube((1.,2.62,0),(1.04,2.62,0),.086,14,.2),tube((1.02,2.70,0),(1.02,3.45,0),.005,5,.8)),GALV,.3,.3,3),part(*tube((2.9,2.62,0),(3.0,2.62,0),.089,14,.2),PVC,.04,.3)])
cb=[]
for k in range(13):
    r=rg.uniform(.007,.016); z=-.17+.34*k/12; xs=np.linspace(0,H,7); a,b=rg.normal(0,.012,2); pz=z+a*np.sin(xs/H*2*np.pi)+b*np.sin(xs/H*4*np.pi); py=2.61+r+rg.uniform(0,.012)+.006*np.sin(xs/H*2*np.pi+k); py[-1]=py[0]; pz[-1]=pz[0]; cb.append(merge(*[tube((xs[q],py[q],pz[q]),(xs[q+1],py[q+1],pz[q+1]),r,6,1.4) for q in range(6)]))
model('tray',[part(*merge(mbox((H/2,2.63,-.20),(H,.075,.012),1.),mbox((H/2,2.63,.20),(H,.075,.012),1.),*[mbox((x,2.60,0),(.028,.014,.40),.5) for x in np.arange(.1687,H,.3375)]),GALV,.35,.35,3),part(*merge(mbox((2.2,2.58,0),(.04,.022,.56),.6),tube((2.2,2.58,-.26),(2.2,3.45,-.26),.005,5,.8),tube((2.2,2.58,.26),(2.2,3.45,.26),.005,5,.8)),GALV,.3,.3,3),part(*merge(*cb),(.020,.020,.022),.04,.35)])
model('duct',[part(*mbox((H/2,2.665,0),(H,.33,.80),.5),(.44,.45,.45),.45,.42,3),part(*merge(*[mbox((x,2.665,0),(.035,.375,.845),.5) for x in(.675,2.025,3.375)]),(.40,.41,.41),.4,.38,3),part(*merge(mbox((1.35,2.475,0),(.04,.03,.98),.6),tube((1.35,2.475,-.46),(1.35,3.45,-.46),.005,5,.8),tube((1.35,2.475,.46),(1.35,3.45,.46),.005,5,.8)),GALV,.3,.3,3)])
# office lamp in the ceiling tiles: 0.6 x 1.2, two tubes behind a cloudy cover
def troffer(kind,em,b):
    fr=part(*merge(mbox((0,2.695,-.31),(1.27,.03,.03),.7),mbox((0,2.695,.31),(1.27,.03,.03),.7),mbox((-.62,2.695,0),(.03,.03,.6),.7),mbox((.62,2.695,0),(.03,.03,.6),.7)),(.70,.70,.66),.04,.4); V=[];I=[];C=[]
    for a in range(17):
        for q in range(13): x=-.605+1.21*a/16; z=-.295+.59*q/12; V.append([x,2.690,z,0,-1,0,0,0]); w=.62+.38*(np.exp(-((z-.145)/.075)**2)+np.exp(-((z+.145)/.075)**2)); w*=1-.35*np.exp(-((abs(x)-.605)/.05)**2); C.append(np.array([1,.985,.90])*w*b)
    for a in range(16):
        for q in range(12): o=a*13+q; I+=[[o,o+13,o+14],[o,o+14,o+1]]
    return [fr,part(np.array(V),np.array(I),np.array(C),0. if em else .04,0. if em else .5,kind,255,em)]
model('trof0',troffer(0,0,.42)); model('trof1',troffer(4,1,.165)); model('trof2',troffer(4,2,.165))
# emergency exit sign, both sides, hanging
q1=quad('exit',(0,2.36,.026),(1,0,0),(0,1,0),.36,.18,(1,1,1)); q2=quad('exit',(0,2.36,-.026),(-1,0,0),(0,1,0),.36,.18)
model('exit',[part(*mbox((0,2.36,0),(.38,.20,.05),.4),(.30,.31,.30),.04,.4),part(*merge(q1,q2),(.115,.115,.115),0,0,4,1,1),part(*merge(tube((-.14,2.46,0),(-.14,3.45,0),.004,5,.9),tube((.14,2.46,0),(.14,3.45,0),.004,5,.9)),GALV,.3,.3,3)])
# yellow and black: wheel stop, pillar guards
hx,hy,_,_=CE['haz']; v,t=mbox((0,.05,0),(.54,.10,.15),.6); u0=(v[:,0]+.27)/.54; v[:,6]=(hx+4+u0*184)/2048; v[:,7]=(hy+4+(v[:,1]/.10*.5+(v[:,2]+.075)/.15*.5)*60)/2048; model('stop',[part(v,t,(.55,.55,.53),.03,.3,0,1)],None,True,True)
V=[];I=[]
for sx in(-1,1):
    for sz in(-1,1):
        cx,cz=sx*.303,sz*.403
        for (ax,az,nx,nz) in((-sx*.055,0,0,sz),(0,-sz*.055,sx,0)):
            for k in range(3):
                y0,y1=.12+.34*k,.12+.34*(k+1); o=len(V)
                for a,y in((0,y0),(1,y0),(1,y1),(0,y1)): V.append([cx+ax*a+nx*.002,y,cz+az*a+nz*.002,nx,0,nz,(hx+20+a*24)/2048,(hy+20+(y-y0)/.34*130)/2048])
                I+=[[o,o+1,o+2],[o,o+2,o+3]]
model('guard',[part(np.array(V),np.array(I),(.62,.62,.60),.03,.3,0,1)])
# red box with its lamp, blue bell, steel door leaf, lift doors
hb=lambda: [part(*mbox((0,.86,.10),(.66,1.22,.20),.4),(.30,.030,.022),.05,.55),part(*quad('hyd',(0,1.16,.2025),(1,0,0),(0,1,0),.40,.20),(1,1,1),.03,.3,6,1),part(*mbox((0,1.54,.10),(.09,.10,.09),.2),(.30,.0045,.0025),0,0,4,255,1)]; model('hydrant',hb(),None,True,True)
model('bell',[part(*mbox((0,1.42,.03),(.17,.25,.06),.3),(.52,.36,.04),.04,.4),part(*quad('sos',(0,1.44,.062),(1,0,0),(0,1,0),.15,.15),(1,1,1),.03,.3,0,1),part(*mbox((0,1.60,.025),(.07,.045,.05),.2),(.008,.045,.25),0,0,4,255,1)])
model('leaf',[part(*mbox((.475,1.04,0),(.95,2.06,.045),.4),(.235,.27,.255),.05,.35),part(*merge(mbox((.86,1.02,.05),(.12,.03,.05),.2),mbox((.86,1.02,-.05),(.12,.03,.05),.2)),(.5,.5,.48),.5,.6,3)])
P=[]
for o in S['OB']:
    v=np.asarray(o['v'],float); c=v[:,:3].mean(0)
    if o['grp'] in('door','misc') and -4.45<c[0]<-4.2 and 14.6<c[2]<18.6: v=v.copy(); v[:,:3]-=[-4.4,0,16.455]; w=v.copy(); w[:,0]=-v[:,2]; w[:,2]=v[:,0]; w[:,3]=-v[:,5]; w[:,5]=v[:,3]; em=1 if o['em'] is not None else 0; P.append(part(w,o['i'],np.array(o['col'])[:3]*(1 if not em else 1),o['spec'],o['gloss'],4 if em else o['cls'],o['ly'],em))
print('lift pieces',len(P)); model('lift',P)
def flat(name,cell,w,h,flip=False,kind=0,sp=.03,gl=.3): model(name,[part(*quad(cell,(0,0,0),(1,0,0),(0,1,0),w,h,flip=flip),(1,1,1),sp,gl,kind,1)])
flat('lab','c00',.56,.56,False,6); flat('labm','c00',.56,.56,True,6); flat('pn1','n1',.24,.33); flat('pn2','n2',.24,.33); flat('pn3','n3',.27,.375); flat('pcctv','cctv',.34,.235); flat('pmach','mach',.62,.245); flat('pfl','fl',.95,.52)
# pillar numbers in two prints: the floor above, the place below
CE['cf']=[0,0,224,112]; CE['cc']=[0,112,224,112]
flat('labf','cf',.56,.28,False,6); flat('labc','cc',.56,.28,False,6); flat('labfm','cf',.56,.28,True,6); flat('labcm','cc',.56,.28,True,6)
# where a pipe, a tray or a duct goes through a wall: a rough patch of mortar around it. faces +x, stands on x=0
def patch(r,t=.014,n=22,seed=1):
    q=np.random.default_rng(seed); an=np.arange(n)/n*2*np.pi; R=r*(1+q.normal(0,.055,n)); V=[[t,0,0,1,0,0,0,0]]; I=[]
    for k in range(n): V.append([t*(.75+.5*q.random()),np.sin(an[k])*R[k]*.9,np.cos(an[k])*R[k]*.9,1,0,0,0,0])
    for k in range(n): V.append([-.004,np.sin(an[k])*R[k]*1.06,np.cos(an[k])*R[k]*1.06,.45,np.sin(an[k])*.9,np.cos(an[k])*.9,0,0])
    for k in range(n): a,b=1+k,1+(k+1)%n; I+=[[0,b,a],[a,b,b+n],[a,b+n,a+n]]
    V=np.array(V,float); I=np.array(I); v=V[:,:3]; g=np.cross(v[I[:,1]]-v[I[:,0]],v[I[:,2]]-v[I[:,0]]); 
    if g[:,0].mean()<0: I=I[:,::-1]
    return V,I
model('coll',[part(*patch(1.,.10,20),(.36,.35,.33),.02,.2,5)])
def plate(w,h,t=.012): return mbox((t/2,0,0),(t,h,w),.6)
model('plt',[part(*plate(.52,.17),(.33,.33,.32),.05,.3,5)]); model('pld',[part(*plate(.93,.46),(.40,.41,.41),.25,.4,5)])
# steel door frames for the two widths of doorway, and the leaf
for nm,w in(('fr11',1.1),('fr15',1.5)): model(nm,[part(*merge(mbox((.0025,1.0725,0),(.085,2.145,2*.09+.03),.5),mbox((w-.0025,1.0725,0),(.085,2.145,2*.09+.03),.5),mbox((w/2,2.1025,0),(w-.085,.085,2*.09+.03),.5)),(.115,.135,.125),.06,.42,5)])
for m in [m for m in M if m['name']=='leaf']: M.remove(m)
def lever(z): sg=np.sign(z); return merge(mbox((.93,1.03,z),(.045,.17,.008),.2),tube((.93,1.05,z),(.93,1.05,z+sg*.045),.010,8,.2),tube((.935,1.05,z+sg*.045),(.82,1.05,z+sg*.045),.009,8,.2))
model('leaf',[part(*mbox((.505,1.035,0),(1.0,2.04,.044),.35),(.235,.27,.255),.06,.40,5),part(*merge(lever(.026),lever(-.026)),(.5,.5,.48),.5,.6,3),part(*merge(*[mbox((-.004,y,0),(.016,.11,.05),.3) for y in(.28,1.05,1.80)]),(.30,.30,.29),.35,.45,3),part(*merge(mbox((.27,1.985,.055),(.24,.055,.065),.3),mbox((.12,2.02,.060),(.30,.012,.020),.4)),(.42,.42,.40),.2,.4,3)])
# conduit coming down a wall to a switch or a socket. faces +z
model('cond',[part(*merge(tube((0,1.30,.020),(0,2.86,.020),.0125,8,.8),*[mbox((0,y,.012),(.055,.018,.024),.2) for y in(1.55,2.15,2.70)]),GALV,.30,.40,3),part(*mbox((0,1.235,.028),(.085,.13,.056),.2),(.46,.45,.41),.05,.45,5),part(*mbox((0,1.235,.058),(.030,.045,.006),.1),(.20,.20,.19),.05,.5)])
model('cond2',[part(*merge(tube((0,.42,.020),(0,2.86,.020),.0125,8,.8),*[mbox((0,y,.012),(.055,.018,.024),.2) for y in(.8,1.5,2.3)],tube((.0,2.55,.020),(1.35,2.55,.020),.0125,8,.8)),GALV,.30,.40,3),part(*merge(mbox((0,.36,.028),(.12,.12,.056),.2),mbox((0,2.55,.028),(.10,.10,.056),.2)),(.46,.45,.41),.05,.45,5)])
# somebody in a long padded coat, seen only from afar
sys.path.append('/home/claude/work/pkv'); import person, prep3
def fewer(v,i,tris):
    i=np.asarray(i).astype('u4').ravel().copy(); v=v.astype('f4'); pos=np.ascontiguousarray(v[:,:3]); at=np.ascontiguousarray(np.concatenate([v[:,3:6],v[:,6:8]],1)); w=np.array([.35]*3+[0,0],'f4'); dst=np.zeros(len(i),'u4'); e=np.zeros(1,'f4'); n=prep3._f(dst.ctypes.data,i.ctypes.data,len(i),pos.ctypes.data,len(pos),12,at.ctypes.data,at.shape[1]*4,w.ctypes.data,len(w),None,int(tris*3),.5,0,e.ctypes.data); return dst[:n].reshape(-1,3).astype('i8')
v,i,c=person.build(); L=[fewer(v,i,n) for n in(5200,2200,800)]; used=np.unique(np.concatenate([l.ravel() for l in L])); mp=np.full(len(v),-1); mp[used]=np.arange(len(used)); print('man',[len(l) for l in L],len(used)); P=part(v[used],mp[L[0]],c[used],.0,.1); model('man',[P],[mp[l] for l in L],True,True)
NM=[m['name'] for m in M]; print(NM)
# ---- how much of the room each corner sees, and the soft dark patch below
FT=[]
def dirs(N,n): u=(np.arange(n)+.5)/n; ph=np.arange(n)*2.399963; r=np.sqrt(u); z=np.sqrt(1-u); a=np.where(np.abs(N[:,1:2])<.9,np.array([[0,1.,0]]),np.array([[1.,0,0]])); T=np.cross(a,N); T/=np.linalg.norm(T,axis=1,keepdims=True); B=np.cross(N,T); return (T[:,None]*(r*np.cos(ph))[None,:,None]+B[:,None]*(r*np.sin(ph))[None,:,None]+N[:,None]*z[None,:,None])
for m in M:
    n=len(m['v']); m['o']=np.ones(n)
    if not(m['ao'] or m['foot']): continue
    v=m['v'][:,:3]; T=m['lod'][0]; fv=np.array([[-30,0,-30],[30,0,-30],[30,0,30],[-30,0,30.]]); V=np.ascontiguousarray(np.concatenate([v,fv]),'f4'); TT=np.ascontiguousarray(np.concatenate([T,[[n,n+1,n+2],[n,n+2,n+3]]]),'u4'); light.lib.init(light.C.c_long(len(V)),light.f(V),light.C.c_long(len(TT)),light.f(TT)); N=m['v'][:,3:6]/np.maximum(np.linalg.norm(m['v'][:,3:6],axis=1,keepdims=True),1e-9); K=160; D=dirs(N,K); off=.05 if m['name'] in('kiri10','kiri86','milano','shvan') else .012; r=light.cast(np.repeat(v+N*off,K,0),D.reshape(-1,3)); k=r[:,1].astype(int).reshape(n,K); fl=k>=len(T); hit=(k>=0)&~fl; op=np.where(D[...,1]<0,.35,1.); val=np.where(hit,.06,np.where(fl,.35,1.)); m['o']=np.clip(val.sum(1)/op.sum(1),0,1)
    if m['foot']:
        lo,hi=v.min(0)-.75,v.max(0)+.75; G=192; gx,gz=np.meshgrid(lo[0]+(np.arange(G)+.5)/G*(hi[0]-lo[0]),lo[2]+(np.arange(G)+.5)/G*(hi[2]-lo[2])); P=np.stack([gx,0*gx+.004,gz],-1).reshape(-1,3); K=224; D=dirs(np.tile([0,1.,0],(len(P),1)),K); r=light.cast(np.repeat(P,K,0),D.reshape(-1,3)); a=1-((r[:,1]>=0)&(r[:,1]<len(T))).reshape(len(P),K).mean(1); a=cv2.GaussianBlur(a.reshape(G,G).astype('f4'),(0,0),1.2); e=np.minimum(np.minimum(np.arange(G),np.arange(G)[::-1])/14.,1); a=1-(1-a)*np.minimum(e[None],e[:,None]); m['fp']=(len(FT),[round(float(x),3) for x in(lo[0],lo[2],hi[0],hi[2])]); FT.append(cv2.resize(a,(512,512),interpolation=cv2.INTER_CUBIC))
for k,a in enumerate(FT): cv2.imwrite(f't/g{8+k:02d}.png',np.repeat((np.sqrt(np.clip(a/2.,0,1))*255).round().astype('u1')[...,None],3,2))
B=bytearray(); J=[]
def add(a):
    while len(B)%4: B.append(0)
    o=len(B); B.extend(np.ascontiguousarray(a).tobytes()); return o
for m in M:
    v=m['v']; n=len(v); lo=v[:,:3].min(0); sp=np.maximum(v[:,:3].max(0)-lo,1e-6); N=v[:,3:6]/np.maximum(np.linalg.norm(v[:,3:6],axis=1,keepdims=True),1e-9); uv=v[:,6:8] if m['l'].min()<200 else v[:,6:8]*0
    J.append(dict(name=m['name'],n=n,lo=np.round(lo,5).tolist(),sp=np.round(sp,5).tolist(),p=add(np.c_[np.round((v[:,:3]-lo)/sp*65535),np.zeros(n)].astype('<u2')),uv=add(np.round(np.clip(uv,0,1)*65535).astype('<u2')),n8=add(np.c_[np.round(N*127),np.round(m['o']*127)].astype('i1')),u8=add(np.c_[np.round(np.sqrt(np.clip(m['c'],0,1))*255),m['e'],np.round(m['s']*255),np.round(m['g']*255),m['k'],m['l']].clip(0,255).astype('u1')),l=[[add(l.reshape(-1).astype('<u2')),int(l.size)] for l in m['lod']],**({'fp':[8+m['fp'][0],*m['fp'][1]]} if 'fp' in m else {})))
os.makedirs('site/d',exist_ok=True); open('site/d/shapes.json','w').write('"'+base64.b64encode(bytes(B)).decode()+'"'); json.dump(J,open('models.json','w')); print('models',len(M),'corners',sum(len(m['v']) for m in M),round(len(B)/1e6,2),'MB','patches',len(FT))
