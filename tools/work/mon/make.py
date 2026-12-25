# a big generated model -> a light figure for the phone: fewer triangles, own picture sheets (head and body apart), folds and wrinkles kept in the pictures
import sys,os,pickle,time,numpy as np,cv2,meshoptimizer as mo,xatlas
sys.path.insert(0,'/home/claude/work/mon'); import glb
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
D='/home/claude/work/mon/'
nz=lambda a: a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
KEEP=lambda n: not(n.endswith('_End') or n.endswith('4') and 'Hand' in n)
def bones(g):
    # drop the tips that carry nothing
    n,p=g['names'],g['parent']; k=[i for i,x in enumerate(n) if KEEP(x)]; mp={}
    for i in range(len(n)):
        j=i
        while j not in k: j=p[j]
        mp[i]=k.index(j)
    return k,mp
def warp(P,g,Wd,sh,sd):
    # head and hands blown up, so they get more triangles and more picture
    w=g['world'][:,:3,3]; n=g['names']; o=P.copy(); hd=Wd['head'][:,None]; o+=hd*(sh-1)*(P-w[n.index('Neck')])
    for s in('Left','Right'): o+=Wd[s][:,None]*(sd-1)*(P-w[n.index(s+'Hand')])
    return o
def shares(g):
    n=g['names']; T=np.zeros((len(g['V']),len(n))); 
    for k in range(4): np.add.at(T,(np.arange(len(T)),g['J'][:,k]),g['W'][:,k])
    r={'head':T[:,[n.index('Head'),n.index('HeadTop_End')]].sum(1)}
    for s in('Left','Right'): r[s]=T[:,[i for i,x in enumerate(n) if x.startswith(s+'Hand')]].sum(1)
    return r,T
def weld(V,I):
    _,a,b=np.unique(np.round(V,6),axis=0,return_index=True,return_inverse=True); I=a[b.ravel()][I]; return I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,2]!=I[:,0])]
def simple(P,I,n,err=.05,lock=0,opt=0):
    d=np.zeros(I.size,np.uint32); r=np.zeros(1,np.float32); k=mo.simplify(d,I.astype(np.uint32).ravel(),np.ascontiguousarray(P.astype(np.float32)),target_index_count=n*3,target_error=err,options=lock|opt,result_error=r); return d[:k].reshape(-1,3).astype(np.int64),float(r[0])
def smooth_normals(V,I):
    fn=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,I[:,k],fn)
    return nz(N)
def unwrap(P,I,res,pad=5,**kw):
    a=xatlas.Atlas(); used,inv=np.unique(I,return_inverse=True); i2=inv.reshape(-1,3).astype(np.uint32); a.add_mesh(P[used].astype(np.float32),i2); c=xatlas.ChartOptions(); c.max_iterations=4; c.normal_deviation_weight=kw.get('nd',1.2); c.max_cost=kw.get('mc',3.); c.straightness_weight=3.; p=xatlas.PackOptions(); p.resolution=res; p.padding=pad; p.bilinear=True; p.create_image=False; p.max_chart_size=0; p.bruteForce=False
    a.generate(c,p); vm,ix,uv=a[0]; return used[vm],ix.astype(np.int64),uv.astype(np.float64),dict(w=a.width,h=a.height,charts=a.chart_count,util=float(a.utilization),n=a.atlas_count)
def build(m,tris=14000,sh=2.6,sd=1.7,part=.5):
    g=glb.read(f'{D}glb/{m}_rig.glb'); r,T=shares(g); I=weld(g['V'],g['I']); used=np.unique(I); P=warp(g['V'],g,r,sh,sd); t=time.time()
    L0,e=simple(P,I,tris); print(m,'light',len(L0),'error',round(e,4),round(time.time()-t,1),'s'); return g,r,T,I,L0
