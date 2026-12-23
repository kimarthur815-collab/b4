# everything that stands, hangs or is stuck to the building
import numpy as np,pickle,json,cv2,sys
sys.path.append('/home/claude/work'); import prep3
from scene import *
from gltfio import G
CE=json.load(open('cells.json')); rg=np.random.default_rng(12); WL=[]; PR=[]; SOLO=[0]; LAST=[None,None]
def simpi(v,i,tris,wn=.5,wu=.5,err=.5):
    i=np.asarray(i).astype('u4').ravel().copy()
    if len(i)//3<=tris: return i.reshape(-1,3).astype('i8')
    v=v.astype('f4'); pos=np.ascontiguousarray(v[:,:3]); at=np.ascontiguousarray(np.concatenate([v[:,3:6],v[:,6:8]],1)); w=np.array([wn]*3+[wu]*2,'f4'); dst=np.zeros(len(i),'u4'); e=np.zeros(1,'f4'); n=prep3._f(dst.ctypes.data,i.ctypes.data,len(i),pos.ctypes.data,len(pos),12,at.ctypes.data,at.shape[1]*4,w.ctypes.data,len(w),None,int(tris*3),err,0,e.ctypes.data); r=dst[:n]
    if n//3>tris*1.7: d2=np.zeros(len(r),'u4'); m=prep3.mo.simplify_sloppy(d2,r.copy(),pos,target_index_count=int(tris*3),target_error=1.); r=d2[:m] if m>30 else r
    return r.reshape(-1,3).astype('i8')
def turn(v,x,y,z,yaw=0.,s=1.,R=None):
    c,n=np.cos(yaw),np.sin(yaw); A=np.array([[c,0,n],[0,1,0],[-n,0,c]]) if R is None else R; o=np.array(v,float); LAST[:]=[A*s,np.array([x,y,z],float)]; o[:,:3]=o[:,:3]*s@A.T+[x,y,z]; o[:,3:6]=o[:,3:6]@A.T; return o
def quad(name,c,u,v,w,h,col=(1,1,1),spec=0.,gloss=0.,cls=0,ly=1,n=1,**k): # a printed plate: centre, right, up
    x,y,W_,H_=CE[name]; c=np.array(c,float);u=np.array(u,float);v=np.array(v,float); N=np.cross(u,v); V=[];I=[]
    for j in range(n+1):
        for i in range(n+1): a,b=i/n,j/n; V.append(np.r_[c+u*(a-.5)*w+v*(b-.5)*h,N,(x+1+a*(W_-2))/2048,(y+1+(1-b)*(H_-2))/2048])
    for j in range(n):
        for i in range(n): q=j*(n+1)+i; I+=[[q,q+1,q+n+2],[q,q+n+2,q+n+1]]
    k.setdefault('cast',False); ob(k.pop('nm','sign'),V,I,col,spec,gloss,cls,ly,**k)
def solo(o,k=None): SOLO[0]+=1; OB[-1].update(o,solo=SOLO[0] if k is None else k)
# ---------- picture pages
def lin2(i): return np.sqrt((i.astype('f4')/255)**2.2)*255
PG={}; NG={}
def put(page,x,y,s,im,nm=None):
    P=PG.setdefault(page,np.zeros((2048,2048,3),'f4')); N=NG.setdefault(page,np.dstack([np.full((1024,1024),255,'f4'),np.full((1024,1024),128,'f4'),np.full((1024,1024),128,'f4')]))
    if im.ndim==2: im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
    P[y:y+s,x:x+s]=lin2(cv2.resize(im[...,:3],(s,s),interpolation=cv2.INTER_AREA))
    if nm is not None: h=s//2; N[y//2:y//2+h,x//2:x//2+h]=cv2.resize(nm[...,:3],(h,h),interpolation=cv2.INTER_AREA)
def prop(k,page,x,y,s,lods,pick=None,drop=(),spec=0.,gloss=0.):
    g=G(f'pm/{k}/{k}.gltf'); P=[p for p in g.parts() if (pick is None or pick in p[3]) and not any(d in g.mats()[p[2]]['name'] for d in drop)]; m=g.mats()[P[0][2]]; im=g.img(m['pbrMetallicRoughness']['baseColorTexture']['index']); put(page,x,y,s,im,g.img(m['normalTexture']['index'])); V=[];I=[];o=0
    for v,i,_,_ in P: v=v.copy(); v[:,6:8]=np.clip(v[:,6:8],0.002,.998)*s/2048+np.array([x,y])/2048; V.append(v); I.append(i+o); o+=len(v)
    V=np.concatenate(V);I=np.concatenate(I); u,inv=np.unique(I,return_inverse=True); V=V[u]; I=inv.reshape(-1,3); L=[simpi(V,I,n) for n in lods]; used=np.unique(np.concatenate([l.ravel() for l in L])); mp=np.full(len(V),-1); mp[used]=np.arange(len(used)); al=((im[...,:3].reshape(-1,3).mean(0)/255)**2.2)[::-1]; print(k,'tris',len(I),'->',[len(l) for l in L],'corners',len(used)); return dict(v=V[used],lod=[mp[l] for l in L],ly=page,alb=tuple(al),spec=spec,gloss=gloss)
