# basement level 4 of an old apartment block, in metres. y up, x east, z south
import numpy as np,pickle
X,Z,GX=48.6,33.2,8.1; ZC=[3.9,12.7,20.5,29.3]; CH=3.45; BX=2.85; BZ=2.97; CX,CZ=.60,.80
PT=[]      # flat building pieces: origin, two edges, size, picture layer, tile size, tint, light-map step
LY=dict(floor=0,ceil=1,beam=2,wall=3,raw=4,tile=5)
rg=np.random.default_rng(7)
def patch(o,u,v,w,h,ly,tile,tint=(1,1,1),lm=.03,kind='',off=None,rot=0): 
    if w>1e-4 and h>1e-4: PT.append(dict(o=np.array(o,float),u=np.array(u,float),v=np.array(v,float),w=float(w),h=float(h),ly=LY[ly],tile=tile,tint=tuple(tint),lm=lm,kind=kind,off=tuple(rg.uniform(0,9,2)) if off is None else off,rot=rot))
def rects(o,u,v,w,h,holes,bands,**k): # wall with openings and painted bands; bands: [(height, layer, tile, tint)...] from the floor up
    o=np.array(o,float);u=np.array(u,float);v=np.array(v,float); S=sorted({0.,w,*[a for q in holes for a in(q[0],q[2]) if 0<a<w]}); T=sorted({0.,h,*[a for q in holes for a in(q[1],q[3]) if 0<a<h],*[b[0] for b in bands if b[0]<h]}); of=tuple(rg.uniform(0,9,2)); 
    # merge pieces along the wall when no opening separates them
    for t0,t1 in zip(T[:-1],T[1:]):
        run=None
        for s0,s1 in zip(S[:-1],S[1:]):
            ho=any(q[0]<=s0+1e-6 and q[2]>=s1-1e-6 and q[1]<=t0+1e-6 and q[3]>=t1-1e-6 for q in holes)
            if ho:
                if run is not None: seg(o,u,v,run,s0,t0,t1,bands,of,k); run=None
            elif run is None: run=s0
        if run is not None: seg(o,u,v,run,w,t0,t1,bands,of,k)
def seg(o,u,v,s0,s1,t0,t1,bands,of,k):
    b=next(b for b in bands if t1<=b[0]+1e-6); patch(o+u*s0+v*t0,u,v,s1-s0,t1-t0,b[1],b[2],b[3],off=(of[0]+s0/b[2],of[1]+t0/b[2]),**k)
WHITE=(.80,.80,.76); GREEN=(.235,.330,.285); LINE=(.72,.72,.66); BARE=(.62,.60,.56); DARK=(.16,.165,.16)
WB=[(.12,'raw',2.,(.55,.55,.52)),(1.12,'wall',2.,GREEN),(1.17,'wall',2.,LINE),(9,'wall',2.,WHITE)]
# --- floor, slab, walls
patch((0,0,Z),(1,0,0),(0,0,-1),X,Z,'floor',2.6,lm=.02,kind='floor',off=(0,0))
patch((0,CH,0),(1,0,0),(0,0,1),X/2,Z,'ceil',2.7,(.62,.61,.58),lm=.034,kind='slab',off=(0,0)); patch((X/2,CH,0),(1,0,0),(0,0,1),X/2,Z,'ceil',2.7,(.62,.61,.58),lm=.034,kind='slab',off=(X/2/2.7,0))
EV=(14.6,18.6); EH=2.30; ST=(24.2,25.2,2.1); RP=(21.9,27.9,2.62)     # lift hall, stair door, ramp mouth
rects((0,0,0),(1,0,0),(0,1,0),X,CH,[],WB,lm=.03,kind='wall')
rects((X,0,Z),(-1,0,0),(0,1,0),X,CH,[],WB,lm=.03,kind='wall')
rects((0,0,Z),(0,0,-1),(0,1,0),Z,CH,[(Z-18.0,0,Z-15.2,EH),(Z-ST[1],0,Z-ST[0],ST[2])],WB,lm=.03,kind='wall')
rects((X,0,0),(0,0,1),(0,1,0),Z,CH,[(RP[0],0,RP[1],RP[2])],WB,lm=.03,kind='wall')
def box(x0,x1,y0,y1,z0,z1,faces,ly,tile,tint,lm,kind):
    if 'b' in faces: patch((x0,y0,z0),(1,0,0),(0,0,1),x1-x0,z1-z0,ly,tile,tint,lm,kind)
    if 't' in faces: patch((x0,y1,z1),(1,0,0),(0,0,-1),x1-x0,z1-z0,ly,tile,tint,lm,kind)
    if 's' in faces: patch((x0,y0,z1),(1,0,0),(0,1,0),x1-x0,y1-y0,ly,tile,tint,lm,kind)
    if 'n' in faces: patch((x1,y0,z0),(-1,0,0),(0,1,0),x1-x0,y1-y0,ly,tile,tint,lm,kind)
    if 'e' in faces: patch((x1,y0,z1),(0,0,-1),(0,1,0),z1-z0,y1-y0,ly,tile,tint,lm,kind)
    if 'w' in faces: patch((x0,y0,z0),(0,0,1),(0,1,0),z1-z0,y1-y0,ly,tile,tint,lm,kind)
