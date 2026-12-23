# the picture sheet: colour and shade, folds, roughness; worked out on the fine shapes and laid on the light one
from see import *; import pickle,time,xatlas,ctypes,subprocess,os,sys
from scipy.spatial import cKDTree; from scipy.ndimage import distance_transform_edt as edt
from lib2 import scene,nb; t0=time.time(); RES=1024; SS=2
q=pickle.load(open('parts.pkl','rb')); PARTS=q['PARTS']; H0=pickle.load(open('hood0.pkl','rb')); eye=H0['eye']; S=pickle.load(open('s1.pkl','rb')); HD=S['HD']
def compact(F,*A): u,i=np.unique(F,return_inverse=True); return i.reshape(-1,3),[a[u] for a in A]
a=xatlas.Atlas(); L=[]
for p in PARTS:
    f,(P,w)=compact(p['lf'],p['lp'],p['w']); p['P'],p['F'],p['Wl']=P,f,w; a.add_mesh((P*p['share']).astype(np.float32),f.astype(np.uint32))
c=xatlas.ChartOptions(); c.max_iterations=4; c.normal_deviation_weight=1.0; c.max_cost=6.; c.straightness_weight=3.; o=xatlas.PackOptions(); o.resolution=RES; o.padding=4; o.bilinear=True; o.create_image=False; o.bruteForce=False
a.generate(c,o); print('sheet',a.width,a.height,'charts',a.chart_count,'used',round(float(a.utilization),2),'sheets',a.atlas_count); big=max(a.width,a.height)
UV=[];
for k,p in enumerate(PARTS): vm,ix,uv=a[k]; uv=np.array(uv,float)*np.array([a.width,a.height])/big; p['vm'],p['ix'],p['uv']=vm.astype(int),ix.astype(int),uv
# ---------- which triangle lies under each point of the sheet
open('/tmp/rast.c','w').write('''#include <math.h>
void rast(const double*uv,const long*F,long n,int res,int*tri,float*bc,int base){ for(long k=0;k<n;k++){ const double*A=uv+2*F[3*k],*B=uv+2*F[3*k+1],*C=uv+2*F[3*k+2]; double ax=A[0]*res,ay=A[1]*res,bx=B[0]*res,by=B[1]*res,cx=C[0]*res,cy=C[1]*res; double d=(bx-ax)*(cy-ay)-(cx-ax)*(by-ay); if(fabs(d)<1e-9) continue; int x0=fmax(0,floor(fmin(fmin(ax,bx),cx)-1)),x1=fmin(res-1,ceil(fmax(fmax(ax,bx),cx)+1)),y0=fmax(0,floor(fmin(fmin(ay,by),cy)-1)),y1=fmin(res-1,ceil(fmax(fmax(ay,by),cy)+1));
 for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ double X=x+.5,Y=y+.5,u=((X-ax)*(cy-ay)-(cx-ax)*(Y-ay))/d,v=((bx-ax)*(Y-ay)-(X-ax)*(by-ay))/d,w=1-u-v; if(u>=-1e-7&&v>=-1e-7&&w>=-1e-7){ long i=(long)y*res+x; tri[i]=base+k; bc[3*i]=w; bc[3*i+1]=u; bc[3*i+2]=v; } } } }'''); subprocess.check_call(['gcc','-O3','-march=native','-shared','-fPIC','-o','/tmp/rast.so','/tmp/rast.c','-lm']); R_=ctypes.CDLL('/tmp/rast.so'); N=RES*SS
# everything together, to see who shades whom
allV=[];allF=[];k0=0
for p in PARTS:
    if p['name'] in('phone','torch'): continue
    allV.append(p['hp']); allF.append(p['hf']+k0); k0+=len(p['hp'])
AV,AF=np.vstack(allV),np.vstack(allF); ALL=scene(AV,AF)
rng=np.random.default_rng(3)
def noise(P,f,seed,oc=3,g=.5):
    r=np.random.default_rng(seed); o=np.zeros(len(P)); a_=1; s=0
    for _ in range(oc):
        G=r.random((64,64,64)).astype('f4'); Q=P*f+r.random(3)*50; i=np.floor(Q).astype(int); t=Q-i; t=t*t*(3-2*t); v=0
        for c_ in range(8): b=np.array([c_&1,c_>>1&1,c_>>2&1]); w=np.prod(np.where(b,t,1-t),1); j=(i+b)&63; v=v+w*G[j[:,0],j[:,1],j[:,2]]
        o+=v*a_; s+=a_; a_*=g; f*=2.03
    return o/s
