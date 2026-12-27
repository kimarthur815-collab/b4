# three more ways to hold a hand: closed around something thin, two fingers and the thumb on a sheet, flat
import json,sys,time
from solve import *
t=time.time()
def fist(r=7.5,theta=82,y0=88.,z=25.):
    P0,A=bar(theta,r,z,y0); P={'metacarpal3':(6,0,0),'metacarpal4':(14,0,0)}
    for f in (2,3,4,5): sp={2:-1,3:0,4:1,5:3}[f]; q=finger(f,P,P0,A,r,spread=sp); P.update({f'finger{f}-{i+1}':(float(q[i]),sp if i==0 else 0,0) for i in range(3)})
    # the thumb lies over the index and the middle finger from outside
    X,_=go(P); s=np.nonzero((main=='finger2-2'+S)|(main=='finger3-2'+S))[0]; tgt=X[s]; tip=np.nonzero(main=='finger1-3'+S)[0]; s2=np.nonzero(main=='finger1-2'+S)[0]; solid=np.nonzero(np.isin(main,[f'finger{f}-{k}'+S for f in (2,3) for k in (1,2,3)]))[0]
    from scipy.spatial import cKDTree
    c0=X[np.nonzero(main=='finger3-2'+S)[0]].mean(0); KT=cKDTree(X[solid]); cen=X[solid].mean(0)
    # how deep a point is inside of the fingers: sign by the bones of them
    seg=[(j,k) for f in (2,3) for j,k in ((f'finger{f}-1',f'finger{f}-1'),(f'finger{f}-2',f'finger{f}-2'),(f'finger{f}-3',f'finger{f}-3'))]; X,j=go(P); segs=[(j[a+S+'h'],j[a+S+'t']) for a,_ in seg]
    def dseg(p): 
        d=np.full(len(p),1e9)
        for a,b in segs: ab=b-a; h=np.clip((p-a)@ab/(ab@ab),0,1); d=np.minimum(d,np.linalg.norm(p-a-h[:,None]*ab,axis=1))
        return d
    def cost(q):
        Q=dict(P); Q['finger1-1']=(q[0],q[1],q[2]); Q['finger1-2']=(q[3],0,0); Q['finger1-3']=(q[4],0,0); Y,jj=go(Q); d=dseg(Y[tip]); d2=dseg(Y[s2]); e=jj['finger1-3'+S+'t']; return (np.sort(d)[:5].mean()-8.2)**2+.6*max(0,8.0-np.sort(d2)[:4].mean())**2+.03*np.sum((e-c0-np.array([-4,6,11]))**2)+.003*(q[0]**2+q[1]**2+.5*q[2]**2)+.01*max(0,-q[4]-10)**2+.01*max(0,-q[3]-5)**2
    best=None
    for s_ in ((20,-10,10,25,20),(35,10,30,30,30),(10,20,-10,30,30)):
        m=minimize(cost,s_,method='Nelder-Mead',options={'maxiter':600,'xatol':.3,'fatol':.02,'adaptive':True}); 
        if best is None or m.fun<best.fun: best=m
    q=best.x; print('thumb over the fist',q.round(1),round(best.fun,2)); P['finger1-1']=(float(q[0]),float(q[1]),float(q[2])); P['finger1-2']=(float(q[3]),0,0); P['finger1-3']=(float(q[4]),0,0); return P,P0,A,r
def normals_of(P):
    # places and outward directions of the skin
    build.WT=WTs; O,Jp,ax,W=build.pose(Vs,J,P); build.WT=WTfull; X=(O-wr)@B.T*1000; return X
FQ=[f for f in F if all(mp[v]>=0 for v in f)]; FQ=np.array([[mp[v] for v in f] for f in FQ])
def outward(X):
    n=np.zeros_like(X); c=np.cross(X[FQ[:,2]]-X[FQ[:,0]],X[FQ[:,3]]-X[FQ[:,1]])
    for k in range(4): np.add.at(n,FQ[:,k],c)
    n=norm(n); m=X.mean(0); 
    return n if np.mean(np.sum(n*(X-m),1))>0 else -n
