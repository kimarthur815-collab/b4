exec(open('bake.py').read().split("key=direct(P,N,rig,24)")[0]); E=np.load('E.npy'); key=np.load('key.npy'); B=(E*A).astype(np.float32)
rng=np.random.default_rng(3); n=600; p=np.stack([rng.uniform(-2.9,2.9,n),rng.uniform(.1,2.1,n),rng.uniform(-2.9,2.9,n)],1).astype(np.float32); d=rng.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; d=d.astype(np.float32)
C0=(np.abs(P[:,1])<.02)&(M==0)&(np.abs(P[:,0])<2.6)&(np.abs(P[:,2])<2.6); k=direct(p,d,rig,64); raw=direct(P[C0][:200],N[C0][:200],rig,16).mean(); sc=key[C0][:200].mean()/raw; k=k*sc; g=gather(p,d,B,1024)
def frm(k,v): x,y,z=v[:,0],v[:,1],v[:,2]; return [v,np.stack([-z,y,x],1),np.stack([-x,y,-z],1),np.stack([z,y,-x],1)][k]
def row(p,n,U=(-2.3,0,2.3),e=8):
    s=0
    for u in U:
        a=np.array([u,5.3,3.35]); l=a-p; d2=(l**2).sum(1); l/=np.sqrt(d2)[:,None]; q=a-np.array([u*.35,0,.335]); q/=np.linalg.norm(q); c=np.maximum(l@q,0)**e; s=s+np.maximum((n*l).sum(1),0)*c/d2
    return s
for U,e in [((-2.3,0,2.3),8),((-2.0,0,2.0),8),((-1.6,1.6),8),((-2.3,0,2.3),10)]:
    t=sum(row(frm(j,p),frm(j,d),U,e) for j in range(4)); y=k[:,1]; c=(t*y).sum()/(t*t).sum(); print(U,e,'C',c.round(3),'rms',np.sqrt(((c*t-y)**2).mean()).round(4),'mean',y.mean().round(3),'max err',np.abs(c*t-y).max().round(3))
print('colour',(k.sum(0)/k[:,1].sum()).round(3),(g.sum(0)/g[:,1].sum()).round(3))
# what comes back from the canvas
def back(p,n,a=(4.0,.041,.35,1.0,.5,.6)):
    R,f,w,p0,p1,al=a; h=p[:,1]; r2=p[:,0]**2+p[:,2]**2; F=R*R/(R*R+h*h)*np.maximum(1-f*r2,.2); D=np.stack([-p[:,0]*w,-np.maximum(h,.25),-p[:,2]*w],1); D/=np.linalg.norm(D,axis=1)[:,None]; t=np.clip((1+(n*D).sum(1))/2,0,1); return al*F*t**(p0+p1*h)
from scipy.optimize import least_squares
q=least_squares(lambda a:back(p,d,a)-g[:,1],[4.0,.041,.35,1.0,.5,.6]); print('back',q.x.round(3),'rms',np.sqrt((q.fun**2).mean()).round(4),'mean',g[:,1].mean().round(3))