def stand(q,x,y,z,yaw=0.,s=1.,R=None,wall=None,**k): v=turn(q['v'],x,y,z,yaw,s,R); ob('prop',v,q['lod'][0],(1,1,1),q['spec'],q['gloss'],k.get('cls',0),q['ly'],grp='prop'); solo(dict(lod=q['lod'],alb=q['alb'],cast=True,src=(id(q['v']),q['v'],LAST[0].copy(),LAST[1].copy()))); a,b=v[:,:3].min(0),v[:,:3].max(0); WL.append([a[0],a[2],b[0],b[2]]) if wall else None
# ---------- doors, lift hall
AL=(.33,.34,.34); STEEL=(.36,.37,.37); DG=(.17,.20,.19)
z0,z1=15.2,18.0
def bar(a,b,c,d,e,f,col=AL,spec=.30,gloss=.45,cls=3,seg=.4,nm='frame',cast=True): ob(nm,*mbox(((a+b)/2,(c+d)/2,(e+f)/2),(b-a,d-c,f-e),seg),col,spec,gloss,cls,grp='door',cast=cast)
for z in(z0+.03,15.93,17.27,z1-.03): bar(-.14,-.06,0,EH,z-.03,z+.03)
bar(-.14,-.06,EH-.09,EH,z0,z1); bar(-.14,-.06,2.02,2.08,z0,z1); [bar(-.14,-.06,0,.10,a,b) for a,b in((z0,15.93),(17.27,z1))]
GL=[]      # clear panes, drawn last
def pane(x,y0,y1,a,b): GL.append((x,y0,y1,a,b))
pane(-.10,.10,2.02,z0+.06,15.90); pane(-.10,.10,2.02,17.30,z1-.06); pane(-.10,2.08,EH-.09,z0+.06,z1-.06)
for (a,b) in((15.42,16.06),(17.20,17.86)): bar(-.055,-.02,.02,2.02,a,a+.05); bar(-.055,-.02,.02,2.02,b-.05,b); bar(-.055,-.02,.02,.12,a,b); bar(-.055,-.02,1.94,2.02,a,b); pane(-.037,.12,1.94,a+.05,b-.05)   # leaves stuck half open
WL+= [[-.18,z0,0,16.06],[-.18,17.20,0,z1]]
quad('lift',(.012,2.60,16.6),(0,0,-1),(0,1,0),1.5,.42,spec=.04,gloss=.4)
Dx=-4.4; ob('liftdoor',*merge(mbox((Dx+.03,1.05,16.18),(.03,2.10,.54),.3),mbox((Dx+.03,1.05,16.73),(.03,2.10,.54),.3)),(.40,.41,.41),.5,.62,3,grp='door'); bar(Dx,Dx+.10,0,2.18,15.82,15.90,STEEL,.45,.55); bar(Dx,Dx+.10,0,2.18,17.01,17.09,STEEL,.45,.55); bar(Dx,Dx+.10,2.10,2.24,15.82,17.09,STEEL,.45,.55); bar(Dx+.044,Dx+.047,0,2.1,16.452,16.458,BLACK,0,0,0)
quad('led2',(Dx+.02,2.36,16.455),(0,0,-1),(0,1,0),.42,.16,(.35,)*3,cls=4,em=((1.5,.25,.08),1),listed=1); quad('btn',(Dx+.02,1.12,17.40),(0,0,-1),(0,1,0),.13,.26,spec=.25,gloss=.5)
quad('n1',(-2.6,1.55,14.612),(1,0,0),(0,1,0),.30,.42); quad('n2',(-2.18,1.52,14.612),(1,0,0),(0,1,0),.30,.42)
for x in(-1.35,-3.05): ob('panel',*mbox((x,2.485,16.6),(.32,.03,1.22),.5),(.15,.16,.147),0,0,4,grp='lamp',em=((2.4,2.55,2.3),1),cast=False); LT.append(('panel',(x-.15,2.465,16.0),(.30,0,0),(0,0,1.2),np.array([2.1,2.25,2.05])*(1. if x>-2 else .75),0)); bar(x-.18,x+.18,2.462,2.50,15.96,15.99,(.6,.6,.58),.05,.3,0); bar(x-.18,x+.18,2.462,2.50,17.21,17.24,(.6,.6,.58),.05,.3,0)
# stair door, ajar, under a green sign
a,b,h=ST; bar(-.12,.02,0,h+.05,a-.05,a+.01,DG,.05,.35,0); bar(-.12,.02,0,h+.05,b-.01,b+.05,DG,.05,.35,0); bar(-.12,.02,h-.0,h+.06,a-.05,b+.05,DG,.05,.35,0)
A=np.array([[np.cos(1.15),0,-np.sin(1.15)],[0,1,0],[np.sin(1.15),0,np.cos(1.15)]]); w=.95; ctr=np.array([-.10,h/2,a+.02])+A.T@np.array([0,0,w/2]); ob('leaf',*mbox(ctr,(.045,h-.03,w),.35,ax=A),(.235,.27,.255),.05,.35,0,grp='door'); hd=np.array([-.10,1.02,a+.02])+A.T@np.array([.05,0,w-.09]); ob('knob',*mbox(hd,(.05,.03,.12),.2,ax=A),(.5,.5,.48),.5,.6,3,grp='door')
def exitsign(x,y,z,u,k=1.): u=np.array(u,float); n=np.cross(u,[0,1,0]); c=np.array([x,y,z]); ob('exitbox',*mbox(c,np.abs(u)*.40+np.abs(n)*.07+np.array([0,.21,0]),.3),(.30,.31,.30),.05,.3,0,grp='sign'); quad('exit',c+n*.037,u,(0,1,0),.38,.19,(.20*k,)*3,cls=4,em=((.25,1.25,.55),1),listed=1); LT.append(('panel',tuple(c+n*.05-u*.18-np.array([0,.085,0])),tuple(u*.36),(0,.17,0),np.array([.40,1.55,.80])*1.5*k,0,'g'))
exitsign(.05,2.36,(a+b)/2,(0,0,-1)); exitsign(24.3,2.62,16.6+4.2,(1,0,0),.75)
for i in range(9): bar(-2.58,-1.42+0*i,.175*i,.175*(i+1),s1-1.12-.0,s1-.02,(.24,.24,.235),0,0,0) if False else None
for i in range(8): ob('step',*mbox((-1.30-.0,.09+.18*i,s1-.35-.27*i+.0) if False else (-2.05,.09+.18*i,s1-.15-.27*i),(1.05,.18,.30),.35),(.25,.25,.24),grp='door')
# machine room: steel double door
mz=8.15; bar(X-.05,X+.02,0,2.16,mz-.98,mz+.98,DG,.05,.35,0,.4); [bar(X-.075,X-.04,.03,2.10,c-.45,c+.45,(.255,.285,.27),.05,.38,0,.35) for c in(mz-.465,mz+.465)]; [ob('knob',*mbox((X-.10,1.03,mz+q),(.05,.03,.12),.2),(.5,.5,.48),.5,.6,3,grp='door') for q in(-.10,.10)]; quad('mach',(X-.078,1.55,mz-.465),(0,0,1),(0,1,0),.62,.245); quad('n3',(X-.012,1.52,mz-1.42),(0,0,1),(0,1,0),.30,.42)
# shutter at the top of the ramp, not quite down
xs=X+RL-1.0; yb=(xs-X)*RS; N_=34; V=[];I=[]
for k in range(N_*4+1):
    y=yb+.30+k*(2.42/(N_*4)); t=(k%4)/4*2*np.pi; dx=.012*np.cos(t); n=np.array([-1,.55*np.sin(t),0]); n/=np.linalg.norm(n)
    for z in np.linspace(r0,r1,9): V.append(np.r_[xs-dx,y,z,n,0,0])