for z in ZC: box(0,X,BX,CH,z-.35,z+.35,'bsn','beam',1.9,BARE,.04,'beam')
for i in range(7):
    x=i*GX
    for a,b in zip([0]+[z+.35 for z in ZC],[z-.35 for z in ZC]+[Z]): box(max(x-.25,0),min(x+.25,X),BZ,CH,a,b,'b'+('e' if i<6 else '')+('w' if i>0 else ''),'beam',1.9,BARE,.04,'beam')
COLS=[]
CB=[(.10,'raw',2.,(.50,.50,.47)),(1.30,'wall',2.,(.50,.36,.055)),(1.36,'wall',2.,LINE),(2.36,'wall',2.,(.76,.76,.71)),(9,'beam',1.9,BARE)]
for i in range(7):
    for j,z in enumerate(ZC):
        x0,x1=max(i*GX-CX/2,0),min(i*GX+CX/2,X); z0,z1=z-CZ/2,z+CZ/2; COLS.append((i,j,x0,x1,z0,z1)); h=BX
        for f,o,u,w in (('s',(x0,0,z1),(1,0,0),x1-x0),('n',(x1,0,z0),(-1,0,0),x1-x0),('e',(x1,0,z1),(0,0,-1),z1-z0),('w',(x0,0,z0),(0,0,1),z1-z0)):
            if (f=='e' and i==6) or (f=='w' and i==0): continue
            rects(o,u,(0,1,0),w,h,[],CB,lm=.02,kind='col')
# --- ramp up to a shutter
RL=17.; RS=.155; r0,r1=RP[:2]; sl=np.array([1,RS,0])/np.hypot(1,RS); L=RL*np.hypot(1,RS); X1=X+RL
patch((X,0,r1),sl,(0,0,-1),L,r1-r0,'raw',2.2,(.60,.60,.57),.04,'ramp'); patch((X,RP[2],r0),sl,(0,0,1),L,r1-r0,'beam',1.9,BARE,.05,'ramp')
def slope(z,dirn): # side walls follow the slope
    n=9
    for a in range(n):
        x0,x1=X+RL*a/n,X+RL*(a+1)/n; y0,y1=(x0-X)*RS,(x1-X)*RS; o=(x0,y0,z) if dirn>0 else (x1,y1,z); u=np.array([x1-x0,y1-y0,0]); w=np.linalg.norm(u); u=u/w*dirn; v=np.array([0,1,0.])
        for (a0,a1,ly,t,ti) in ((0,.12,'raw',2.,(.5,.5,.47)),(.12,1.12,'wall',2.,(.50,.36,.055)),(1.12,1.17,'wall',2.,LINE),(1.17,RP[2],'raw',2.,(.72,.71,.67))): PT.append(dict(o=np.array(o,float)+v*a0,u=u,v=v,w=w,h=a1-a0,ly=LY[ly],tile=t,tint=ti,lm=.05,kind='ramp',off=((x0-X)/t if dirn>0 else -(x1-X)/t,a0/t),rot=0))
