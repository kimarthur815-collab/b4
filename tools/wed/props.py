# flowers, ribbons, cloth: small shapes made of sheets. every part: points, normals, places on the picture (0..1), triangles
import numpy as np
rng=np.random.default_rng(11); un=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# where on the picture each stuff is: x0,y0,x1,y1
PATCH=dict(petal=(.004,.004,.246,.246),leaf=(.254,.004,.496,.246),satin=(.504,.004,.746,.246),stem=(.754,.004,.996,.246),runner=(.004,.254,.496,.996),gold=(.504,.254,.746,.496),cone=(.754,.254,.996,.496),bulb=(.504,.504,.746,.746))
def grid(P,U,patch):
    m,n=P.shape[:2]; du=np.gradient(P,axis=0); dv=np.gradient(P,axis=1); N=un(np.cross(du,dv)); i=np.arange(m*n).reshape(m,n); q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); x0,y0,x1,y1=PATCH[patch]; return P.reshape(-1,3),N.reshape(-1,3),np.stack([x0+(x1-x0)*np.clip(U[...,0],0,1),y0+(y1-y0)*np.clip(U[...,1],0,1)],-1).reshape(-1,2),np.concatenate([q[:,:3],q[:,[0,2,3]]])
def join(L): V,N,U,F=[],[],[],[]; n=0; [ (V.append(v),N.append(a),U.append(u),F.append(f+k)) for (v,a,u,f),k in zip(L,np.cumsum([0]+[len(l[0]) for l in L[:-1]])) ]; return tuple(map(np.concatenate,(V,N,U,F)))
def frame(d,g=0): d=un(np.asarray(d,float)); a=np.array([0,1.,0]) if abs(d[1])<.95 else np.array([1.,0,0]); x=un(np.cross(a,d)); z=np.cross(x,d); c,s=np.cos(g),np.sin(g); return np.stack([x*c+z*s,d,z*c-x*s],1) # columns: side, along, other side
def put(part,p,d=(0,1,0),g=0,s=1.): V,N,U,F=part; R=frame(d,g); return (V*s)@R.T+np.asarray(p),N@R.T,U,F
def rose(n=13,a=3,b=3,open_=1.):
    L=[]
    for k in range(n):
        t=(k+.5)/n; u,v=np.meshgrid(np.linspace(-1,1,a+1),np.linspace(0,1,b+1),indexing='ij'); an=k*2.399+rng.normal(0,.12); tilt=np.radians(8+78*t**1.25*open_)+rng.normal(0,.05); h=(1.0-.14*t)*rng.uniform(.93,1.05); wr=np.interp(t,[0,.3,.6,1],[2.3,1.6,1.05,.80]); shp=np.sin(np.pi*(.16+.62*v))**.8*(1-.10*np.abs(u)**3*(v>.7)); s=v**.9; curl=ss(.72,1.,v)*t*.55
        rt=(.045+.56*t**1.25)*open_; shut=max(0,1-t/.42); lip=ss(.66,1.,v)*(.02+.34*t**1.2); rad=rt*(1-np.exp(-4.2*s))/(1-np.exp(-4.2))*(.72+.28*s)*(1-.55*shut*s**2)+lip-.045*np.abs(u)**2*(1-t)+.015*np.cos(3*np.pi*u)*t*v; h=(1.02-.44*t)*rng.uniform(.95,1.04); y=h*s**1.10-lip*(.30+1.0*t)-.07*np.abs(u)**2*v; ang=an+u*wr*shp; P=np.stack([rad*np.cos(ang),y,rad*np.sin(ang)],-1); L.append(grid(P,np.stack([(u+1)/2,v],-1),'petal'))
    return join(L)