K=np.arange((N_*4+1)*9).reshape(-1,9); I=np.stack([K[:-1,:-1],K[:-1,1:],K[1:,1:],K[:-1,:-1],K[1:,1:],K[1:,:-1]],-1).reshape(-1,3); ob('shutter',V,I,(.27,.28,.27),.10,.38,3,grp='door'); bar(xs-.03,xs+.03,yb+.25,yb+.33,r0,r1,(.2,.2,.2),.1,.3,3); ob('gap',*mbox((xs+.9,yb+.35,(r0+r1)/2),(.02,.70,r1-r0),2.),(.014,.020,.033),0,0,4,em=((1.2,1.6,2.2),1),cast=False,grp='door'); LT.append(('panel',(xs+.05,yb+.005,r1-.05),(0,0,-(r1-r0-.1)),(0,.27,0),np.array([1.9,2.7,4.3]),0)); quad('low',(X-.012,2.88,24.9),(0,0,1),(0,1,0),1.9,.44)
# drain across the ramp mouth
x,y,W_,H_=CE['grate']; V=[];I=[]
for k in range(46): a0=r0+.02+k*(5.96/46); o=len(V); V+=[np.r_[X-.62,.004,a0,0,1,0,(x+2)/2048,(y+2)/2048],np.r_[X-.62,.004,a0+5.96/46,0,1,0,(x+126)/2048,(y+2)/2048],np.r_[X-.30,.004,a0+5.96/46,0,1,0,(x+126)/2048,(y+126)/2048],np.r_[X-.30,.004,a0,0,1,0,(x+2)/2048,(y+126)/2048]]; I+=[[o,o+1,o+2],[o,o+2,o+3]]
ob('grate',V,I,(.8,.8,.8),.12,.4,0,1,grp='floor',cast=False)
# ---------- pillars: guards, numbers, bells
hx,hy,hw,hh=CE['haz']
def strip(p,u,v,w,h,n=(0,0,0),nx=1,ny=5): # striped rubber
    p=np.array(p,float);u=np.array(u,float);v=np.array(v,float); N=np.cross(u,v); V=[];I=[]
    for j in range(ny+1):
        for i in range(nx+1): a,b=i/nx,j/ny; V.append(np.r_[p+u*w*a+v*h*b,N,(hx+2+(a*w/.19%1.0001)*188)/2048,(hy+2+((b*h/.19)%1.0001)*188)/2048])
    # one stripe tile per row so the picture never wraps inside a face
    return V,I
