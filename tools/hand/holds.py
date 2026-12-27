# builds m/d/holds.json: one hand in a sleeve, closed around different things. skin, relief and shape of the net are shared, only places, directions and shadows belong to each way of holding
import json,sys,os,base64,time
from fp import *
from make_palm import skin,sleeve,place,relief,spread,fill,noise,ss,AW,HH,SW
import cv2
SH=1280-HH; TH_=192; AH_=1280+TH_   # hand above, sleeve below it, torch at the bottom
b64=lambda x: base64.b64encode(x).decode()
def topology():
    V0,V1,F1,T,FT,J,Jp,ax=hand({}); wr,B=frame(Jr,ax0[2]); Vm=(V1-wr)@B.T; a,b,u,fu=subdivide(Vm,F1,T,FT); n=normals(a,b)
    if np.dot(np.cross(a[b[0][1]]-a[b[0][0]],a[b[0][2]]-a[b[0][0]]),n[b[0][0]])<0: b=b[:,::-1]; fu=fu[:,::-1]
    key=fu.reshape(-1); vi=b.reshape(-1); K=np.stack([vi,key],1); un,inv=np.unique(K,axis=0,return_inverse=True); inv=inv.reshape(-1); f=inv.reshape(-1,4); tri=np.vstack([f[:,[0,1,2]],f[:,[0,2,3]]]); return dict(V0=V0,F1=F1,T=T,FT=FT,J=J,b=b,un=un,tri=tri,uv=place(u)[un[:,1]],a=a)
def orient(b,a,n0):
    n=normals(a,b); return n
def posed(P,Q):
    V0,V1,F1,T,FT,J,Jp,ax=hand(P); wr,B=frame(Jr,ax0[2]); Vm=(V1-wr)@B.T; a,b,u,fu=subdivide(Vm,F1,T,FT); n=normals(a,Q['b']); c=a[Q['b'][0]]; 
    if np.dot(np.cross(c[1]-c[0],c[2]-c[0]),n[Q['b'][0][0]])<0: n=-n
    return a,n
def ao(parts,nd=420,bias=.0009):
    V=np.vstack([p[0] for p in parts]); N=np.vstack([p[1] for p in parts]); F=[]; o=0
    for p in parts: F.append(p[2]+o); o+=len(p[0])
    A=shade(V,N,np.vstack(F),nd,bias); r=[]; o=0
    for p in parts: r.append(A[o:o+len(p[0])]); o+=len(p[0])
    return r
def torch_sheet():
    """u runs along the torch, v around it. black anodised aluminium: diamonds cut into the grip, bare metal where the edges are worn"""
    from torch_mesh import PROF
    p=np.array(PROF,float); d=np.r_[0,np.cumsum(np.hypot(np.diff(p[:,0]),np.diff(p[:,1])))]; L=d[-1]; x=(np.arange(AW)+.5)/AW*L; t=np.interp(x,d,p[:,0]); r=np.interp(x,d,p[:,1]); th=(np.arange(TH_)+.5)/TH_*2*np.pi; T_=np.repeat(t[None],TH_,0); X_=np.repeat(x[None],TH_,0); R_=np.repeat(r[None],TH_,0); H_=np.repeat(th[:,None],AW,1)
    n1=noise(TH_,AW,60,4,.55,71); n2=noise(TH_,AW,7,3,.6,72); n3=noise(TH_,AW,2.6,2,.6,73)
    grip=ss(-41,-39.5,T_)*ss(41,39.5,T_); s=H_*13.4; k=2*np.pi/2.6; w1=np.abs(((s+T_)/2.6)%1-.5)*2; w2=np.abs(((s-T_)/2.6)%1-.5)*2; dia=np.minimum(w1,w2); knurl=ss(0,.75,dia)*grip # grooves both ways
    slope=np.abs(np.gradient(np.interp(np.arange(AW)/AW*L,d,np.arange(len(d)))) )*0
    bend=np.zeros(len(p)); a=np.arctan2(np.diff(p[:,1]),np.diff(p[:,0])); bend[1:-1]=np.diff(a); wear=np.zeros(AW)
    for q in range(1,len(p)-1):
        if bend[q]<-.12: wear+=min(1.,-bend[q]*1.1)*np.exp(-((x-d[q])/.42)**2) # corners that stand out
    wear=np.clip(wear,0,1)[None]; worn=ss(.50,.86,wear*(.55+.9*n2)*(.7+.6*n1)); worn=np.maximum(worn,.55*grip*ss(.80,1.,dia)*ss(.52,.74,n1)*ss(.35,.6,n2)); scr=np.zeros((TH_,AW),'f4'); g=np.random.default_rng(8)
    for i in range(46): x0,y0=g.uniform(0,AW),g.uniform(0,TH_); a=g.normal(0,.5); l=g.uniform(8,60); cv2.line(scr,(int(x0),int(y0)),(int(x0+np.cos(a)*l),int(y0+np.sin(a)*l*.5)),float(g.uniform(.15,.6)),1,cv2.LINE_AA)
    base=np.array([.0125,.0120,.0115])*(1+.5*(n1-.5)+.35*(n2-.5))[...,None]; base=base*(1-.35*(1-knurl)*grip)[...,None]; tail=ss(-59.5,-61,T_)[...,None]; base=base*(1-tail)+np.array([.0085,.0085,.0088])*tail
    m=np.clip(worn+scr*.30*(1-tail[...,0]),0,1)[...,None]; c=base*(1-m)+np.array([.26,.26,.265])*(.75+.5*n3)[...,None]*m; dust=ss(.52,.80,n1)*.018*(1-m[...,0]); c=c+dust[...,None]*np.array([.62,.72,.80])
    glass=ss(100.6,101.3,T_)*(R_<17.4); c=c*(1-glass[...,None])+np.array([.75,.80,.80])*glass[...,None]
    ro=.40+.16*(n2-.5)+.28*dust*30*.4; ro=ro*(1-tail[...,0])+.72*tail[...,0]; ro=np.clip(ro-.05*m[...,0],.2,.95); rel=knurl*.16+(n3-.5)*.012-scr*.03; nor=relief(rel,L/AW,2*np.pi*14/TH_,.9); return c,nor,ro,d,L
