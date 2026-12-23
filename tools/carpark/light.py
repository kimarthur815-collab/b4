# turns the scene into rays: coarse mesh for bounced light, fine points for the light maps, corners for the things
import numpy as np,ctypes as C,pickle,time,cv2
C.CDLL('/usr/local/lib/python3.13/site-packages/embreex.libs/libtbb-dcf63f8c.so.12',mode=C.RTLD_GLOBAL); lib=C.CDLL('/home/claude/work/pk/bake.so'); f=lambda a:a.ctypes.data_as(C.c_void_p); A32=lambda a:np.ascontiguousarray(a,'f4')
PIG={0:.27,1:1.,2:1.,3:1.,4:1.,5:1.}
def grid(p,step):
    n,m=max(1,int(np.ceil(p['w']/step))),max(1,int(np.ceil(p['h']/step))); s,t=np.meshgrid(np.linspace(0,p['w'],n+1),np.linspace(0,p['h'],m+1)); return n,m,s,t
def texels(p,nx,ny):
    s=(np.arange(nx)+.5)/nx*p['w']; t=(np.arange(ny)+.5)/ny*p['h']; S_,T_=np.meshgrid(s,t); return p['o']+S_[...,None]*p['u']+T_[...,None]*p['v']
def norm(p): n=np.cross(p['u'],p['v']); return n/np.linalg.norm(n)
def fill(img,m):
    st=[]; a=img*m[...,None]; w=m.astype('f4')
    while min(w.shape)>1 and w.min()<=0: st.append((a,w)); s=((a.shape[1]+1)//2,(a.shape[0]+1)//2); a=cv2.resize(a,s,interpolation=cv2.INTER_AREA).reshape(s[1],s[0],-1); w=cv2.resize(w,s,interpolation=cv2.INTER_AREA).reshape(s[1],s[0])
    c=a/np.maximum(w,1e-6)[...,None]
    for a,w in st[::-1]: up=cv2.resize(c,(w.shape[1],w.shape[0]),interpolation=cv2.INTER_LINEAR).reshape(w.shape+(-1,)); k=np.clip(w,0,1)[...,None]; c=a/np.maximum(w,1e-6)[...,None]*(k>.5)+up*(k<=.5)
    return c
def run(sc,q=1.,log=print):
    t0=time.time(); PT,OB,LT=sc['PT'],sc['OB'],sc['LT']; V=[];N=[];A=[];T=[];EM=[];o=0
    for p in PT:
        n,m,s,t=grid(p,.24 if p['kind']!='hall' else .2); P=p['o']+s[...,None]*p['u']+t[...,None]*p['v']; K=np.arange((n+1)*(m+1)).reshape(m+1,n+1)+o; k=P.reshape(-1,3); V.append(k); N.append(np.tile(norm(p),(len(k),1))); al=np.array(p['tint'])*PIG[p['ly']]; A.append(np.tile(al,(len(k),1))); EM.append(np.zeros((len(k),4))); T.append(np.stack([K[:-1,:-1],K[:-1,1:],K[1:,1:],K[:-1,:-1],K[1:,1:],K[1:,:-1]],-1).reshape(-1,3)); o+=len(k)
    nb=o; rng=[]
    for b in OB:
        v=b['v']; rng.append((o,o+len(v))); 
        V.append(v[:,:3]); N.append(v[:,3:6]); A.append(b['alb_v'] if 'alb_v' in b else np.tile(np.array(b.get('alb',b['col']))[:3],(len(v),1)) if b.get('vc') is None else b['vc'][:,:3]); e=np.zeros((len(v),4)); 
        if b['em'] is not None and not b.get('listed',b['cls']==4): e[:,:3]=b['em'][0]
        EM.append(e)
        if b['cast']: T.append(b['i']+o)
        o+=len(v)
    V=A32(np.concatenate(V));N=np.concatenate(N);N=A32(N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9));A=A32(np.concatenate(A));EM=A32(np.concatenate(EM));T=np.ascontiguousarray(np.concatenate(T),'u4'); lib.init(C.c_long(len(V)),f(V),C.c_long(len(T)),f(T)); log('corners',len(V),'triangles',len(T),round(time.time()-t0,1),'s')
    L=np.zeros((len(LT),16),'f4')
    for k,l in enumerate(LT):
        L[k,0]=0 if l[0]=='tube' else 1; L[k,1:4]=l[1]; L[k,4:7]=l[2]
        if l[0]=='tube': L[k,10:13]=l[3]; L[k,13]=l[4]; L[k,14]=l[5]
        else: L[k,7:10]=l[3]; L[k,10:13]=l[4]; L[k,14]=l[5]
        L[k,15]=6e-5
    def direct(P,Nn,ns): P=A32(P);Nn=A32(Nn);O=np.zeros((len(P),4),'f4'); lib.direct(C.c_long(len(P)),f(P),f(Nn),len(L),f(L),ns,C.c_float(.004),f(O)); return O
    A4=np.c_[A,A@np.array([.3,.6,.1],'f4')].astype('f4'); lw=np.array([.3,.6,.1],'f4')
    def gather(P,Nn,nr,B): P=A32(P);Nn=A32(Nn);O=np.zeros((len(P),4),'f4');b=np.zeros(len(P),'f4'); lib.gather(C.c_long(len(P)),f(P),f(Nn),nr,f(B),C.c_float(.006),C.c_float(200),f(O),f(b)); return O,b
    E0=direct(V,N,10); E=E0.copy(); log('lamps on the coarse mesh',round(time.time()-t0,1),'s')
    for it in range(4):
        B=A32(np.minimum(E*A4/np.pi,.13)+EM); G_,bad=gather(V,N,int(144*q) if it<3 else int(324*q),B); E=E0+G_; log('bounce',it+1,'mean',G_[:nb].mean(0).round(4).tolist(),round(time.time()-t0,1),'s')
    B=A32(np.minimum(E*A4/np.pi,.13)+EM); maps=[]
    for p in PT:
        nx,ny=max(2,int(np.ceil(p['w']/p['lm']))),max(2,int(np.ceil(p['h']/p['lm']))); p['nx'],p['ny']=nx,ny; nn=norm(p); c=max(p['lm']*2.4,.05)/max(q,.3)**.5; gx,gy=max(2,int(np.ceil(p['w']/c))),max(2,int(np.ceil(p['h']/c))); P=texels(p,gx,gy).reshape(-1,3); g,bad=gather(P,np.tile(nn,(len(P),1)),int(256*q),B); g=g.reshape(gy,gx,4); ok=(bad.reshape(gy,gx)<.25); g=fill(g,ok.astype('f4')) if not ok.all() and ok.any() else g
        # calm the grain where neighbours agree
        d=g.copy()
        if min(gx,gy)>3:
            l=np.log(d@np.array([.3,.6,.1,.0],'f4')+1e-5); w=np.zeros((gy,gx),'f4'); a=np.zeros_like(d)
            for dy in range(-2,3):
                for dx in range(-2,3): yy=np.clip(np.arange(gy)+dy,0,gy-1); xx=np.clip(np.arange(gx)+dx,0,gx-1); k=np.exp(-(dx*dx+dy*dy)/3.5-(l[yy][:,xx]-l)**2/.03); a+=d[yy][:,xx]*k[...,None]; w+=k
            d=a/w[...,None]
        ind=cv2.resize(d,(nx,ny),interpolation=cv2.INTER_CUBIC if min(gx,gy)>3 else cv2.INTER_LINEAR).reshape(ny,nx,4); P=texels(p,nx,ny).reshape(-1,3); up=p['kind'] in('slab','beam'); e=direct(P,np.tile(nn,(len(P),1)),int((56 if up else 16)*max(q,.4))).reshape(ny,nx,4); e=cv2.GaussianBlur(e,(0,0),1.3 if up else .55,borderType=cv2.BORDER_REPLICATE).reshape(ny,nx,4) if min(nx,ny)>4 else e; maps.append(np.maximum(ind+e,0).astype('f4'))
    log('light maps',round(sum(m.shape[0]*m.shape[1] for m in maps)/1e6,2),'M dots',round(time.time()-t0,1),'s')
    vl=[]; P=V[nb:]; Nn=N[nb:]; g,_=gather(P,Nn,int(256*q),B); e=direct(P,Nn,int(20*max(q,.5))); al=np.maximum(g+e,0); 
    for (a,b_) in rng: vl.append(al[a-nb:b_-nb])
    log('things',len(P),round(time.time()-t0,1),'s'); return dict(maps=maps,vl=vl,V=V,T=T,B=B,N=N,nb=nb,lib=lib)
def cast(P,D): P=A32(P);D=A32(D);O=np.zeros((len(P),5),'f4'); lib.cast(C.c_long(len(P)),f(P),f(D),f(O)); return O
if __name__=='__main__':
    import sys; sc=pickle.load(open('scene_a.pkl','rb')); q=float(sys.argv[1]) if len(sys.argv)>1 else .3; r=run(sc,q); m=r['maps'][0]; print('floor',m.shape,m.mean((0,1)).round(4),np.percentile(m[...,1],[1,50,99]).round(4)); v=np.clip(m[...,:3]+m[...,3:]*np.array([1,1,.95]),0,None); cv2.imwrite('z1.jpg',cv2.resize((np.clip(v[...,::-1]/.25,0,1)**.45*255).astype('u1'),(1215,830),interpolation=cv2.INTER_AREA))