def guard(c,ua,ub,y0,y1): # corner c, two outward face directions
    ua=np.array(ua,float);ub=np.array(ub,float);c=np.array(c,float); V=[];I=[]; T=.19; w=.055; t=.009
    for (al,nn) in ((-ub,ua),(-ua,ub)): # strip lies along al, faces nn
        y=y0
        while y<y1-1e-6:
            e=min(y+T,y1); f=(e-y)/T; o=len(V); b0=c+nn*t+(ub if nn@ua>.5 else ua)*t; 
            for (s,q) in((0,y),(1,y),(1,e),(0,e)): V.append(np.r_[b0+al*(w+t)*s+np.array([0,q,0]),nn,(hx+3+s*54)/2048,(hy+3+(1-(q-y)/T)*186)/2048])
            I+=[[o,o+1,o+2],[o,o+2,o+3]]; y=e
        o=len(V); b0=c+nn*t+(ub if nn@ua>.5 else ua)*t; 
        for (s,d) in((0,0),(1,0),(1,1),(0,1)): V.append(np.r_[b0+al*(w+t)*s-nn*t*d+np.array([0,y1,0]),0,1,0,(hx+60)/2048,(hy+60)/2048])
        I+=[[o,o+1,o+2],[o,o+2,o+3]]
    V=np.array(V);I=np.array(I); nn=np.cross(V[I[:,1],:3]-V[I[:,0],:3],V[I[:,2],:3]-V[I[:,0],:3]); fl=(nn*V[I[:,0],3:6]).sum(1)<0; I[fl]=I[fl][:,::-1]; ob('guard',V,I,(.62,.62,.60),.03,.3,0,1,grp='pillar',cast=False)
for (i,j,x0,x1,za,zb) in COLS:
    WL.append([x0,za,x1,zb]); lane=1 if j in(0,2) else -1   # which side looks at the lane
    for cx,ux in((x0,-1),(x1,1)):
        if (i==0 and ux<0) or (i==6 and ux>0): continue
        for cz,uz in((za,-1),(zb,1)): guard((cx,0,cz),(ux,0,0),(0,0,uz),.12,1.14)
    c=f'c{i}{j}'; xm=(x0+x1)/2; zm=(za+zb)/2
    if 0<i<6:
        quad(c,(xm,1.86,(zb+.004) if lane>0 else (za-.004)),(lane,0,0),(0,1,0),.50,.50,cls=6); quad(c,(x1+.004,1.86,zm),(0,0,-1),(0,1,0),.56,.56,cls=6); quad(c,(x0-.004,1.86,zm),(0,0,1),(0,1,0),.56,.56,cls=6)
    if (i,j) in((2,1),(4,2),(1,3),(5,0)): # emergency bell with a small lamp
        z=(zb+.03) if lane>0 else (za-.03); ob('bell',*mbox((xm,1.42,z),(.17,.25,.06),.2),(.52,.36,.04),.04,.4,0,grp='pillar'); quad('sos',(xm,1.44,z+lane*.032),(lane,0,0),(0,1,0),.15,.15)
        ob('blue',*mbox((xm,1.60,z),(.07,.045,.05),.2),(.05,.16,.55),0,0,4,em=((.8,2.4,8.),1),listed=1,cast=False,grp='pillar'); LT.append(('tube',(xm-.03,1.62,z+lane*.05),(.06,0,0),np.array([.35,1.1,3.6]),.018,0))
