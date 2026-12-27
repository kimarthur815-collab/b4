# the torch: a turned aluminium body with rings of knurling, a clip switch on its side, a head with a glass
import numpy as np
def turned(prof,n=40):
    """prof: (t along, r, v)  -> points, faces, normals, uv (u around, v along the profile)"""
    prof=np.array(prof,float); th=np.linspace(0,2*np.pi,n+1); T=prof[:,0]; R=prof[:,1]; d=np.r_[0,np.cumsum(np.hypot(np.diff(T),np.diff(R)))]
    V=np.stack([np.outer(R,np.cos(th)),np.outer(R,np.sin(th)),np.repeat(T[:,None],n+1,1)],2); 
    dt=np.gradient(T); dr=np.gradient(R); 
    N=np.stack([np.outer(dt,np.cos(th)),np.outer(dt,np.sin(th)),np.repeat(-dr[:,None],n+1,1)],2); N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9)
    q=lambda i,j:i*(n+1)+j; F=np.array([(q(i,j),q(i,j+1),q(i+1,j+1),q(i+1,j)) for i in range(len(prof)-1) for j in range(n)]); return V.reshape(-1,3),F,N.reshape(-1,3),d,T,R,th
def edge(a,b,c=.6):
    """a corner that is a little round: from a to b past the corner"""
    return [a,b]
PROF=[(-68, 0), (-68, 8.6), (-67.6, 10.2), (-66.6, 11.4), (-65, 12.2), (-62, 12.6), (-61.6, 12.6), (-61.4, 11.9), (-60.2, 11.9), (-60, 12.9), (-59.6, 13.3), (-44, 13.4), (-43.6, 13.0), (-42.4, 13.0), (-42, 13.4), (-20, 13.4), (0, 13.4), (20, 13.4), (42, 13.4), (42.4, 13.0), (43.6, 13.0), (44, 13.4), (55, 13.4), (55.6, 13.8), (57, 14.3), (61, 15.6), (66, 17.6), (70, 19.2), (73, 19.9), (76, 20.1), (76.5, 19.6), (78.4, 19.6), (78.9, 20.1), (82.1, 20.1), (82.6, 19.6), (84.5, 19.6), (85, 20.1), (88.2, 20.1), (88.7, 19.6), (90.6, 19.6), (91.1, 20.1), (96, 20.2), (97, 21.0), (98, 21.4), (104, 21.4), (105.2, 21.0), (105.8, 20.2), (105.4, 18.8), (103.0, 18.2), (101.6, 17.8), (101.4, 17.0), (101.3, 8), (101.3, 0)]
def torch(n=44):
    p=[(t/1000,max(r,.01)/1000) for t,r in PROF]; return turned(p,n)