ss=lambda a_,b,x: (lambda q:q*q*(3-2*q))(np.clip((x-a_)/(b-a_),0,1))
out=dict(col=np.zeros((N*N,3),'f4'),ao=np.ones(N*N,'f4'),nor=np.zeros((N*N,2),'f4'),ro=np.full(N*N,.9,'f4'),sk=np.zeros(N*N,'f4'),ok=np.zeros(N*N,bool))
def tex(im,uv): h,w=im.shape[:2]; x=(uv[:,0]%1)*w-.5; y=(1-uv[:,1]%1)*h-.5; r=[cv2.remap(im,x[k:k+30000].astype('f4')[None],y[k:k+30000].astype('f4')[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)[0] for k in range(0,len(x),30000)]; return np.concatenate(r).astype('f4')
for pi,p in enumerate(PARTS):
    tri_=np.full(N*N,-1,np.int32); bc=np.zeros((N*N,3),'f4'); u=np.ascontiguousarray(p['uv']); f=np.ascontiguousarray(p['ix'].astype(np.int64)); R_.rast(u.ctypes.data_as(ctypes.c_void_p),f.ctypes.data_as(ctypes.c_void_p),ctypes.c_long(len(f)),N,tri_.ctypes.data_as(ctypes.c_void_p),bc.ctypes.data_as(ctypes.c_void_p),0)
    y=np.where(tri_>=0)[0]; tr=p['ix'][tri_[y]]; b=bc[y].astype(float); lv=p['P'][p['vm']]; ln=normals(p['P'],p['F'])[p['vm']]; p['ln']=ln; P=np.einsum('nk,nkj->nj',b,lv[tr]); n=nz(np.einsum('nk,nkj->nj',b,ln[tr]))
    # the place on the fine shape
    hs=scene(p['hp'],p['hf']); hn=p['hn']; HF=p['hf']; best=np.full(len(P),9.); hp=np.zeros(len(P),int); hb=np.zeros((len(P),3)); G=nz(np.cross(p['hp'][HF[:,1]]-p['hp'][HF[:,0]],p['hp'][HF[:,2]]-p['hp'][HF[:,0]]))
    for d in (1,-1):
        for off in (0.,.003):
            h=hs.run((P-n*d*off).astype('f4'),(n*d).astype('f4'),output=True); z=h['primID']; m=(z>=0)&(h['tfar']<.02)&(np.sum(G[np.maximum(z,0)]*n,1)>.1); dd=np.abs(h['tfar']-off); m&=dd<best; best[m]=dd[m]; hp[m]=z[m]; hb[m]=np.stack([1-h['u']-h['v'],h['u'],h['v']],1)[m]
    ms=best>8
    if ms.any(): d_,i_=cKDTree(p['hp'][HF].mean(1)).query(P[ms]); hp[ms]=i_; hb[ms]=1/3
    ti=HF[hp]; at_=lambda A: np.einsum('nk,nk...->n...',hb,A[ti]); X=at_(p['hp']); Nn=nz(at_(hn)); name=p['name']; bump=None; rough=np.full(len(P),.92); skin=np.zeros(len(P))
    if name in ('hoodie','lining','edge'):
        v=at_(p['v']) if 'v' in p else X; n1=noise(X,38,5,3); n2=noise(X,420,6,2); base=np.array([.040,.0405,.0430]); col=base[None]*(1+(n1-.5)*.36+(n2-.5)*.30)[:,None]; rough=.93+0*n1
        if name=='hoodie':
            g=at_(p['tag'].astype(float)); tor=at_(p['tor']); aw=at_(p['aw']); hw=at_(p['hw']); HEM=H0['HEM']; rel=np.zeros(len(P)); dark=np.zeros(len(P))
            # ribs at the wrists and at the hem
            for s,sg in (('L',-1),('R',1)):
                A_,B_,C_=H0['ARM'][s]; e2=nz(C_-B_); on=(v[:,2]*sg>.25); q_=v-B_; q_=q_-(q_@e2)[:,None]*e2; e_a=nz(np.cross(e2,[0,1,0.])); e_b=np.cross(e2,e_a); th=np.arctan2(q_@e_a,q_@e_b); end=np.linalg.norm(C_-B_)+.012-(v-B_)@e2; r_=ss(.062,.056,end)*on; rel+=r_*np.cos(th*46); dark+=on*np.exp(-((end-.060)/.0022)**2)*.8
                # sewn on at the shoulder
                sh=(v-A_)@nz(B_-A_); 
                dark+=((v[:,2]*sg>.1)&(aw>.2))*np.exp(-((sh-.020-.03*ss(0,.12,A_[1]-v[:,1]))/.0020)**2)*.55
            th=np.arctan2(v[:,2],v[:,0]); r_=ss(HEM+.064,HEM+.058,v[:,1])*(aw<.4); rel+=r_*np.cos(th*104); dark+=(aw<.4)*np.exp(-((v[:,1]-HEM-.061)/.0022)**2)*.8
            # the pocket at the front
            yb=v[:,1]-(HEM+.066); az=np.abs(v[:,2]); half=np.where(yb<.075,.158,.158-.058*np.clip((yb-.075)/.115,0,1)); in_=(yb>0)&(yb<.190)&(az<half)&(v[:,0]>.02)&(aw<.3); d1=np.minimum(half-az,.190-yb); lin=np.exp(-((d1-.0)/.0016)**2)*(yb>-.004)*(yb<.194)*(v[:,0]>.02)*(aw<.3); open_=np.exp(-np.clip(-(half-az),0,1)/.006)*(~in_)*(yb>.075)*(yb<.190)*(v[:,0]>.02)*(aw<.3); dark+=lin*.75+open_*.45; st=np.exp(-((d1-.008)/.0010)**2)*in_; dark+=st*.35; pk=in_*1.
            # the hood is sewn to the neck, and has a seam over the middle
            dark+=(hw>.25)*np.exp(-(v[:,2]/.0018)**2)*(v[:,0]<eye[0]-.02)*.5; ny=eye[1]-.165+.10*np.clip((eye[0]-.09-v[:,0])/.12,0,1)*.6; dark+=(np.abs(v[:,2])<.13)*(aw<.3)*np.exp(-((v[:,1]-ny)/.0022)**2)*.6
            col*=(1-.30*np.clip(rel*-.5+.5,0,1)*(np.abs(rel)>0))[:,None]; col*=(1-np.clip(dark,0,1)*.62)[:,None]; bump=rel*.0011*.5-np.clip(dark,0,1)*.0012+pk*.0014+(n2-.5)*.0004
            # worn lighter where the folds stick out
            cv=(nb(p['hf'],len(p['hp']))@p['hp']/np.maximum(np.asarray(nb(p['hf'],len(p['hp'])).sum(1)).ravel(),1)[:,None]-p['hp']); cv=-np.sum(cv*p['hn'],1); 
            for _ in range(3): cv=nb(p['hf'],len(p['hp']))@cv/np.maximum(np.asarray(nb(p['hf'],len(p['hp'])).sum(1)).ravel(),1)
            col*=(1+np.clip(at_(cv)/.0006,-1,1)*.16)[:,None]
    elif name in ('face','handL','handR'):
        t=tex(p['pic'],at_(p['hu']))[:,::-1]/255.; col=np.power(t,2.2); yl=col@np.array([.3,.6,.1]); col=yl[:,None]*.22+col*.78; col*=np.array([.80,.82,.92])*.95; rough=.58+.10*noise(X,300,8,2); skin[:]=1.
        if name=='face':
            z=np.abs(X[:,2]); dy=X[:,1]-eye[1]; ez=np.abs(np.array([V_ for V_ in [HD['eye.L'][2]]])[0]) if 'eye.L' in HD else .032
            # brows
            px=np.array([ez-.019,ez-.006,ez+.010,ez+.024]); py=np.array([.0185,.0235,.0250,.0190]); by=np.interp(z,px,py); th_=np.interp(z,px,[.0046,.0048,.0036,.0016]); br=np.exp(-((dy-by)/th_)**2)*ss(px[0]-.004,px[0]+.003,z)*ss(px[3]+.004,px[3]-.002,z)*(X[:,0]>eye[0]-.03); hair_=noise(np.c_[X[:,0]*0+3,X[:,1]*260+X[:,2]*np.sign(X[:,2])*190,X[:,2]*900],1.,9,2); br*=.55+.75*hair_; col=col*(1-np.clip(br,0,.92))[:,None]+np.array([.014,.011,.010])*np.clip(br,0,.92)[:,None]
            # lids and the skin under the eyes: he has not slept
            un=np.exp(-((dy+.0165)/.0065)**2-((z-ez)/.0150)**2); col*=(1-un[:,None]*np.array([.40,.34,.26])); lid=np.exp(-((dy-.0065)/.0050)**2-((z-ez)/.0165)**2); col*=(1-.22*lid)[:,None]
            # hair: what shows of it under the edge of the hood
            hn_=noise(np.c_[X[:,0]*40,X[:,1]*30,X[:,2]*620],1.,11,3); hl=.0600+.010*(noise(X*np.array([0,0,1.]),130,12,2)-.5)*2-.016*ss(.030,.060,z); h_=ss(hl-.004,hl+.004,dy+(hn_-.5)*.022); side=ss(.066,.072,z)*ss(-.02,.0,dy); h_=np.maximum(h_,side*ss(eye[0]-.030,eye[0]-.045,X[:,0])); hc=np.array([.0125,.0105,.0100])*(.45+1.3*hn_)[:,None]; col=col*(1-h_[:,None])+hc*h_[:,None]; rough=rough*(1-h_)+.62*h_; skin*=1-h_
            ph=np.exp(-((dy+.0670)/.0075)**2-(z/.020)**2); col*=(1-.24*ph)[:,None]
            # lips: less paint
            rr_=t[:,0]/np.maximum(t[:,1],.02); li=ss(1.42,1.70,rr_)*ss(-.106,-.098,dy)*ss(-.060,-.066,dy)*ss(.034,.026,z); g_=col@np.array([.3,.6,.1]); col=col*(1-.62*li)[:,None]+(g_[:,None]*np.array([1.12,.92,.88]))*(.62*li)[:,None]
    elif name=='eyes':
        t=tex(p['pic'],at_(p['hu']))[:,::-1]/255.; col=np.power(t,2.2); yl=col@np.array([.3,.6,.1]); col=(yl[:,None]*.72+col*.28)*np.array([.52,.50,.48]); rough[:]=.20; 
    elif name=='jeans': t=tex(p['pic'],at_(p['hu']))[:,::-1]/255.; col=np.power(t,2.2); yl=col@np.array([.3,.6,.1]); col=(yl[:,None]*.55+col*.45)*np.array([.40,.43,.50]); rough[:]=.90
    elif name=='shoes': t=tex(p['pic'],at_(p['hu']))[:,::-1]/255.; col=np.power(t,2.2); yl=col@np.array([.3,.6,.1]); col=yl[:,None]*np.array([.30,.30,.32])+.012; rough[:]=.70
    elif name=='cords': al=(X[:,1].max()-X[:,1]); tw=np.sin(al*2*np.pi/.0042+np.arctan2(n[:,2],n[:,0])*2); col=np.array([.150,.145,.138])[None]*(.82+.18*tw)[:,None]; tip=ss(.158,.162,al)*(X[:,2]<0)+ss(.178,.182,al)*(X[:,2]>0); col=col*(1-tip[:,None])+np.array([.035,.035,.036])*tip[:,None]; rough[:]=.80
    elif name=='torch':
        al=(X-p['cen'])@p['ax']; col=np.full((len(P),3),.012); kn=(np.sin(al*2*np.pi/.0036)>0)*((al>-.045)&(al<.035)); col*=(1+.5*kn)[:,None]; rough[:]=.42; glass=al>.0815; col[glass]=[.55,.55,.52]; rough[glass]=.12
    else: col=np.full((len(P),3),.010); rough[:]=.25
    # shade: how much of the room each point can see
    ao=np.zeros(len(P)); g0=nz(Nn)
    if name not in('phone','torch'):
        for _ in range(56): d=nz(g0*1.02+nz(rng.normal(size=g0.shape))); h=ALL.run((X+g0*.0016).astype('f4'),d.astype('f4'),output=True); ao+=np.where(h['primID']>=0,np.clip(1-h['tfar']/.30,0,1)**.7,0)
        ao=1-ao/56
    else: ao[:]=.9
    if name=='lining': ao*=.72
    # relief drawn into the folds: a slope from the height at neighbouring points of the sheet
    if bump is not None:
        Hh=np.zeros(N*N,'f4'); Hh[y]=bump; K_=np.zeros(N*N,'f4'); K_[y]=1; Hh=Hh.reshape(N,N); K_=K_.reshape(N,N); PX=np.zeros((N*N,3),'f4'); PX[y]=X; PX=PX.reshape(N,N,3); sx=np.roll(Hh,-1,1)-np.roll(Hh,1,1); sy=np.roll(Hh,-1,0)-np.roll(Hh,1,0); kx=(np.roll(K_,-1,1)*np.roll(K_,1,1)); ky=(np.roll(K_,-1,0)*np.roll(K_,1,0)); dx=np.roll(PX,-1,1)-np.roll(PX,1,1); dy_=np.roll(PX,-1,0)-np.roll(PX,1,0); lx=np.maximum(np.sum(dx*dx,2),1e-9); ly=np.maximum(np.sum(dy_*dy_,2),1e-9); gr=(dx*(sx*kx/lx)[...,None]+dy_*(sy*ky/ly)[...,None]).reshape(-1,3)[y]; ln_=np.linalg.norm(gr,axis=1,keepdims=True); gr=gr*np.minimum(1,.9/np.maximum(ln_,1e-9)); Nn=nz(Nn-gr)
    # into the frame the game works out on the spot
    a0,a1,a2=lv[tr[:,0]],lv[tr[:,1]],lv[tr[:,2]]; e1,e2=a1-a0,a2-a0; u1,u2=p['uv'][tr[:,1]]-p['uv'][tr[:,0]],p['uv'][tr[:,2]]-p['uv'][tr[:,0]]; sw=np.sum(np.cross(e1,e2)*n,1)<0; e1[sw],e2[sw]=e2[sw].copy(),e1[sw].copy(); u1[sw],u2[sw]=u2[sw].copy(),u1[sw].copy(); Xx,Yy=np.cross(e2,n),np.cross(n,e1); t=Xx*u1[:,:1]+Yy*u2[:,:1]; bb=Xx*u1[:,1:2]+Yy*u2[:,1:2]; iv=1/np.sqrt(np.maximum(np.maximum(np.sum(t*t,1),np.sum(bb*bb,1)),1e-30)); t*=iv[:,None]; bb*=iv[:,None]; M=np.stack([t,bb,n],2); dt=np.linalg.det(M); bad=np.abs(dt)<1e-3; M[bad]=np.eye(3); w_=Nn; x=np.linalg.solve(M,w_[...,None])[...,0]; x=nz(x); x[bad]=[0,0,1]; x[:,2]=np.maximum(x[:,2],.12); x=nz(x)
    out['col'][y]=col; out['ao'][y]=ao; out['nor'][y]=x[:,:2]; out['ro'][y]=rough; out['sk'][y]=skin; out['ok'][y]=True; print(name,len(y),'missed',round(ms.mean()*100,1),'shade',ao.mean().round(2),round(time.time()-t0,1)); sys.stdout.flush()
def down(v): v=v.reshape(N,N,-1); k=out['ok'].reshape(N,N).astype('f4'); a_=cv2.resize(v*k[...,None],(RES,RES),interpolation=cv2.INTER_AREA).reshape(RES,RES,-1); kk=cv2.resize(k,(RES,RES),interpolation=cv2.INTER_AREA); ok=kk>.15; r=a_/np.maximum(kk,1e-6)[...,None]; i=edt(~ok,return_distances=False,return_indices=True); return r[i[0],i[1]]
C=down(out['col']); AO=down(out['ao'][:,None])[...,0]; NO=down(out['nor']); RO=down(out['ro'][:,None])[...,0]; SK=down(out['sk'][:,None])[...,0]
A8=np.dstack([np.sqrt(np.clip(C,0,1)),np.clip(AO,0,1)]); B8=np.dstack([NO*.5+.5,RO,SK]); A8=np.round(np.clip(A8,0,1)*255).astype('u1'); B8=np.round(np.clip(B8,0,1)*255).astype('u1'); pickle.dump(dict(A=A8,B=B8,PARTS=[{k:p[k] for k in('name','P','F','Wl','vm','ix','uv','ln')} for p in PARTS],LENS=q['LENS'],phone=q['phone']),open('baked.pkl','wb')); cv2.imwrite('../out/meA.png',A8[...,2::-1]); cv2.imwrite('../out/meB.png',B8[...,2::-1]); cv2.imwrite('../out/meAO.png',A8[...,3]); print('done',round(time.time()-t0,1))