def torch_uv(n):
    V,F,N,d,T_,R_,th=torch(n); L=d[-1]; u=np.repeat((d/L)[:,None],n+1,1); v=np.repeat((np.linspace(0,1,n+1))[None],len(d),0); return V,F,N,np.stack([u.reshape(-1)*AW,1280+v.reshape(-1)*TH_],1)
def sheets(Q,sl):
    c,rel,ro,on,_=skin(Q['V0'],Q['F1'],Q['T'],Q['FT'],Q['J']); col=np.zeros((AH_,AW,3),'f4'); nor=np.zeros((AH_,AW,3),'f4'); nor[...,2]=1; rough=np.full((AH_,AW),.6,'f4'); col[:HH]=fill(c.astype('f4'),on); nor[:HH]=relief(rel,.26); rough[:HH]=ro
    sv,sf,suv,sn,scol,snor,sro=sl; col[HH:1280]=(scol*1.)**2; nor[HH:1280]=snor; rough[HH:1280]=sro; tc,tn,tr,_,_=torch_sheet(); col[1280:]=tc; nor[1280:]=tn; rough[1280:]=tr
    ci=np.round(np.sqrt(np.clip(col,0,1))*255).astype('u1'); ni=np.zeros((AH_,AW,3),'f4'); ni[...,2]=nor[...,0]*.5+.5; ni[...,1]=.5-nor[...,1]*-.5; ni[...,0]=rough; ni=np.round(np.clip(ni,0,1)*255).astype('u1'); return ci,ni
def order(VV,tri):
    c=VV[tri].mean(1); o=np.argsort(np.round(c[:,1]*160)*1000+np.arctan2(c[:,2],c[:,0])*100); return tri[o]
S16=.5/32767
def pack(V,N,A): 
    p=np.round(np.clip(V/S16,-32767,32767)).astype('<i2'); n=np.round(np.clip(N,-1,1)*127).astype('i1'); a=np.clip(np.round(A*255),1,255).astype('u1'); return b64(p.tobytes()+n.tobytes()+a.tobytes())
def build(holds,out):
    t=time.time(); Q=topology(); sl=sleeve(); sv,sf,suv,sn=sl[:4]; print('net',len(Q['un']),'corners',len(sv),'sleeve',round(time.time()-t,1)); ci,ni=sheets(Q,sl); print('sheets',round(time.time()-t,1)); e=lambda i,q: cv2.imencode('.webp',i,[cv2.IMWRITE_WEBP_QUALITY,q])[1].tobytes(); cv2.imwrite('/home/claude/work/shots/holds_c.jpg',ci,[1,93]); cv2.imwrite('/home/claude/work/shots/holds_n.jpg',ni,[1,93])
    nh=len(Q['un']); tri=order(Q['a'][Q['un'][:,0]],Q['tri']); st=np.vstack([sf[:,[0,1,2]],sf[:,[0,2,3]]]); stri=order(sv,st)+nh; uv=np.vstack([Q['uv'],suv])/[AW,AH_]
    J_={'n':[nh,len(sv)],'uv':b64(np.round(np.clip(uv,0,1)*65535).astype('<u2').tobytes()),'i':b64(np.vstack([tri,stri]).astype('<u2').tobytes()),'pose':{},'obj':{}}
    for name,h in holds.items():
        P={k:tuple(v) for k,v in h['P'].items()}; a,n=posed(P,Q); parts=[(a,n,Q['b']),(sv,sn,sf)]; ob=h.get('obj'); 
        if ob: parts.append((ob[0],ob[2],ob[1]))
        A=ao(parts); r=pack(a[Q['un'][:,0]],n[Q['un'][:,0]],A[0][Q['un'][:,0]]); J_['pose'][name]={'v':r}
        if 'sleeve' not in J_: J_['sleeve']=pack(sv,sn,A[1])
        if ob: V,F,N,U=ob; T_=np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]]); J_['obj'][name]={'v':pack(V,N,A[2]),'uv':b64(np.round(np.clip(U/[AW,AH_],0,1)*65535).astype('<u2').tobytes()),'i':b64(T_.astype('<u2').tobytes()),'n':len(V)}
        if 'at' in h: J_['pose'][name]['at']=h['at']
        print(name,len(r),'ao',A[0].min().round(2),A[0].mean().round(2),round(time.time()-t,1))
    J_['col']=b64(e(ci,90)); J_['nor']=b64(e(ni,90)); s=json.dumps(J_,separators=(',',':')); open(out,'w').write(s); print(out,len(s),{k:len(v) if isinstance(v,str) else '' for k,v in J_.items()}); return J_
def torch_hold(file='pose_d.json',shift=14.):
    d=json.load(open(file)); P0,A=np.array(d['P0']),np.array(d['A']); V,F,N,U=torch_uv(44); x=norm(np.cross(A,[0,0,1.])); y=np.cross(A,x); M=np.stack([x,y,A],0); o=P0/1000+A*shift/1000; return {'P':d['P'],'obj':(V@M+o,F,N@M,U),'at':{'o':[round(float(v),5) for v in o],'a':[round(float(v),5) for v in A],'l':round(float(.1058),4)}}
if __name__=='__main__': build({'torch':torch_hold()},'/home/claude/work/hand/holds.json')