def raster(uv,I,res):
    # which triangle and where on it, for every point of the sheet
    tri=np.full((res,res),-1,np.int32); bc=np.zeros((res,res,3),np.float32); U=uv*res
    for k,(a,b,c) in enumerate(I):
        A,B,C=U[a],U[b],U[c]; x0,y0=np.floor(np.minimum(np.minimum(A,B),C)-.5).astype(int); x1,y1=np.ceil(np.maximum(np.maximum(A,B),C)+.5).astype(int); x0=max(x0,0); y0=max(y0,0); x1=min(x1,res); y1=min(y1,res)
        if x1<=x0 or y1<=y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); d=(B[0]-A[0])*(C[1]-A[1])-(C[0]-A[0])*(B[1]-A[1])
        if abs(d)<1e-9: continue
        u=((X-A[0])*(C[1]-A[1])-(C[0]-A[0])*(Y-A[1]))/d; v=((B[0]-A[0])*(Y-A[1])-(X-A[0])*(B[1]-A[1]))/d; w=1-u-v; q=(u>=-1e-6)&(v>=-1e-6)&(w>=-1e-6)
        if q.any(): s=tri[y0:y1,x0:x1]; s[q]=k; z=bc[y0:y1,x0:x1]; z[q]=np.stack([w[q],u[q],v[q]],1)
    return tri,bc
def tm(V,I): s=rs.EmbreeScene(); m=TriangleMesh(s,V[I].astype(np.float32)); return s
def sphere(n,seed=1): r=np.random.default_rng(seed).normal(size=(n,3)); return nz(r)
def seen(V,I,n=96,far=3.):
    # faces that nobody can ever look at (linings, bodies under clothes) are thrown away
    s=tm(V,I); c=V[I].mean(1); g=nz(np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]])); hit=np.zeros(len(I),np.int32); S=sphere(n)
    for d in S:
        dd=np.where((g@d)[:,None]>0,d,-d); ok=np.abs(g@d)>.05; o=c+g*2e-4; h=s.run(o.astype(np.float32),dd.astype(np.float32),output=True); hit+=(h['primID']<0)&ok
    return hit
def spread(I,k,keep,rings):
    v=np.zeros(k,bool); 
    for _ in range(rings): v[:]=False; v[I[keep]]=True; keep=keep|v[I].any(1)
    return keep
def nearest(V,I,Q,N=None,reach=.02):
    # closest place on the big mesh: triangle and position on it
    from scipy.spatial import cKDTree
    T=V[I]; c=T.mean(1); t=cKDTree(c); best=np.full(len(Q),np.inf); tri=np.zeros(len(Q),int); bc=np.zeros((len(Q),3)); _,K=t.query(Q,k=24)
    for k in range(K.shape[1]):
        q=K[:,k]; a,b,cc=T[q,0],T[q,1],T[q,2]; u,v,w=closest(Q,a,b,cc); p=a*u[:,None]+b*v[:,None]+cc*w[:,None]; d=np.linalg.norm(p-Q,axis=1)
        if N is not None: g=nz(np.cross(b-a,cc-a)); d=d+np.where(np.sum(g*N,1)<.1,reach,0)
        m=d<best; best[m]=d[m]; tri[m]=q[m]; bc[m]=np.stack([u,v,w],1)[m]
    return tri,bc,best
def closest(p,a,b,c):
    ab,ac,ap=b-a,c-a,p-a; d1,d2=(ab*ap).sum(1),(ac*ap).sum(1); bp=p-b; d3,d4=(ab*bp).sum(1),(ac*bp).sum(1); cp=p-c; d5,d6=(ab*cp).sum(1),(ac*cp).sum(1); va,vb,vc=d3*d6-d5*d4,d5*d2-d1*d6,d1*d4-d3*d2; s=va+vb+vc; s=np.where(np.abs(s)<1e-30,1e-30,s); v=vb/s; w=vc/s; e=1e-30
    def put(m,vv,ww): v[m]=vv[m]; w[m]=ww[m]
    z=np.zeros_like(v); o=z+1
    put((vc<=0)&(d1>=0)&(d3<=0),d1/np.where(np.abs(d1-d3)<e,e,d1-d3),z); put((vb<=0)&(d2>=0)&(d6<=0),z,d2/np.where(np.abs(d2-d6)<e,e,d2-d6)); t=(d4-d3)/np.where(np.abs((d4-d3)+(d5-d6))<e,e,(d4-d3)+(d5-d6)); put((va<=0)&((d4-d3)>=0)&((d5-d6)>=0),1-t,t); put((d1<=0)&(d2<=0),z,z); put((d3>=0)&(d4<=d3),o,z); put((d6>=0)&(d5<=d6),z,o); return 1-v-w,v,w
