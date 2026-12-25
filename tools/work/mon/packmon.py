# figures + bones + movements -> one compact file for the game
import sys; sys.path.insert(0,'/home/claude/work/mon'); from paint import *; import anim,base64,json,ctypes as C_
JAW=dict(woman=dict(j=(.012,.888),deg=1),crawler=dict(j=(.002,.887),deg=1),long=dict(j=(-.014,.895),deg=1))
CLIPS=dict(guard=dict(walk=('guard_walk2',(15,175),(24,80),15),run=('guard_run1',(28,115),(16,60),30),look=('guard_listen1',(0,239),None,15),patrol=('guard_patrol1',(20,190),(24,80),15)),
 long=dict(stalk=('long_stalk1',(4,205),(50,140),15),bend=('long_bend1',(0,149),None,15)),
 crawler=dict(drag=('crawler_crawl1',(30,125),(30,90),15),crawl=('crawler_gallop1',(48,176),(20,70),30),lie=('crawler_crawl1',(150,268),None,15)),
 woman=dict(stand=('woman_raise1',(0,239),None,15),walk=('woman_walk1',(6,206),(30,120),15),chase=('woman_chase1',(66,149),(16,60),30)))
def jawed(m,V,head,L,corner):
    if m not in JAW: return None
    e=EYE_[m]; xj,yj=JAW[m]['j']; mo_=np.array(e['mouth']); cz=corner; dx,dy=V[:,0]-xj,V[:,1]-yj; am=np.arctan2(mo_[1]-yj,mo_[0]-xj); a=np.degrees(am-np.arctan2(dy,dx)); z=np.abs(V[:,2]-mo_[2]); w=2+24*ss(cz*.92,cz+.022,z); k=ss(-w,w,a)*(1-ss(62,105,a))*ss(.004,.026,np.hypot(dx,dy))*(dx>-.004)*ss(.3,.8,head); k*=1-ss(.036,.048,z)
    if L is not None: hair=(L<62)&~(np.linalg.norm((V-mo_)/np.array([.04,.03,.02]),axis=1)<1); k*=~hair
    return k
def loop(c,rng,span):
    W=anim.fk(c['R'],c['P'],c['par'])[:,:,:3,3]; W=W-W[:,:1]*np.array([1,0,1]); a,b=rng; vel=np.gradient(W,axis=0)*4; F=np.concatenate([W,vel],2).reshape(len(W),-1); best=(9e9,0,0)
    for i in range(a,b-span[0]):
        for j in range(i+span[0],min(b,i+span[1])+1):
            d=np.linalg.norm(F[i]-F[j])-.0012*(j-i)
            if d<best[0]: best=(d,i,j)
    return best