slope(r0,1); slope(r1,-1)
# --- lift hall: small, tiled, the only bright place
e0,e1=EV; D=4.4
patch((-D,.0,e1),(1,0,0),(0,0,-1),D,e1-e0,'tile',.9,(.80,.80,.78),.025,'hall'); patch((-D,2.5,e0),(1,0,0),(0,0,1),D,e1-e0,'wall',2.,(.85,.85,.83),.04,'hall')
patch((-D,0,e0),(1,0,0),(0,1,0),D,2.5,'tile',.6,(.92,.90,.84),.025,'hall'); patch((0,0,e1),(-1,0,0),(0,1,0),D,2.5,'tile',.6,(.92,.90,.84),.025,'hall'); patch((-D,0,e1),(0,0,-1),(0,1,0),e1-e0,2.5,'tile',.6,(.92,.90,.84),.025,'hall')
rects((-.18,0,e0),(0,0,1),(0,1,0),e1-e0,2.5,[(15.2-e0,0,18.0-e0,EH)],[(9,'wall',2.,WHITE)],lm=.04,kind='hall')
for z,n in((15.2,1),(18.0,-1)): patch((-.18,0,z) if n>0 else (0,0,z),(1,0,0) if n>0 else (-1,0,0),(0,1,0),.18,EH,'wall',2.,WHITE,.03,'hall')
patch((-.18,EH,15.2),(1,0,0),(0,0,1),.18,2.8,'wall',2.,WHITE,.03,'hall')
# --- stair landing: dark, steps go up out of sight
s0,s1=23.4,26.2
patch((-2.6,0,s1),(1,0,0),(0,0,-1),2.6,s1-s0,'raw',2.,(.6,.6,.57),.04,'stair'); patch((-2.6,2.6,s0),(1,0,0),(0,0,1),2.6,s1-s0,'beam',1.9,BARE,.05,'stair')
patch((-2.6,0,s0),(1,0,0),(0,1,0),2.6,2.6,'wall',2.,WHITE,.04,'stair'); patch((0,0,s1),(-1,0,0),(0,1,0),2.6,2.6,'wall',2.,WHITE,.04,'stair'); patch((-2.6,0,s1),(0,0,-1),(0,1,0),s1-s0,2.6,'wall',2.,WHITE,.04,'stair')
rects((-.18,0,s0),(0,0,1),(0,1,0),s1-s0,2.6,[(ST[0]-s0,0,ST[1]-s0,ST[2])],[(9,'wall',2.,WHITE)],lm=.05,kind='stair')
for z,n in((ST[0],1),(ST[1],-1)): patch((-.18,0,z) if n>0 else (0,0,z),(1,0,0) if n>0 else (-1,0,0),(0,1,0),.18,ST[2],'wall',2.,WHITE,.03,'stair')
patch((-.18,ST[2],ST[0]),(1,0,0),(0,0,1),.18,1.0,'wall',2.,WHITE,.03,'stair')
# ================= things with a shape of their own; each: vertices (px py pz nx ny nz u v), triangles, colour, shine, kind
OB=[]
def ob(name,v,i,col=(1,1,1),spec=0.,gloss=0.,cls=0,ly=255,grp='misc',em=None,cast=True,vc=None,**kw): OB.append(dict(kw,name=name,v=np.asarray(v,'f4'),i=np.asarray(i,'i8').reshape(-1,3),col=col,spec=spec,gloss=gloss,cls=cls,ly=ly,grp=grp,em=em,cast=cast,vc=vc))
def mbox(c,s,seg=.5,ax=None,faces='xXyYzZ'): # box with corners fine enough for the light
    V=[];I=[];c=np.array(c,float);s=np.array(s,float)/2; A=np.eye(3) if ax is None else np.array(ax,float)
    for d in range(3):
        for sg in(-1,1):
            if 'xyz'[d] not in faces and sg<0: continue
            if 'XYZ'[d] not in faces and sg>0: continue
            a,b=(d+1)%3,(d+2)%3; na,nb=max(1,int(np.ceil(2*s[a]/seg))),max(1,int(np.ceil(2*s[b]/seg))); g=np.array([[[p,q] for q in np.linspace(-1,1,nb+1)] for p in np.linspace(-1,1,na+1)]).reshape(-1,2); P=np.zeros((len(g),3)); P[:,d]=sg*s[d]; P[:,a]=g[:,0]*s[a]; P[:,b]=g[:,1]*s[b]; N=np.zeros_like(P); N[:,d]=sg; K=np.arange((na+1)*(nb+1)).reshape(na+1,nb+1); q=np.stack([K[:-1,:-1],K[1:,:-1],K[1:,1:],K[:-1,:-1],K[1:,1:],K[:-1,1:]],-1).reshape(-1,3); q=q if sg>0 else q[:,::-1]; uv=np.c_[(g[:,0]+1)*s[a],(g[:,1]+1)*s[b]]; o=sum(len(x) for x in V); V.append(np.c_[P@A+c,N@A,uv]); I.append(q+o)
    return np.concatenate(V),np.concatenate(I)
