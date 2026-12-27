# the fist, and a sheet held between the thumb and the side of the index finger, as one gives something with both hands
from poses3 import *
def knuckle(j,f,k,e): return j[f'finger{f}-{k}'+S+e]
def fist2():
    P={'metacarpal3':(6,0,0),'metacarpal4':(12,0,0),'finger2-1':(70,-2,0),'finger2-2':(92,0,0),'finger2-3':(48,0,0),'finger3-1':(76,0,0),'finger3-2':(94,0,0),'finger3-3':(50,0,0),'finger4-1':(78,1,0),'finger4-2':(92,0,0),'finger4-3':(50,0,0),'finger5-1':(76,3,0),'finger5-2':(90,0,0),'finger5-3':(48,0,0)}
    X,j=go(P); segs=[(knuckle(j,f,k,'h'),knuckle(j,f,k,'t')) for f in (2,3) for k in (1,2,3)]; tip=np.nonzero(main=='finger1-3'+S)[0]; s2=np.nonzero(main=='finger1-2'+S)[0]
    m3=(knuckle(j,3,2,'h')+knuckle(j,3,2,'t'))/2; m2=(knuckle(j,2,2,'h')+knuckle(j,2,2,'t'))/2; out=np.cross(norm(knuckle(j,2,2,'h')-knuckle(j,5,2,'h')),norm(knuckle(j,3,2,'t')-knuckle(j,3,2,'h'))); out=norm(out); out=out if out[2]>0 else -out; across=norm(m3-m2); goal=m3*.75+m2*.25+out*17.5; print('goal',goal.round(1),'out',out.round(2),'across',across.round(2))
    def dseg(p): 
        d=np.full(len(p),1e9)
        for a,b in segs: ab=b-a; h=np.clip((p-a)@ab/(ab@ab),0,1); d=np.minimum(d,np.linalg.norm(p-a-h[:,None]*ab,axis=1))
        return d
    def cost(q):
        Q=dict(P); Q['finger1-1']=(q[0],q[1],q[2]); Q['finger1-2']=(q[3],0,0); Q['finger1-3']=(q[4],0,0); Y,jj=go(Q); d=np.sort(dseg(Y[tip])); d2=np.sort(dseg(Y[s2])); a,b=jj['finger1-3'+S+'h'],jj['finger1-3'+S+'t']; return .05*np.sum((b-goal)**2)+25*(1-norm(b-a)@across)+3*max(0,8.6-d[:4].mean())**2+.5*max(0,d[:4].mean()-9.5)**2+2*max(0,8.2-d2[:4].mean())**2+.002*(q[0]**2+q[1]**2+.4*q[2]**2)+.02*max(0,-q[4]-5)**2+.02*max(0,-q[3]-5)**2+.01*max(0,q[4]-65)**2+.01*max(0,q[3]-60)**2
    best=None
    for s_ in ((20,-10,10,35,30),(35,10,30,40,40),(20,20,-20,40,40),(40,-20,0,45,30)):
        m=minimize(cost,s_,method='Nelder-Mead',options={'maxiter':900,'xatol':.3,'fatol':.02,'adaptive':True}); print('   ',m.x.round(1),round(m.fun,2))
        if best is None or m.fun<best.fun: best=m
    q=best.x; P['finger1-1']=(float(q[0]),float(q[1]),float(q[2])); P['finger1-2']=(float(q[3]),0,0); P['finger1-3']=(float(q[4]),0,0)
    # what goes through the fist comes out between the thumb and the index finger, and at the little finger
    a=(knuckle(j,2,1,'t')+knuckle(j,2,2,'t'))/2; b=(knuckle(j,5,1,'t')+knuckle(j,5,2,'t'))/2; return P,(a+b)/2,norm(a-b)