def leaf(l=1.,w=.42,m=3): u,v=np.meshgrid(np.linspace(-1,1,3),np.linspace(0,1,m+1),indexing='ij'); P=np.stack([u*w*.5*np.sin(np.pi*np.clip(v,.03,.985))**.7,v*l*.9,-.28*v**2*l+.16*np.abs(u)*w],-1); return grid(P,np.stack([(u+1)/2,v],-1),'leaf')
def tube(path,r,patch,k=6): path=np.asarray(path,float); d=un(np.gradient(path,axis=0)); rr=np.broadcast_to(r,(len(path),)); A=np.linspace(0,2*np.pi,k+1); P=[]; [P.append(p+(frame(t)@np.stack([np.cos(A),0*A,np.sin(A)]*1)).T*q) for p,t,q in zip(path,d,rr)]; P=np.array(P); u=np.stack(np.meshgrid(np.linspace(0,1,len(path)),np.linspace(0,1,k+1),indexing='ij'),-1); v,n,uu,f=grid(P,u[...,::-1],patch); c=np.repeat(path,k+1,0); n=un(v-c); return v,n,uu,f
def ribbon(path,w,side,patch='satin'): path=np.asarray(path,float); side=np.broadcast_to(np.asarray(side,float),path.shape); P=np.stack([path-side*w/2,path,path+side*w/2],0); u,v=np.meshgrid(np.linspace(0,1,3),np.linspace(0,1,len(path)),indexing='ij'); return grid(P,np.stack([u,v],-1),patch)
def bow(s=1.):
    L=[]
    for q in (-1,1):
        t=np.linspace(0,2*np.pi,13); L.append(ribbon(np.stack([q*(.5-.5*np.cos(t))*.62,.20*np.sin(t)+.05*(1-np.cos(t)),.05*np.sin(t*.5)],1)*s,.24*s,un(np.array([0,.25*q,1.]))))
        t=np.linspace(0,1,9); L.append(ribbon(np.stack([q*(.05+.24*t+.05*np.sin(t*7)),-1.35*t,.04+.08*np.sin(t*5+q)],1)*s,.22*s,un(np.stack([.85+0*t,.1+0*t,.5*np.cos(t*4)],1))))
    return join(L)
def bunch(n,R,size,seg,up=(0,1,0),half=1.,leaves=8,fill=0):
    L=[]; F=frame(up); gold=np.pi*(3-5**.5)
    for i in range(n): y=1-(i+.5)/n*half*1.05; r=np.sqrt(max(0,1-y*y)); d=F@np.array([r*np.cos(i*gold),y,r*np.sin(i*gold)]); L.append(put(rose(*seg,open_=rng.uniform(.75,1.05)),d*R*rng.uniform(.80,.95),d+rng.normal(0,.10,3),rng.uniform(0,6),size*rng.uniform(.88,1.12)))
    for i in range(leaves): a=i/leaves*2*np.pi+rng.normal(0,.2); d=F@np.array([np.cos(a),rng.uniform(-.35,.15),np.sin(a)]); L.append(put(leaf(),d*R*.62,d+F[:,1]*rng.uniform(-.1,.5),rng.uniform(-.6,.6),size*rng.uniform(1.35,1.85)))
    for i in range(fill): d=un(rng.normal(size=3)); d=d if d@F[:,1]>-.1 else -d; L.append(put(rose(5,2,2,.6),d*R*1.10,d,rng.uniform(0,6),size*.30))
    return join(L)
def bouquet():
    C=np.array([.163,.668,.0]); up=un(np.array([.62,.78,0])); L=[]; b=bunch(19,.052,.0285,(19,4,3),up,1.15,10,16); L.append((b[0]+C,)+b[1:])
    for i in range(9): a=i*2.4; F=frame(up); q=F[:,0]*np.cos(a)*.010+F[:,2]*np.sin(a)*.010; L.append(tube([C+q*1.6-up*.01,C+q-up*.055,C+q*1.5-up*.115+np.array([0,-.004*(i%3),0])],.0028,'stem',5))
    t=tube([C-up*.040,C-up*.060,C-up*.078],[.0165,.0150,.0165],'satin',10); L.append(t); w=bow(.052); L.append(put(w,C-up*.050+np.array([.016,-.004,0]),(0,1,0),np.pi/2,1.)); return join(L)