def nl(a,b,k): b=np.where(np.sum(a*b,-1,keepdims=True)<0,-b,b); q=a*(1-k)+b*k; return q/np.linalg.norm(q,axis=-1,keepdims=True)
def movement(cl,rng,span,fps,keep):
    c=anim.clip(f'{D}clip/{cl}.glb'); R,P=c['R'].copy(),c['P'][:,0].copy(); sp=0
    if span:
        d,i,j=loop(c,rng,span); n=j-i; drift=(P[j]-P[i])/n; drift[1]=0; sp=float(np.hypot(drift[0],drift[2])*30); head=float(np.arctan2(drift[2],drift[0])); r=R[i:j].copy(); p=P[i:j].copy(); b=min(8,n//4)
        for k in range(b): # the end flows into the beginning
            t=(k+1)/(b+1); f=n-b+k; g=i-b+k
            if g>=0: r[f]=nl(r[f],R[g],t); q=P[g]+drift*n; p[f]=p[f]*(1-t)+q*t
        p=p-p[0]*[1,0,1]-drift*np.arange(n)[:,None]; p-= [p[:,0].mean(),0,p[:,2].mean()]; print('   ',cl,'loop',i,j,'fit',round(float(d),3),'speed',round(sp,3),'heading',round(np.degrees(head),1)); N=n
        t=np.arange(0,N,30/fps)
        if abs(len(t)*30/fps-N)>.01: m=max(4,int(round(N*fps/30))); t=np.arange(m)*N/m
        i0=np.floor(t).astype(int); f=(t-i0)[:,None]; i1=(i0+1)%N; r2=nl(r[i0],r[i1],f[...,None]); p2=p[i0]*(1-f)+p[i1]*f; dur=N/30
    else:
        a,b=rng; t=np.arange(a,b+.01,30/fps); i0=np.floor(t).astype(int); i1=np.minimum(i0+1,b); f=(t-i0)[:,None]; r2=nl(R[i0],R[i1],f[...,None]); p2=P[i0]*(1-f)+P[i1]*f; p2=p2-p2[0]*[1,0,1]; dur=len(t)/fps; print('   ',cl,'once',len(t))
    if span: # walk straight ahead
        ca,sa=np.cos(head),np.sin(head); p2=np.stack([p2[:,0]*ca+p2[:,2]*sa,p2[:,1],-p2[:,0]*sa+p2[:,2]*ca],1); a=np.array([0,np.sin(head/2),0,np.cos(head/2)]); q=r2[:,0]; x1,y1,z1,w1=a; x2,y2,z2,w2=q.T; r2[:,0]=np.stack([w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2],1)
    return r2[:,keep],p2,dur,sp,bool(span)
def figure(m,B):
    marks_(); r=low(m); g=glb.read(f'{D}glb/{m}_rig.glb'); keep,mp=bones(g); T=np.zeros((len(r['V']),len(keep)))
    for i in range(len(g['names'])): T[:,mp[i]]+=r['W'][:,i]
    names=[g['names'][i] for i in keep]; par=[mp[g['parent'][i]] if g['parent'][i]>=0 else -1 for i in keep]; Wd=g['world'][keep]; hd=names.index('Head'); head=T[:,hd]
    # colour under each corner, to know hair from skin
    L=None
    if m=='woman':
        L=np.zeros(len(r['V'])); 
        for vm,f,uv,part in r['parts']: im=cv2.imread(f'{D}bk/{m}_{part}_c.png',-1); q=view.samp(im[...,:3],uv); L[vm]=((q/255.)**2)@np.array([.11,.59,.30])*255; L=L
        L=np.where(L<10,0,200)
    cz=abs(EYE_[m]['corners'][0][2]-EYE_[m]['corners'][1][2])/2 if 'corners' in EYE_[m] else .011; jw=jawed(m,r['V'],head,L,cz)
    if jw is not None: names.append('Jaw'); par.append(hd); J4=np.eye(4); J4[:3,3]=[JAW[m]['j'][0],JAW[m]['j'][1],0]; Wd=np.concatenate([Wd,J4[None]]); T=np.c_[T*(1-jw[:,None]),jw]
    # four strongest bones for every corner
    o=np.argsort(-T,1)[:,:4]; w=np.take_along_axis(T,o,1); w/=w.sum(1,keepdims=True); q=np.floor(w*255+.5).astype(int); q[:,0]+=255-q.sum(1)
    V=[];N=[];U=[];P_=[];Jn=[];Wt=[];F=[];n=0
    for vm,f,uv,part in r['parts']: V.append(r['V'][vm]); N.append(r['N'][vm]); U.append(uv); P_.append(np.full(len(vm),part)); Jn.append(o[vm]); Wt.append(q[vm]); F.append(f+n); n+=len(vm)
    if m=='guard': # his torch: a dark tube in the right hand, pointing the way the fingers do
        wp=lambda k: g['world'][g['names'].index(k)][:3,3]; a0=wp('RightHand'); ax=nz(wp('RightHandMiddle3')-a0); sd=nz(np.cross(ax,[0,1.,0])); up=np.cross(sd,ax); c0=a0+ax*.022-up*.020; prof=[(-.040,.0),(-.040,.0105),(.060,.0105),(.068,.0155),(.092,.0165),(.092,.0135),(.086,.0)]; vm,f,uv,part=r['parts'][1]; b=r['V'][vm]; k=np.argmin(np.linalg.norm(b-np.array([.055,.505,.02]),axis=1)); K=12; tv,tn,tf=[],[],[]
        for q,(h_,ra) in enumerate(prof):
            for e in range(K): t=e/K*2*np.pi; d=np.cos(t)*sd+np.sin(t)*up; tv.append(c0+ax*h_+d*ra); tn.append(d if 0<q<5 else ax*(1 if q>3 else -1))
        for q in range(len(prof)-1):
            for e in range(K): i0,i1,j0,j1=q*K+e,q*K+(e+1)%K,(q+1)*K+e,(q+1)*K+(e+1)%K; tf+=[[i0,j0,i1],[i1,j0,j1]]
        tv,tn,tf=np.array(tv),np.array(tn),np.array(tf); V.append(tv); N.append(tn); U.append(np.repeat(uv[k][None],len(tv),0)); P_.append(np.full(len(tv),1)); jj=np.zeros((len(tv),4),int); jj[:,0]=names.index('RightHand'); Jn.append(jj); ww=np.zeros((len(tv),4),int); ww[:,0]=255; Wt.append(ww); F.append(tf+n); n+=len(tv); LENS=(c0+ax*.090).round(5).tolist()
    V,N,U,P_,Jn,Wt,F=map(np.concatenate,(V,N,U,P_,Jn,Wt,F)); at=np.c_[U*1.,N*.5,P_[:,None]*4.].astype(np.float32); lods=[F]
    for tgt,er,op in((5200,.05,0),(1500,.06 if m=='woman' else .2,mo.SIMPLIFY_PRUNE if m=='woman' else 0)):
        d=np.zeros(F.size,np.uint32); e=np.zeros(1,np.float32); k=mo.simplify_with_attributes(d,F.astype(np.uint32).ravel(),V.astype(np.float32),at,np.array([.02,.02,.01,.01,.01,.1],np.float32),index_count=C_.c_size_t(F.size),vertex_count=C_.c_size_t(len(V)),vertex_positions_stride=C_.c_size_t(12),vertex_attributes_stride=C_.c_size_t(24),attribute_count=C_.c_size_t(6),target_index_count=C_.c_size_t(tgt*3),target_error=C_.c_float(er),options=C_.c_uint(op),result_error=e); lods.append(d[:k].reshape(-1,3).astype(np.int64)); print('   coarser',k//3,'error',round(float(e[0]),4))
    # order for the chip
    od=np.zeros(F.size,np.uint32); mo.optimize_vertex_cache(od,F.astype(np.uint32).ravel(),F.size,n); lods[0]=od.reshape(-1,3).astype(np.int64)
    rm=np.full(n,-1); c=0; seq=[]
    for f in lods:
        for v in f.ravel():
            if rm[v]<0: rm[v]=c; c+=1; seq.append(v)
    seq=np.array(seq); lods=[rm[f] for f in lods]; V,N,U,P_,Jn,Wt=V[seq],N[seq],U[seq],P_[seq],Jn[seq],Wt[seq]; n=c; assert n<65536
    lo=V.min(0); sp=V.max(0)-lo; pq=np.c_[np.round((V-lo)/sp*65535),P_*65535].astype(np.uint16); uq=np.round(np.clip(U,0,1)*65535).astype(np.uint16); nq=np.c_[np.round(N*127),np.zeros(n)].astype(np.int8); vb=np.zeros((n,24),np.uint8); vb[:,0:8]=pq.view(np.uint8).reshape(n,8); vb[:,8:12]=uq.view(np.uint8).reshape(n,4); vb[:,12:16]=nq.view(np.uint8); vb[:,16:20]=Jn.astype(np.uint8); vb[:,20:24]=Wt.astype(np.uint8)
    def put(a): 
        while len(B)%4: B.append(0)
        p=len(B); B.extend(a.tobytes()); return p
    out=dict(n=n,lo=lo.round(6).tolist(),sp=sp.round(6).tolist(),v=put(vb),l=[[put(f.astype(np.uint16)),int(f.size)] for f in lods],bones=names,par=par)
    loc=[np.linalg.inv(Wd[par[i]])@Wd[i] if par[i]>=0 else Wd[i] for i in range(len(names))]; out['off']=np.array([l[:3,3] for l in loc]).round(6).ravel().tolist()
    def quat(M): 
        from scipy.spatial.transform import Rotation as Ro; return Ro.from_matrix(M).as_quat()
    
    if m=='guard': out['lens']=LENS
    out['rest']=np.array([quat(l[:3,:3]) for l in loc]).round(6).ravel().tolist(); out['ibm']=np.array([np.linalg.inv(x)[:3].ravel() for x in Wd]).round(6).ravel().tolist(); out['clips']={}
    for k,(cl,rng,span,fps) in CLIPS[m].items():
        R,P,dur,s,lp=movement(cl,rng,span,fps,keep)
        # one sign all the way through, so that steps in between stay short
        for t in range(1,len(R)): fl=np.sum(R[t]*R[t-1],-1)<0; R[t][fl]*=-1
        out['clips'][k]=dict(o=put(np.round(R*32767).astype(np.int16)),p=put(P.astype(np.float32)),f=len(R),d=round(dur,4),s=round(s,4),loop=lp)
    print(m,'corners',n,'faces',[len(f) for f in lods],'bones',len(names)); return out
if __name__=='__main__':
    B=bytearray(); F={m:figure(m,B) for m in ('long','crawler','guard','woman')}; J=dict(figs=F,data=base64.b64encode(bytes(B)).decode()); json.dump(J,open(f'{D}mon.json','w'),separators=(',',':')); print('bytes',len(B),'file',os.path.getsize(f'{D}mon.json'))