def give():
    P={'metacarpal3':(3,0,0),'metacarpal4':(8,0,0),'finger2-1':(40,-2,0),'finger2-2':(52,0,0),'finger2-3':(26,0,0),'finger3-1':(47,0,0),'finger3-2':(58,0,0),'finger3-3':(30,0,0),'finger4-1':(53,1,0),'finger4-2':(60,0,0),'finger4-3':(32,0,0),'finger5-1':(56,3,0),'finger5-2':(58,0,0),'finger5-3':(30,0,0)}
    X,j=go(P); n=outward(X); c2=(knuckle(j,2,2,'h')+knuckle(j,2,3,'t'))/2; c3=(knuckle(j,3,2,'h')+knuckle(j,3,3,'t'))/2; along=norm(knuckle(j,2,3,'t')-knuckle(j,2,2,'h')); R=c2-c3; R=norm(R-(R@along)*along); th=j['finger1-1'+S+'t']; T_=th-c2; T_=norm(T_-(T_@along)*along); N=norm(R*.62+T_*.38); print('side',R.round(2),'to the thumb',T_.round(2),'N',N.round(2),'along',along.round(2))
    sel=np.nonzero((main=='finger2-2'+S)|(main=='finger2-3'+S))[0]; h=X[sel]@N; k=np.argsort(-h)[:8]; lim=np.sort(h)[-3:].mean(); at=X[sel][k].mean(0); o=at+N*(lim-at@N); tip=np.nonzero(main=='finger1-3'+S)[0]; s2=np.nonzero(main=='finger1-2'+S)[0]
    def cost(q):
        Q=dict(P); Q['finger1-1']=(q[0],q[1],q[2]); Q['finger1-2']=(q[3],0,0); Q['finger1-3']=(q[4],0,0); Y,jj=go(Q); y=Y[tip]; h=(y-o)@N; k=np.argsort(h)[:6]; low=h[k].mean(); low2=np.sort((Y[s2]-o)@N)[:5].mean(); a,b=jj['finger1-3'+S+'h'],jj['finger1-3'+S+'t']; d=norm(b-a); c=(low-.8)**2*(1 if low>.8 else 4); e=y[k].mean(0)-o; e=e-(e@N)*N; c+=.03*(e@e); c+=30*(d@N+.06)**2+3*max(0,1.-low2)**2; nn=outward(Y)[tip]; c+=60*(1+(nn[k]@N).mean())**2; return c+.003*(q[0]**2+q[1]**2+.5*q[2]**2)+.02*max(0,-q[4]-14)**2+.02*max(0,-q[3]-5)**2+.002*(q[3]**2+q[4]**2)
    best=None
    for s_ in ((10,-10,20,10,10),(30,0,30,10,0),(20,20,0,20,20),(0,-20,40,20,10),(0,0,0,10,0)):
        m=minimize(cost,s_,method='Nelder-Mead',options={'maxiter':900,'xatol':.3,'fatol':.02,'adaptive':True}); print('   ',m.x.round(1),round(m.fun,2))
        if best is None or m.fun<best.fun: best=m
    q=best.x; P['finger1-1']=(float(q[0]),float(q[1]),float(q[2])); P['finger1-2']=(float(q[3]),0,0); P['finger1-3']=(float(q[4]),0,0); Y,jj=go(P); d=jj['finger1-3'+S+'t']-jj['finger1-3'+S+'h']; d=norm(d-(d@N)*N); print('thumb points',d.round(2)); return P,o+N*.4,N,d
if __name__=='__main__':
    P,o,a=fist2(); json.dump({'P':P,'P0':list(map(float,o)),'A':list(map(float,a)),'r':6.},open('pose_fist.json','w')); print('fist',o.round(1),a.round(2))
    P,o,N,v=give(); json.dump({'P':P,'o':list(map(float,o)),'n':list(map(float,N)),'d':list(map(float,v))},open('pose_pinch.json','w')); print('pinch',o.round(1),N.round(2),v.round(2),round(time.time()-t,1))