def tube(p,q,r,n=12,seg=.6,cap=False,r2=None):
    p=np.array(p,float);q=np.array(q,float); d=q-p; L=np.linalg.norm(d); d/=L; a=np.cross(d,[0,1,0] if abs(d[1])<.9 else [1,0,0]); a/=np.linalg.norm(a); b=np.cross(d,a); m=max(1,int(np.ceil(L/seg))); t=np.linspace(0,1,m+1); th=np.linspace(0,2*np.pi,n+1); r2=r if r2 is None else r2; V=[]
    for s in t:
        for h in th: nn=a*np.cos(h)+b*np.sin(h); V.append(np.r_[p+d*L*s+nn*(r+(r2-r)*s),nn,h/(2*np.pi),s*L])
    K=np.arange((m+1)*(n+1)).reshape(m+1,n+1); I=np.stack([K[:-1,:-1],K[1:,1:],K[1:,:-1],K[:-1,:-1],K[:-1,1:],K[1:,1:]],-1).reshape(-1,3); V=np.array(V)
    nn=np.cross(V[I[0,1],:3]-V[I[0,0],:3],V[I[0,2],:3]-V[I[0,0],:3]); I=I if nn@V[I[0,0],3:6]>0 else I[:,::-1]
    if cap:
        for e,sg in((p,-1),(q,1)):
            o=len(V); rr=r if sg<0 else r2; ring=np.array([np.r_[e+(a*np.cos(h)+b*np.sin(h))*rr,d*sg,0,0] for h in th]); V=np.concatenate([V,[np.r_[e,d*sg,0,0]],ring]); k=np.array([[o,o+1+j,o+2+j] for j in range(n)]); c=np.cross(ring[0,:3]-e,ring[1,:3]-e); k=k if c@(d*sg)>0 else k[:,::-1]; I=np.concatenate([I,k])
    return V,I
def merge(*a):
    V=[];I=[];o=0
    for v,i in a: V.append(v); I.append(np.asarray(i).reshape(-1,3)+o); o+=len(v)
    return np.concatenate(V),np.concatenate(I)
def elbow(c,d0,d1,R,r,n=12,m=6): # quarter bend starting along d0, ending along d1; c is the corner
    c=np.array(c,float);d0=np.array(d0,float);d1=np.array(d1,float); o=c-d0*R+d1*R; V=[]; ax=np.cross(d0,d1); th=np.linspace(0,2*np.pi,n+1)
    for s in np.linspace(0,np.pi/2,m+1):
        p=o-d1*R*np.cos(s)+d0*R*np.sin(s); out=(p-o)/R
        for h in th: nn=out*np.cos(h)+ax*np.sin(h); V.append(np.r_[p+nn*r,nn,h/(2*np.pi),s*R])
    K=np.arange((m+1)*(n+1)).reshape(m+1,n+1); I=np.stack([K[:-1,:-1],K[1:,1:],K[1:,:-1],K[:-1,:-1],K[:-1,1:],K[1:,1:]],-1).reshape(-1,3); V=np.array(V); nn=np.cross(V[I[0,1],:3]-V[I[0,0],:3],V[I[0,2],:3]-V[I[0,0],:3]); I=I if nn@V[I[0,0],3:6]>0 else I[:,::-1]; return V,I