def stage():
    # metres. x: up the aisle, z: across, 0 is its middle
    L=[]; x=np.arange(3.0,25.81,.24); z=np.linspace(-.76,.76,9); X,Z=np.meshgrid(x,z,indexing='ij'); Y=.007+.006*np.clip(np.sin(X*2.3+1.7*np.sin(Z*2.1+X*.4))*np.sin(X*.9+Z*3.),0,1)+.004*np.clip(np.sin(X*7.1+Z*5.),.4,1); 
    for i in range(0,len(x)-1,8): j=slice(i,min(i+9,len(x))); L.append(grid(np.stack([X[j],Y[j],Z[j]+.012*np.sin(X[j]*.9)],-1),np.stack([(Z[j]+.76)/1.52,(X[j]-X[j][0,0])/1.92],-1),'runner'))
    L=[(v,np.where(n[:,1:2]<0,-n,n),u,f) for v,n,u,f in L]
    small=[bunch(13,.105,.056,(9,2,2),(0,1,.25),1.15,8,7) for _ in range(3)]; XS=[4.6,7.3,10.0,12.7,15.4,18.1,20.8]
    for q in (-1,1):
        for k,x_ in enumerate(XS): p=np.array([x_,.690,q*1.22]); L.append(put(small[k%3],p,(0,1,0),0 if q<0 else np.pi)); L.append(put(bow(.17),p+np.array([0,-.10,-q*.09]),(0,1,0),0,1.))
        for a,b in zip(XS[:-1],XS[1:]): t=np.linspace(0,1,15); s=np.stack([a+(b-a)*t,.66-.30*4*t*(1-t),q*(1.22+.02*np.sin(t*9))+0*t],1); L.append(ribbon(s,.10,un(np.stack([0*t,np.cos(t*3-1.5),.45*np.sin(t*7+q)],1))))
    A_=np.linspace(0,2*np.pi,15); prof=[(.0,.150),(.03,.146),(.62,.034),(.66,.0301)]; P=np.array([[[r*np.cos(a),y,r*np.sin(a)] for a in A_] for y,r in prof]); U=np.array([[[a/2/np.pi,1-y/.66] for a in A_] for y,r in prof]); cone=grid(P[::-1],U[::-1],'cone'); c_=.185; base=[grid(np.array([[[-c_,.022,-c_],[-c_,.022,c_]],[[c_,.022,-c_],[c_,.022,c_]]]),np.full((2,2,2),.985),'cone')]+[grid(np.array([[[a*c_,0,b*c_],[a*c_,.022,b*c_]],[[c*c_,0,d*c_],[c*c_,.022,d*c_]]]),np.full((2,2,2),.985),'cone') for a,b,c,d in ((-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1))]; base=[(v,np.where((n@np.array([0,1.,0]))[:,None]<0,-n,n),u,f) for v,n,u,f in base]; cone=join([cone]+base)
    for q in (-1,1):
        for x_ in XS: L.append(put(cone,(x_,0,q*1.22),(0,1,0),rng.uniform(-.15,.15)))
    # the arch: a hoop with flowers all the way round, thicker on one side
    A=np.linspace(np.radians(-12),np.radians(192),30); H=lambda a:np.array([25.0,1.16+1.24*np.sin(a),1.24*np.cos(a)]); path=[np.array([25.0,.0,1.21])]+[H(a) for a in A]+[np.array([25.0,.0,-1.21])]; L.append(tube(path,.022,'gold',6))
    pool=[rose(9,2,2,rng.uniform(.8,1.05)) for _ in range(5)]
    for i in range(300):
        a=np.radians(rng.uniform(-10,190)); w=.45+.55*max(0,np.sin(a*1.0+.9)); 
        if rng.random()>w: continue
        d=un(rng.normal(size=3)); d[0]=-abs(d[0]) if rng.random()<.6 else abs(d[0]); L.append(put(pool[i%5],H(a)+d*rng.uniform(.03,.10),d,rng.uniform(0,6),rng.uniform(.055,.095)))
        if i%3==0: d=un(rng.normal(size=3)); L.append(put(leaf(),H(a)+d*.05,d,rng.uniform(0,6),rng.uniform(.13,.20)))
    # two cloths, gathered at the sides
    for q in (-1,1):
        T_,S_=np.meshgrid(np.linspace(0,1,22),np.linspace(0,1,19),indexing='ij'); a=np.radians(88-74*S_); top=np.stack([0*a,1.16+1.22*np.sin(a),1.22*np.cos(a)],-1); tie=np.stack([0*S_,.98+.05*S_,1.10+.10*S_],-1); foot=np.stack([0*S_,.02+0*S_,.86+.52*S_],-1); u=np.clip(T_/.55,0,1)[...,None]; w=np.clip((T_-.55)/.45,0,1)[...,None]; g=u**1.35; P=top*(1-g)+tie*g; P=P*(1-w)+(tie*(1-w)+foot*w)*w if False else np.where(T_[...,None]<=.55,P,tie*(1-w**.8)+foot*w**.8); P[...,1]-=.16*np.sin(np.pi*u[...,0])*(1-S_)*(T_<=.55); fold=(.012+.045*np.sin(np.pi*u[...,0]*.9)*(T_<=.55)+.050*w[...,0]); P[...,0]=25.0+np.sin(S_*2*np.pi*4.5+.6*np.sin(T_*5))*fold; P[...,2]*=q; L.append(grid(P,np.stack([S_,T_],-1),'satin')); L.append(tube([np.array([25.0+.07*np.cos(b),1.0+.01*np.sin(b*2),q*(1.15+.085*np.sin(b))]) for b in np.linspace(0,2*np.pi,11)],.018,'gold',5)); L.append(put(small[0],(24.94,1.02,q*1.13),(-1,.5,0),0,.8))
    # small lamps on a string, from beam to beam
    global BULBS; BULBS=[]
    for q in (-1,1):
        W_=[]; 
        for k in range(6): x0=1.6+k*4.05; t=np.linspace(0,1,12,endpoint=False); W_+= [np.array([x0+4.05*b,2.62-.40*4*b*(1-b),q*(1.75+.10*np.sin(b*9+k))]) for b in t]
        W_=np.array(W_); L.append(tube(W_,.0045,'stem',3))
        for p in W_[1::1]: BULBS.append((p-[0,.055,0]).round(3).tolist()); A8=np.linspace(0,2*np.pi,7); L.append(grid(np.array([[[p[0]+r*np.cos(a),p[1]-.030-y,p[2]+r*np.sin(a)] for a in A8] for y,r in ((0,.012),(.014,.022),(.034,.024),(.050,.001))]),np.zeros((4,7,2))+.5,'bulb'))
    # petals that have fallen
    for i in range(170): u,v=np.meshgrid([-1,0,1],[0,.5,1.],indexing='ij'); P=np.stack([u*.020*np.sin(np.pi*(.2+.6*v)),.004+.010*np.abs(u)**2+.004*(v-.5)**2*4,(v-.5)*.044],-1); g=grid(P,np.stack([(u+1)/2,v],-1),'petal'); a=rng.uniform(0,6.3); R=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]); L.append((g[0]@R.T+np.array([rng.uniform(3.4,25.4),.010,rng.normal(0,.46)]),np.where((g[1]@R.T)[:,1:2]<0,-(g[1]@R.T),g[1]@R.T),g[2],g[3]))
    return join(L)
