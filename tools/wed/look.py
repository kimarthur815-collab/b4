import numpy as np,cv2,sys
def pic(V,T,col,a,e=5,K=880,W=620,H=900,at=(0,.5,0)):
    n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; a,e=np.radians(a),np.radians(e); f=np.array([np.cos(a)*np.cos(e),np.sin(e),np.sin(a)*np.cos(e)]); r=np.cross(-f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,-f); P=V-np.array(at); D=P[T].mean(1)@f; im=np.full((H,W,3),90,np.uint8); L=f*.7+r*.4+u*.45
    S=np.stack([W/2+P@r*K,H/2-P@u*K],1)
    for i in np.argsort(D):
        if n[i]@f<0: continue
        k=.35+.65*max(0,n[i]@L); cv2.fillConvexPoly(im,(S[T[i]]*8).round().astype(np.int32),tuple(float(x*k) for x in col[i]),cv2.LINE_AA,3)
    return im
if __name__=='__main__':
    d=np.load('rig.npz'); V,T=d['V'],d['T']; col=np.where(d['hair'][T].mean(1)[:,None]>.5,(45,45,60),(215,215,222.)); col=np.where((np.abs(d['W'][T][:,:,[9,10,11,15,16,17]]).sum(2).mean(1)>.5)[:,None],(150,170,225),col)
    cv2.imwrite('rig.jpg',np.hstack([pic(V,T,col,0),pic(V,T,col,40),pic(V,T,col,0,10,2600,at=(0,.65,0)),pic(V,T,col,50,25,2600,at=(0,.65,0))]))