def decimate(P,I,n,wt=None):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); u,inv=np.unique(I,return_inverse=True); me=bpy.data.meshes.new('m'); me.from_pydata(P[u].tolist(),[],inv.reshape(-1,3).tolist()); ob=bpy.data.objects.new('m',me); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob; md=ob.modifiers.new('d','DECIMATE'); md.ratio=n/len(I); md.use_collapse_triangulate=True
    if wt is not None:
        vg=ob.vertex_groups.new(name='w'); 
        for lv in range(11): q=np.where(np.round(wt[u]*10)==lv)[0]; vg.add(q.tolist(),lv/10,'REPLACE') if len(q) else 0
        md.vertex_group='w'; md.vertex_group_factor=1.; md.invert_vertex_group=True
    dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg).to_mesh(); V=np.empty(len(e.vertices)*3); e.vertices.foreach_get('co',V); T=np.empty(len(e.loop_triangles)*3 if len(e.loop_triangles) else 0,np.int64); e.calc_loop_triangles(); T=np.empty(len(e.loop_triangles)*3,np.int64); e.loop_triangles.foreach_get('vertices',T); return V.reshape(-1,3),T.reshape(-1,3)
CFG=dict(guard=(17000,3.0,1.8),long=(17000,3.2,1.9),crawler=(17000,3.0,1.8),woman=(20000,3.8,1.9))
def low(m):
    f=f'{D}bk/{m}_low.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    os.makedirs(D+'bk',exist_ok=True); n,sh,sd=CFG[m]; g=glb.read(f'{D}glb/{m}_rig.glb'); r,T=shares(g); I=weld(g['V'],g['I']); h=seen(g['V'],I); I=I[spread(I,len(g['V']),h>=2,2)]; P=warp(g['V'],g,r,sh,sd); L,F=decimate(P,I,n); tr,bc,d=nearest(P,I,L); V=np.einsum('nk,nkj->nj',bc,g['V'][I[tr]]); Pw=np.einsum('nk,nkj->nj',bc,P[I[tr]]); W=np.einsum('nk,nkj->nj',bc,T[I[tr]]); N=smooth_normals(V,F); hn=nz(np.einsum('nk,nkj->nj',bc,g['N'][I[tr]])); head=W[:,[g['names'].index('Head'),g['names'].index('HeadTop_End')]].sum(1)[F].mean(1)>.5
    # one part's sheet each
    out=[]
    for part in(0,1):
        f2=F[head if part==0 else ~head]; vm,ix,uv,info=unwrap(Pw,f2,1024); print(m,('head','body')[part],len(f2),'faces',info); out.append((vm,ix,uv/max(uv.max(),1.) if uv.max()>1.001 else uv,part))
    r=dict(V=V,N=hn,W=W,F=F,parts=out,names=g['names']); pickle.dump(r,open(f,'wb')); print(m,'ready',len(V)); return r