RED=(.30,.036,.020); PVC=(.30,.31,.31); GALV=(.42,.43,.43); GREY=(.36,.37,.36); BLACK=(.018,.018,.018)
# sprinkler: a red main along each lane, thin branches to both sides, heads
for zl,s in((6.75,-1),(26.0,1)):
    ob('main',*tube((.05,2.735,zl),(X-.05,2.735,zl),.057,14,.45),RED,.04,.45,grp='pipe')
    for x in np.arange(1.9,X-1,2.7):
        far=.6 if s<0 else Z-.6; ob('branch',*merge(tube((x,2.735,zl),(x,2.735,far),.021,8,.7),*[tube((x,2.735,z),(x,2.66,z),.013,6,.2) for z in np.arange(min(zl,far)+.7,max(zl,far),2.6)]),RED,.04,.35,grp='pipe')
        mid=16.2 if s<0 else 17.0; ob('branch',*merge(tube((x,2.775,zl),(x,2.775,mid),.021,8,.7),tube((x,2.775,mid),(x,2.70,mid),.013,6,.2)),RED,.04,.35,grp='pipe')
        for z in (zl-1.4,zl+1.4): ob('clamp',*mbox((x,2.79,z),(.012,.30,.012),.4),GALV,.3,.3,3,grp='pipe')
    for x in np.arange(3.2,X,4.05): ob('hanger',*merge(tube((x,2.79,zl),(x,CH,zl),.005,5,.8),tube((x-.02,2.735,zl),(x+.02,2.735,zl),.062,12,.2)),GALV,.3,.3,3,grp='pipe')
# waste pipes across the hall with bends up into the slab
for x,y,r in((12.55,2.62,.08),(36.7,2.60,.10),(23.3,2.66,.055)):
    ob('waste',*merge(tube((x,y,1.2),(x,y+.10,Z-1.2),r,14,.6),elbow((x,y,1.2-.0),(0,0,-1),(0,1,0),r*1.8,r,14),tube((x,y+r*1.8,1.2-0.),(x,CH,1.2),r,14,.5)),PVC,.04,.35,grp='pipe')
    for z in np.arange(2.5,Z-1,2.2): yy=y+.10*(z-1.2)/(Z-2.4); ob('ring',*merge(tube((x,yy,z-.02),(x,yy,z+.02),r+.006,14,.2),tube((x,yy+r,z),(x,CH,z),.005,5,.8)),GALV,.3,.3,3,grp='pipe')
    for z in np.arange(4.3,Z-1,4.4): yy=y+.10*(z-1.2)/(Z-2.4); ob('collar',*tube((x,yy,z-.05),(x,yy,z+.05),r+.009,14,.2),PVC,.04,.3,grp='pipe')
# cable tray with a loose bundle
ty,tz=2.63,10.35
ob('tray',*merge(mbox((X/2,ty,tz-.20),(X-.1,.075,.012),.8),mbox((X/2,ty,tz+.20),(X-.1,.075,.012),.8),*[mbox((x,ty-.03,tz),(.028,.014,.40),.5) for x in np.arange(.3,X,.3)]),GALV,.35,.35,3,grp='tray')
for x in np.arange(2.2,X,2.7): ob('trayhang',*merge(mbox((x,ty-.05,tz),(.04,.022,.56),.6),tube((x,ty-.05,tz-.26),(x,CH,tz-.26),.005,5,.8),tube((x,ty-.05,tz+.26),(x,CH,tz+.26),.005,5,.8)),GALV,.3,.3,3,grp='tray')
rc=np.random.default_rng(5)
for k in range(15):
    r=rc.uniform(.007,.016); z=tz-.17+.34*k/14; xs=np.arange(0.1,X,1.35); pz=z+np.cumsum(rc.normal(0,.008,len(xs))); pz=np.clip(pz,tz-.18,tz+.18); py=ty-.02+r+np.abs(rc.normal(0,.010,len(xs))); ob('cable',*merge(*[tube((xs[a],py[a],pz[a]),(xs[a+1],py[a+1],pz[a+1]),r,6,1.4) for a in range(len(xs)-1)]),(.020,.020,.022) if rc.random()<.75 else (.10,.10,.10),.04,.35,grp='tray')