def pinch():
    P={'metacarpal3':(3,0,0),'metacarpal4':(8,0,0),'finger2-1':(38,-3,0),'finger2-2':(34,0,0),'finger2-3':(12,0,0),'finger3-1':(42,-1,0),'finger3-2':(38,0,0),'finger3-3':(14,0,0),'finger4-1':(50,0,0),'finger4-2':(46,0,0),'finger4-3':(22,0,0),'finger5-1':(54,2,0),'finger5-2':(48,0,0),'finger5-3':(26,0,0)}
    X,j=go(P); n=outward(X); u=norm(j['finger2-3'+S+'t']-j['finger2-3'+S+'h']); s2=np.nonzero(main=='finger2-3'+S)[0]; s3=np.nonzero(main=='finger3-3'+S)[0]; th=j['finger1-1'+S+'t']
    # the soft side of the two finger ends: where the skin looks towards the thumb
    def pad(sel,f):
        c=X[sel]; a=j[f'finger{f}-3'+S+'h']; b=j[f'finger{f}-3'+S+'t']; d=norm(b-a); m=np.cross(norm(j['finger2-1'+S+'h']-j['finger5-1'+S+'h']),d); m=norm(m); m=m if m[2]*0+m@(th-a)>0 else -m; k=(n[sel]@m)>.75; h=(c-a)@d/np.linalg.norm(b-a); k&=(h>.25)&(h<.95); return c[k],m
    p2,m2=pad(s2,2); p3,m3=pad(s3,3); N=norm(m2+m3); lim=max((p2@N).max(),(p3@N).max()); o=p2.mean(0); o=o+N*(lim-o@N); print('pads',len(p2),len(p3),'plane',o.round(1),N.round(2),'heights',round(float((p2@N).max()),1),round(float((p3@N).max()),1))
    tip=np.nonzero(main=='finger1-3'+S)[0]
    def cost(q):
        Q=dict(P); Q['finger1-1']=(q[0],q[1],q[2]); Q['finger1-2']=(q[3],0,0); Q['finger1-3']=(q[4],0,0); Y,jj=go(Q); y=Y[tip]; h=y@N-o@N; low=np.sort(h)[:5].mean(); a,b=jj['finger1-3'+S+'h'],jj['finger1-3'+S+'t']; d=norm(b-a); c=(low-1.0)**2*(1 if low>1 else 3); e=y[np.argsort(h)[:5]].mean(0)-o; e=e-(e@N)*N; c+=.05*(e@e); c+=40*(d@N+.10)**2; nn=outward(Y)[tip]; c+=60*(1+min(0,(nn[np.argsort(h)[:5]]@N).mean()))**2; return c+.003*(q[0]**2+q[1]**2+.5*q[2]**2)+.01*max(0,-q[4]-12)**2+.01*max(0,-q[3]-5)**2+.002*(q[3]**2+q[4]**2)
    best=None
    for s_ in ((10,-10,20,10,10),(30,0,30,10,0),(20,20,0,20,20),(0,-20,40,20,10)):
        m=minimize(cost,s_,method='Nelder-Mead',options={'maxiter':600,'xatol':.3,'fatol':.02,'adaptive':True}); print('   ',m.x.round(1),round(m.fun,2))
        if best is None or m.fun<best.fun: best=m
    q=best.x; P['finger1-1']=(float(q[0]),float(q[1]),float(q[2])); P['finger1-2']=(float(q[3]),0,0); P['finger1-3']=(float(q[4]),0,0); v=u-(u@N)*N; return P,o+N*.5,N,norm(v)
def flat(): return {'metacarpal3':(0,0,0),'metacarpal4':(2,0,0),'finger2-1':(3,-7,0),'finger2-2':(9,0,0),'finger2-3':(5,0,0),'finger3-1':(4,-1,0),'finger3-2':(10,0,0),'finger3-3':(6,0,0),'finger4-1':(4,5,0),'finger4-2':(11,0,0),'finger4-3':(6,0,0),'finger5-1':(3,13,0),'finger5-2':(12,0,0),'finger5-3':(6,0,0),'finger1-1':(-6,-14,0),'finger1-2':(4,0,0),'finger1-3':(6,0,0)}
if __name__=='__main__':
    P,P0,A,r=fist(); json.dump({'P':P,'P0':list(map(float,P0)),'A':list(map(float,A)),'r':r},open('pose_fist.json','w')); print('fist',round(time.time()-t,1))
    P,o,N,v=pinch(); json.dump({'P':P,'o':list(map(float,o)),'n':list(map(float,N)),'d':list(map(float,v))},open('pose_pinch.json','w')); print('pinch',o.round(1),N.round(2),v.round(2),round(time.time()-t,1))
    json.dump({'P':flat()},open('pose_open.json','w'))