def shade(s):
    # a flower among flowers is darker towards the middle of its bunch
    from scipy.spatial import cKDTree as KD; f=(s[2][:,0]<.5)&(s[2][:,1]<.25)&(s[0][:,1]>.1); P=s[0][f]; k=KD(P); c=np.array([P[i].mean(0) for i in k.query_ball_point(P[::1],.11,workers=4)]); d=np.linalg.norm(P-c,axis=1); o=np.ones(len(s[0])); o[f]=.34+.66*ss(.012,.085,d); return o
if __name__=='__main__':
    import cv2; from look import pic; b=bouquet(); s=stage(); print('bouquet',len(b[0]),len(b[3]),'stage',len(s[0]),len(s[3])); r=np.load('rig.npz')
    def col(p): u=p[2][p[3]].mean(1); return np.where((u[:,0]<.25)&(u[:,1]<.25),[[225,232,240]],np.where((u[:,0]<.5)&(u[:,1]<.25),[[50,95,60]],[[215,215,215]])[0:]) if False else np.array([[225,232,240] if (x<.25 and y<.25) else [50,95,60] if (x<.5 and y<.25) else [60,110,80] if (x>.75 and y<.25) else [205,205,205] for x,y in u],float)
    two=lambda p:(p[0],np.concatenate([p[3],p[3][:,::-1]]),np.concatenate([col(p)]*2)); V,T,c=two(b); V=np.concatenate([V,r['V']]); T=np.concatenate([T,r['T']+len(b[0])]); c=np.concatenate([c,np.full((len(r['T']),3),(170,170,185.))]); A=[pic(V,T,c,g,12,3600,520,620,at=(.1,.66,0)) for g in (0,45)]; V,T,c=two(s); A.append(pic(V,T,c,180,14,170,620,620,at=(24,1.0,0))); A.append(pic(V,T,c,150,14,700,620,620,at=(18.1,.5,-1.2))); cv2.imwrite('props.jpg',np.hstack(A))