# air duct in the second lane, stops half way
dz,dy=23.35,2.665; ob('duct',*mbox((14.5,dy,dz),(28.6,.33,.80),.45),(.44,.45,.45),.45,.42,3,grp='duct')
for x in np.arange(.9,28.8,1.2): ob('flange',*mbox((x,dy,dz),(.035,.375,.845),.5),(.40,.41,.41),.4,.38,3,grp='duct')
for x in np.arange(2.1,28,2.4): ob('ducthang',*merge(mbox((x,dy-.19,dz),(.04,.03,.98),.6),tube((x,dy-.19,dz-.46),(x,CH,dz-.46),.005,5,.8),tube((x,dy-.19,dz+.46),(x,CH,dz+.46),.005,5,.8)),GALV,.3,.3,3,grp='duct')
# lamps: a hanging channel along each lane and the middle, tubes below it. state: 1 lit, 0 dead, 2 flickers
LT=[]      # tubes for the light: p, edge, colour, radius, group
COOL=np.array([1.00,1.04,.95]); OLD=np.array([1.05,.93,.74]); LE=62.
ST_={(8.3,1):1,(8.3,2):0,(8.3,4):2,(8.3,5):0,(8.3,7):0,(8.3,8):1,(8.3,10):0,(8.3,11):0,(24.9,0):0,(24.9,2):1,(24.9,3):0,(24.9,5):0,(24.9,7):0,(24.9,9):3,(24.9,10):0,(16.6,1):0,(16.6,5):4,(16.6,8):0,(16.6,10):0}
for z in(8.3,16.6,24.9):
    ob('rail',*mbox((X/2,2.655,z),(X-1.2,.045,.07),.55),(.60,.60,.57),.04,.3,grp='lamp')
    for x in np.arange(1.8,X-1,2.7): ob('railhang',*tube((x,2.68,z),(x,CH,z),.005,5,.8),GALV,.3,.3,3,grp='lamp')
    for k in range(12):
        s=ST_.get((z,k),-1)
        if s<0 and z==16.6: continue
        s=max(s,0); x=2.0+k*4.05; body=merge(mbox((x,2.61,z),(1.26,.045,.10),.35),mbox((x-.605,2.572,z),(.030,.05,.045),.2),mbox((x+.605,2.572,z),(.030,.05,.045),.2)); ob('lampbody',*body,(.72,.72,.68),.04,.35,grp='lamp')
        c={0:(.40,.40,.37),1:COOL,2:COOL,3:OLD,4:COOL*.55}[s]; v,i=tube((x-.59,2.566,z),(x+.59,2.566,z),.0135,8,.3); 
        ob('tube',v,i,(.42,.42,.40) if s==0 else tuple(np.array(c)/1.05),.04,.6,4 if s else 0,grp='lamp',em=None if s==0 else (tuple(np.array(c)*LE*(1 if s!=3 else .8)),2 if s==2 else 1),cast=s==0)
        if s: LT.append(('tube',(x-.59,2.566,z),(1.18,0,0),np.array(c)*LE*(1 if s!=3 else .8),.0135,1 if s==2 else 0))
pickle.dump(dict(PT=PT,OB=OB,LT=LT,COLS=COLS,dim=(X,Z,GX,ZC,CH,BX,BZ,CX,CZ),RP=RP,RL=RL,RS=RS,EV=EV,EH=EH,ST=ST),open('scene_a.pkl','wb'))
if __name__=='__main__': print('building pieces',len(PT),'area',round(sum(p['w']*p['h'] for p in PT)),'m2; things',len(OB),'corners',sum(len(o['v']) for o in OB),'triangles',sum(len(o['i']) for o in OB),'lamps lit',len(LT))