def grid(uv,F,res):
    # numba would be nicer, but a small C raster is quick to have
    import ctypes,subprocess
    so='/tmp/rast_mon.so'
    if not os.path.exists(so):
        open('/tmp/rast_mon.c','w').write('''
#include <math.h>
void rast(const double*uv,const long*F,long n,int res,int*tri,float*bc){ for(long k=0;k<n;k++){ const double*A=uv+2*F[3*k],*B=uv+2*F[3*k+1],*C=uv+2*F[3*k+2]; double ax=A[0]*res,ay=A[1]*res,bx=B[0]*res,by=B[1]*res,cx=C[0]*res,cy=C[1]*res; double d=(bx-ax)*(cy-ay)-(cx-ax)*(by-ay); if(fabs(d)<1e-9) continue; int x0=fmax(0,floor(fmin(fmin(ax,bx),cx)-1)),x1=fmin(res-1,ceil(fmax(fmax(ax,bx),cx)+1)),y0=fmax(0,floor(fmin(fmin(ay,by),cy)-1)),y1=fmin(res-1,ceil(fmax(fmax(ay,by),cy)+1));
 for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ double X=x+.5,Y=y+.5,u=((X-ax)*(cy-ay)-(cx-ax)*(Y-ay))/d,v=((bx-ax)*(Y-ay)-(X-ax)*(by-ay))/d,w=1-u-v; if(u>=-1e-7&&v>=-1e-7&&w>=-1e-7){ long i=(long)y*res+x; tri[i]=k; bc[3*i]=w; bc[3*i+1]=u; bc[3*i+2]=v; } } } }'''); subprocess.check_call(['gcc','-O3','-march=native','-shared','-fPIC','-o',so,'/tmp/rast_mon.c','-lm'])
    L=ctypes.CDLL(so); tri=np.full(res*res,-1,np.int32); bc=np.zeros((res*res,3),np.float32); u=np.ascontiguousarray(uv,np.float64); f=np.ascontiguousarray(F,np.int64); L.rast(u.ctypes.data_as(ctypes.c_void_p),f.ctypes.data_as(ctypes.c_void_p),ctypes.c_long(len(f)),res,tri.ctypes.data_as(ctypes.c_void_p),bc.ctypes.data_as(ctypes.c_void_p)); return tri,bc
def runs(s,o,d,far):
    n=len(o); P=np.empty(n,np.int32); T=np.empty(n,np.float32); A=np.empty(n,np.float32); B=np.empty(n,np.float32)
    for k in range(0,n,400000): h=s.run(o[k:k+400000].astype(np.float32),d[k:k+400000].astype(np.float32),output=True); e=slice(k,k+400000); P[e]=h['primID']; T[e]=h['tfar']; A[e]=h['u']; B[e]=h['v']
    P[T>far]=-1; return P,T,A,B
def fill(im,ok):
    from scipy.ndimage import distance_transform_edt as edt
    i=edt(~ok,return_distances=False,return_indices=True); return im[i[0],i[1]]