quad('n1',(2*GX,1.50,12.7-.404),(-1,0,0),(0,1,0),.24,.33); quad('n2',(GX+.304,1.46,12.55),(0,0,-1),(0,1,0),.24,.33); quad('n3',(4*GX-.304,1.5,20.4),(0,0,1),(0,1,0),.24,.33); quad('cctv',(3*GX+.304,1.42,3.9),(0,0,-1),(0,1,0),.34,.235); quad('fl',(.012,2.02,12.2),(0,0,-1),(0,1,0),.95,.52)
# hydrant: a red lamp that never goes out
for (cx,cz,u,n) in ((3*GX,20.5-.40-.10,(-1,0,0),(0,0,-1)),(20.3,.10,(1,0,0),(0,0,1))):
    u=np.array(u,float);n=np.array(n,float); c=np.array([cx,.86,cz]); ob('hydrant',*mbox(c,np.abs(u)*.66+np.abs(n)*.20+np.array([0,1.22,0]),.25),(.30,.030,.022),.05,.55,0,grp='pillar'); quad('hyd',c+n*.1025+np.array([0,.30,0]),u,(0,1,0),.40,.20,cls=6); ob('lens',*mbox(c+n*.0+np.array([0,.68,0]),(.09,.10,.09),.2),(.75,.02,.012),0,0,4,em=((12,.35,.2),1),listed=1,cast=False,grp='pillar'); LT.append(('tube',tuple(c+np.array([0,.68,0])+n*.075-u*.03),tuple(u*.06),np.array([26.,.75,.45]),.03,0)); WL.append([cx-.33,cz-.1,cx+.33,cz+.1])
# wheel stops
for row,(zc,s) in enumerate(((.92,1),(15.68,-1),(17.52,1),(Z-.92,-1))):
    for i in range(6):
        for b in range(3):
            x=i*GX+.3+1.25+2.5*b
            if row in(1,2) and i==0 and b==0: continue
            for q in(-.55,.55):
                if rg.random()<.07: continue
                yw=rg.normal(0,.03); v,t=mbox((0,.05,0),(.54,.10,.15),.6); v=v.copy(); u0=(v[:,0]+.27)/.54; v[:,6]=(hx+4+u0*184)/2048; v[:,7]=(hy+4+(v[:,1]/.10*.5+(v[:,2]+.075)/.15*.5)*60)/2048; ob('stop',turn(v,x+q,0,zc+rg.normal(0,.02),yw),t,(.55,.55,.53),.03,.3,0,1,grp='floor')
# ---------- cars nobody came back for
def cars():
    pg=4; T={}
    def cell_(im,x,y,s): put(pg,x,y,s,im); return (x,y,s)
    def load(k,L):
        g=G(f'glb/{k}.glb'); M=g.mats(); P=g.parts(); a=np.concatenate([p[0][:,:3] for p in P]); lo,hi=a.min(0),a.max(0); s=L/(hi[0]-lo[0]); red=[];wht=[]
        tex=lambda m: g.img(M[m].get('pbrMetallicRoughness',{}).get('baseColorTexture',{}).get('index'))
        for v,i,m,n in P:
            if 'headlight' in M[m]['name'].lower(): im=tex(m); c=v[i].mean(1); q=im[np.clip((c[:,7]%1*im.shape[0]).astype(int),0,im.shape[0]-1),np.clip((c[:,6]%1*im.shape[1]).astype(int),0,im.shape[1]-1)].astype(float); r=(q[:,2]>90)&(q[:,1]<.45*q[:,2]); red+=list(c[r,0]); wht+=list(c[~r&(q.min(1)>70),0])
        mr=np.mean(red) if len(red) else -np.mean(wht); mw=np.mean(wht) if len(wht) else -mr; f=-1 if mr>mw else 1; print(k,'rear lamps at',round(float(mr),2),'front',round(float(mw),2))   # red lamps mark the rear
        out=[]
        for v,i,m,n in P:
            nm=M[m]['name']; v=v.astype(float).copy(); v[:,:3]=(v[:,:3]-[(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2])*s
            if f<0: v[:,[0,2,3,5]]*=-1
            out.append((v,i,nm,m))
        return g,out,tex
    UV=lambda v,c: (np.clip(np.where((v>1.0001)|(v<-.0001),v%1,v),.003,.997)*c[2]+np.array(c[:2]))/2048
    SH={}
    def build(k,L,paint):
        if k in SH: c=dict(SH[k]); m=c['cls']==5; c['vc']=c['vc'].copy(); c['vc'][m]=paint[0]; c['gloss']=c['gloss'].copy(); c['gloss'][m]=paint[1]; c['alb']=c['alb'].copy(); c['alb'][m]=paint[0]; return c
        g,P,tex=load(k,L); V=[];I=[];C_=[];S_=[];Gl=[];K_=[];LY_=[];A_=[]; o=0
        for v,i,nm,m in P:
            if any(q in nm for q in('INTERIOR','BADGES','Material_31','umberplates')): continue
            raw=v; v=v.copy(); col=(.02,.02,.02); sp,gl,cl,ly=.03,.3,0,255; al=.03
            if nm in('solar_body','Bodycolor','body','bodycolor','Body'): col=paint[0]; sp,gl,cl=.045,paint[1],5; al=np.mean(col)
            elif 'GLASS' in nm or nm=='solar_glass': col=(.008,.010,.010); sp,gl,cl=.055,.96,2
            elif nm in T or tex(m) is not None:
                if nm not in T:
                    slot={'UCB_BOTTOM':(0,0,1024),'RIMSTOCK_02_1':(1024,0,1024),'RB3_StampedEuro_chrome':(1024,0,1024),'krmlgtbdy85_headlights':(0,1024,512),'solar_headlights':(512,1024,512),'solar_bottom':(1024,1024,512),'solar_tier':(1536,1024,512),'SHVAN95_HEADLIGHTS':(0,1536,512),'RIMSTOCK_01':(512,1536,512),'tier_1o':(1024,1536,512),'wheel_truck_stamp':(1536,1536,512),'Material_26':(0,0,1024)}[nm]; T[nm]=slot
                    if nm!='Material_26' and nm!='RB3_StampedEuro_chrome': im=tex(m); im=im if 'RIM' not in nm and 'wheel' not in nm else (im*.72).astype('u1'); cell_(im,*slot)
                v[:,6:8]=UV(v[:,6:8],T[nm]); ly=pg; col=(1,1,1); al=.06; sp,gl=(.05,.90) if 'eadlight' in nm or 'HEAD' in nm else (.10,.55) if 'RIM' in nm or 'wheel' in nm or 'RB3' in nm else (.03,.35)
            white=np.zeros(len(v),bool)
            if nm=='solar_bottom':
                im=tex(m); q=im[np.clip((raw[:,7]%1*im.shape[0]).astype(int),0,im.shape[0]-1),np.clip((raw[:,6]%1*im.shape[1]).astype(int),0,im.shape[1]-1),:3].astype(float); white=(q.min(1)>150)&(np.ptp(q,axis=1)<28)
            u,inv=np.unique(i,return_inverse=True); n=len(u)
            if white.any():
                hw=np.abs(np.concatenate([a[0][:,2] for a in P])).max(); w_=white[u]; y_=v[u,1]; z_=np.abs(v[u,2]); wheel=w_&(y_<.70)&(z_>hw*.62); mir=w_&(y_>.80)&(z_>hw*.86); trim=w_&~wheel&~mir
                cc=np.tile(np.array(col,float),(n,1)); cc[wheel]=(.27,.27,.275); cc[trim]=(.26,.26,.265); cc[mir]=paint[0]; sp_=np.full(n,sp); sp_[wheel]=.22; sp_[trim]=.70; sp_[mir]=.045; gl_=np.full(n,gl); gl_[wheel]=.50; gl_[trim]=.80; gl_[mir]=paint[1]; cl_=np.full(n,cl); cl_[wheel|trim]=3; cl_[mir]=5; ly_=np.full(n,ly); ly_[w_]=255; al_=np.full(n,al); al_[w_]=.25
                V.append(v[u]); I.append((inv.reshape(-1,3)+o,cl)); o+=n; C_.append(cc); S_.append(sp_); Gl.append(gl_); K_.append(cl_); LY_.append(ly_); A_.append(np.tile(al_[:,None],(1,3))); print('   white parts',nm,'wheel',int(wheel.sum()),'mirror',int(mir.sum()),'trim',int(trim.sum())); continue
            V.append(v[u]); I.append((inv.reshape(-1,3)+o,cl)); o+=n; C_.append(np.tile(col,(n,1))); S_.append(np.full(n,sp)); Gl.append(np.full(n,gl)); K_.append(np.full(n,cl)); LY_.append(np.full(n,ly)); A_.append(np.tile([al]*3 if cl!=5 else col,(n,1)))
        V=np.concatenate(V); tot=sum(len(i) for i,_ in I); L_=[]
        print(k,'source triangles',tot)
        for n in(12000,5200,2400): L_.append(np.concatenate([simpi(V,i,max(int(len(i)*min(1.,n/tot*(1.25 if c in(5,2) else .85))),6),wn=.7,wu=.25) for i,c in I]))
        used=np.unique(np.concatenate([l.ravel() for l in L_])); mp=np.full(len(V),-1); mp[used]=np.arange(len(used)); L_=[mp[l] for l in L_]; V=V[used]; C_,S_,Gl,K_,LY_,A_=[[np.concatenate(q)[used]] for q in (C_,S_,Gl,K_,LY_,A_)]; print(k,'kept',[len(l) for l in L_],'corners',len(V))
        SH[k]=dict(v=V,lod=L_,vc=np.concatenate(C_),spec=np.concatenate(S_),gloss=np.concatenate(Gl),cls=np.concatenate(K_),ly=np.concatenate(LY_),alb=np.concatenate(A_),L=V[:,0].max()-V[:,0].min(),W=V[:,2].max()-V[:,2].min(),H=V[:,1].max()); return SH[k]
    return build
def park(c,i,row,b,yaw_in,pl=None,dx=0.,dz=0.,dy=0.):
    x=i*GX+.3+1.25+2.5*b+dx; z=[2.75,13.95,19.25,Z-2.75][row]+dz; yaw=yaw_in+dy; v=turn(c['v'],x,0,z,yaw); pid=len(PR); ob('car',v,c['lod'][0],(1,1,1),c['spec'],c['gloss'],c['cls'],c['ly'],grp='car',vc=c['vc']); solo(dict(lod=c['lod'],probe=pid,src=(id(c['v']),c['v'],LAST[0].copy(),LAST[1].copy()),paint=(c['vc'][c['cls']==5][0],c['gloss'][c['cls']==5][0]))); OB[-1]['albv']=c['alb']; co,si=abs(np.cos(yaw)),abs(np.sin(yaw)); PR.append((x,.95,z,yaw,c['L']/2,c['W']/2)); hx_,hz_=(c['L']/2*co+c['W']/2*si)*.97,(c['L']/2*si+c['W']/2*co)*.95; WL.append([x-hx_,z-hz_,x+hx_,z+hz_])
    if pl: # plates front and back
        for sg in(1,-1):
            m=(abs(c['v'][:,2])<.32)&(abs(c['v'][:,1]-.46)<.12); xm=(c['v'][m,0]*sg).max()*sg if m.any() else sg*c['L']/2; d=np.array([np.cos(yaw),0,-np.sin(yaw)])*sg; r=np.cross([0,1,0],d); quad(pl,np.array([x,.46,z])+np.array([np.cos(yaw),0,-np.sin(yaw)])*(xm+sg*.012),r,(0,1,0),.52,.112,(.75,)*3,.04,.45,nm='plate')
N=np.pi/2; B=cars(); K10=lambda c,g:B('kiri10',4.52,(c,g))
# yaw +90 deg: nose to the north
park(K10((.60,.60,.575),.86),0,0,1,N,'p0',.05); k86=B('kiri86',4.35,((.24,.27,.29),.76)); park(k86,2,2,1,N,'p2',-.12,0,.03); mil=B('milano',3.86,((.055,.105,.085),.80)); park(mil,3,0,0,-N,'p4',.10,-.25,.02); park(K10((.055,.060,.066),.84),1,1,1,-N,'p3',0,-.1); van=B('shvan',5.0,((.018,.018,.020),.86)); park(van,5,3,1,N,'p5',.0,-.15,-.02); park(K10((.31,.32,.33),.80),4,2,2,-N,'p1',.08); mil2=dict(mil); mil2['vc']=mil['vc'].copy(); m=mil['cls']==5; mil2['vc'][m]=(.20,.035,.03); mil2['alb']=mil['alb'].copy(); mil2['alb'][m]=(.20,.035,.03); park(mil2,3,3,2,N,'p0',-.05,.1,-.03)
cov=prop('covered_car',0,0,0,2048,(9500,4000,1600)); cov.update(L=4.38,W=1.8)
def cover(i,row,b,yaw,dx=0,dz=0): x=i*GX+.3+1.25+2.5*b+dx; z=[2.7,13.9,19.3,Z-2.7][row]+dz; stand(cov,x,0,z,yaw); WL.append([x-.92,z-2.15,x+.92,z+2.15])
cover(1,0,2,0.,.05,-.1); cover(2,1,2,np.pi,-.08,0); cover(4,0,1,.03); cover(0,3,1,np.pi+.02,0,.1); cover(5,1,0,0.,0,-.2)
# ---------- small things
ext=prop('korean_fire_extinguisher_01',2,0,0,1024,(2600,1000),drop=('glass','paper'),spec=.04,gloss=.55)
for i,j,s in((1,0,1),(3,1,-1),(5,2,1),(2,3,-1)): z=ZC[j]+s*(.40+.20); stand(ext,i*GX+.12*(1 if i%2 else -1),0,z,0. if s>0 else np.pi,1.,wall=1)
wc=prop('wheelchair_01',2,1024,0,1024,(9000,4200,1700),spec=.05,gloss=.4); stand(wc,37.3,0,25.35,-N+.35,.92,wall=1)
tb=prop('trashbag',2,0,1024,1024,(2400,1000),spec=.05,gloss=.62); [stand(tb,x,0,z,y,s,wall=1) for x,z,y,s in((.55,5.75,.4,1.1),(1.05,5.55,2.1,1.),(.48,6.45,4.,1.25),(1.15,6.2,5.2,.85))]
cb=prop('cardboard_box_01',2,1024,1024,1024,(1500,250)); [stand(cb,x,y,z,a,s,wall=1) for x,y,z,a,s in((.42,0,10.75,.1,1.25),(.95,0,10.95,1.4,1.05),(.44,.42,10.78,-.2,1.),(1.5,0,10.6,.6,.9))]
ht=prop('hand_truck',3,0,0,1024,(3200,1300),spec=.04,gloss=.4); stand(ht,.35,0,9.7,N+.1,1.,wall=1)
ub=prop('utility_box_01',3,1024,0,1024,(1800,300),spec=.04,gloss=.35); stand(ub,X-.30,0,30.9,-N,1.25,wall=1); stand(ub,X-.30,0,31.65,-N,1.25,wall=1)
cc=prop('security_camera_01',3,0,1024,512,(1700,300),drop=('glass',),spec=.05,gloss=.5); [stand(cc,x,y,z,a) for x,y,z,a in((8.1+.36,2.42,12.7+.2,N*.7),(5*GX-.36,2.42,20.5,-N*.8),(.3,2.62,20.3,N+.5))]
ty=prop('old_tyre',3,512,1024,512,(1400,300)); Rz=np.array([[1,0,0],[0,0,-1],[0,1,0]],float); [stand(ty,x,y,z,R=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])@Rz,wall=1) for x,y,z,a in((46.9,.09,1.0,.3),(46.95,.25,1.04,1.5),(46.88,.41,.98,2.2),(47.6,.09,1.25,.2))]
wf=prop('WetFloorSign_01',3,1024,1024,512,(228,)); stand(wf,13.9,0,10.4,-.6,1.,wall=1)
cr=prop('plastic_crate_01',3,1536,1024,512,(1500,300)); [stand(cr,x,y,z,a,1.,wall=1) for x,y,z,a in((46.2,0,.55,.1),(46.22,.265,.56,.25),(45.7,0,.5,1.4))]
ld=prop('wooden_ladder',3,0,1536,512,(1600,700)); stand(ld,47.9,0,3.6,-N+.2,1.15,wall=1)
pb=prop('power_box_01',3,512,1536,512,(1800,350),spec=.05,gloss=.35); stand(pb,28.0,1.5,Z-.07,np.pi,1.3); ob('cond',*tube((28.0,1.82,Z-.05),(28.0,CH,Z-.05),.018,8,.5),GALV,.3,.35,3,grp='pillar')
tc=prop('metal_trash_can',3,1024,1536,512,(1800,350),pick='metal_trash_can',drop=('rust',),spec=.08,gloss=.4)
# thin pipes run down some pillars to old switches
for i,j,s in((1,1,-1),(4,1,1),(3,2,1),(5,3,1),(2,0,1)): x=i*GX+s*.306; z=ZC[j]+.22; ob('cond',*tube((x,1.34,z),(x,BX,z),.013,7,.5),(.50,.50,.47),.05,.3,0,grp='pillar'); ob('switch',*mbox((x+s*.018,1.27,z),(.045,.12,.075),.2),(.50,.50,.46),.04,.35,0,grp='pillar')
# --- where one cannot go
WL+=[[-12,-9,70,0],[-12,Z,70,Z+9],[-.18,0,0,z0],[-.18,z1,0,ST[0]],[-.18,ST[1],0,Z],[-4.6,0,-.0,e0],[-4.6,e1,-.18,s0],[-12,e0-.1,Dx,e1+.1],[-12,s0-.1,-2.6,s1+.1],[-2.6,s1,-.18,Z],[-2.62,s0,-1.45,s1],[X,0,70,r0],[X,r1,70,Z],[xs-.05,r0,70,r1],[X-.08,mz-1,X,mz+1]]
for p,im in PG.items(): cv2.imwrite(f't/o{p}.png',im.round().clip(0,255).astype('u1')); cv2.imwrite(f't/om{p}.png',NG[p].round().clip(0,255).astype('u1'))
s1_=cv2.imread('t/o1.png',cv2.IMREAD_UNCHANGED)
if not json.load(open('cells.json')).get('_lin'): s1_[...,:3]=lin2(s1_[...,:3]).round().astype('u1'); cv2.imwrite('t/o1.png',s1_); c=json.load(open('cells.json')); c['_lin']=1; json.dump(c,open('cells.json','w'))
cv2.imwrite('t/om1.png',np.dstack([np.full((1024,1024),255,'u1'),np.full((1024,1024),128,'u1'),np.full((1024,1024),128,'u1')]))
hall=len(PR); PR.append((-2.2,1.25,16.6,0.,0.,0.))
for o in OB:
    c=o['v'][:,:3].mean(0)
    if c[0]<.12 and 14.4<c[2]<18.8 and 'src' not in o: o['probe']=hall
    if 'albv' in o: o['alb_v']=o.pop('albv')
pickle.dump(dict(PT=PT,OB=OB,LT=LT,COLS=COLS,dim=(X,Z,GX,ZC,CH,BX,BZ,CX,CZ),walls=[[round(float(q),3) for q in w] for w in WL],probes=PR,panes=GL),open('scene.pkl','wb')); print('things',len(OB),'corners',sum(len(o['v']) for o in OB),'triangles near',sum(len(o['lod'][0]) if 'lod' in o else len(o['i']) for o in OB),'lights',len(LT),'cars',len(PR))