def bake(m,res=1024,ss=2,rays=40):
    import view; r=low(m); g=glb.read(f'{D}glb/{m}_rig.glb'); V,I,N,U=g['V'],g['I'],g['N'],g['U']; s=tm(V,I); G=nz(np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]])); LK=view.Look(V,I,N,U,g['im']['col'],g['im']['nor']); far=.012; out=[]
    for vm,F,uv,part in r['parts']:
        t0=time.time(); R=res*ss; tri,bc=grid(uv,F,R); q=np.where(tri>=0)[0]; b=bc[q].astype(np.float64); f=F[tri[q]]; lv,ln=r['V'][vm],r['N'][vm]; p=np.einsum('nk,nkj->nj',b,lv[f]); n=nz(np.einsum('nk,nkj->nj',b,ln[f]))
        best=np.full(len(q),9.); hp=np.zeros(len(q),np.int32); hu=np.zeros((len(q),3))
        for d in(1,-1):
            for off in(0.,.0025):
                P_,T_,A_,B_=runs(s,p-n*d*off,n*d,far); ok=(P_>=0)&(np.sum(G[np.maximum(P_,0)]*n,1)>.15); dd=np.abs(T_-off); m_=ok&(dd<best); best[m_]=dd[m_]; hp[m_]=P_[m_]; hu[m_]=np.stack([1-A_-B_,A_,B_],1)[m_]
        miss=best>8; print(m,'part',part,'points',len(q),'missed',round(miss.mean()*100,2),'%',round(time.time()-t0,1))
        if miss.any():
            c=np.where(miss)[0]; 
            for k in range(0,len(c),60000): e=c[k:k+60000]; a1,a2,a3=nearest(V,I,p[e],n[e]); hp[e]=a1; hu[e]=a2
        tr=I[hp]; h=np.einsum('nk,nkj->nj',hu,V[tr]); hn=nz(np.einsum('nk,nkj->nj',hu,N[tr])); hv=np.einsum('nk,nkj->nj',hu,U[tr]); col=view.samp(g['im']['col'],hv); orm=view.samp(g['im']['orm'],hv); nm=view.samp(g['im']['nor'],hv)[:,::-1]/127.5-1; T=nz(LK.T[hp]-hn*np.sum(hn*LK.T[hp],1,keepdims=True)); B=nz(LK.B[hp]-hn*np.sum(hn*LK.B[hp],1,keepdims=True)); w=nz(T*nm[:,:1]-B*nm[:,1:2]+hn*nm[:,2:3])
        # into the light mesh's own frame, the way the game's shader works it out
        a0,a1,a2=lv[f[:,0]],lv[f[:,1]],lv[f[:,2]]; e1,e2=a1-a0,a2-a0; u1,u2=uv[f[:,1]]-uv[f[:,0]],uv[f[:,2]]-uv[f[:,0]]; sw=np.sum(np.cross(e1,e2)*n,1)<0; e1[sw],e2[sw]=e2[sw].copy(),e1[sw].copy(); u1[sw],u2[sw]=u2[sw].copy(),u1[sw].copy(); X,Y=np.cross(e2,n),np.cross(n,e1); t=X*u1[:,:1]+Y*u2[:,:1]; bb=X*u1[:,1:2]+Y*u2[:,1:2]; iv=1/np.sqrt(np.maximum(np.maximum(np.sum(t*t,1),np.sum(bb*bb,1)),1e-30)); t*=iv[:,None]; bb*=iv[:,None]; M=np.stack([t,bb,n],2); dt=np.linalg.det(M); bad=np.abs(dt)<1e-3; M[bad]=np.eye(3); x=np.linalg.solve(M,w[...,None])[...,0]; x=nz(x); x[bad]=[0,0,1]; x[:,2]=np.maximum(x[:,2],.12); x=nz(x)
        def lay(v,ch): z=np.zeros((R*R,ch),np.float32); z[q]=v; z=z.reshape(R,R,ch); k=np.zeros(R*R,np.float32); k[q]=1; k=k.reshape(R,R); a=cv2.resize(z,(res,res),interpolation=cv2.INTER_AREA).reshape(res,res,ch); kk=cv2.resize(k,(res,res),interpolation=cv2.INTER_AREA); ok=kk>.2; return fill(a/np.maximum(kk,1e-6)[...,None],ok),ok
        C,ok=lay(col,3); O,_=lay(orm,3); X,_=lay(x,3); PP,_=lay(h,3); HN,_=lay(w,3)
        # how much of the surroundings each point sees
        y=np.where(ok.ravel())[0]; hp_=PP.reshape(-1,3)[y]; hn_=nz(HN.reshape(-1,3)[y]); gg=np.zeros(len(y)); rn=np.random.default_rng(3)
        for k in range(rays): d=nz(rn.normal(size=(len(y),3))); d=nz(hn_*1.02+d); P_,T_,_,_=runs(s,hp_+hn_*.0012,d,.16); gg+=np.where(P_>=0,1-T_/.16,0.)
        ao=np.ones(res*res,np.float32); ao[y]=1-gg/rays; ao=fill(ao.reshape(res,res,1),ok)[...,0]; ao=cv2.GaussianBlur(ao,(0,0),.8); out.append(dict(col=C,orm=O,nor=X,ao=ao,pos=PP.astype(np.float32),wn=HN.astype(np.float32),ok=ok)); print('   done',round(time.time()-t0,1))
    pickle.dump(out,open(f'{D}bk/{m}_bake.pkl','wb')); return out
