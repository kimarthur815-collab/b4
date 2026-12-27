# fp.py name [theta y0 z r] : closes the hand around the torch and shows it the way it is seen in the game
import subprocess,sys,json,pickle
from solve import *
from torch_mesh import torch
def build_hand(P):
    V0,V1,F1,T,FT,J,Jp,ax=hand(P); wr,B=frame(Jr,ax0[2]); Vm=(V1-wr)@B.T; a,b,u,fu=subdivide(Vm,F1,T,FT); return a,b,u,fu,V0,F1,T,FT,J
def place_torch(P0,A,roll=0,shift=0.):
    Vt,Ft,Nt,*_=torch(); x=norm(np.cross(A,[0,0,1.])); y=np.cross(A,x); c,s=np.cos(np.radians(roll)),np.sin(np.radians(roll)); X=c*x+s*y; Y=np.cross(A,X); M=np.stack([X,Y,A],0); return Vt@M+(P0/1000+A*shift/1000),Ft,Nt@M
def to_eye(V,A,P0,pos,aim,lean=20,mir=True):
    """from the hand's own axes to the eye's: the bar points where it shines, the forearm comes up from below"""
    P=V.copy(); a=A.copy(); p=P0/1000; Y=np.array([0,1.,0])
    if mir: P[:,0]*=-1; a=a*[-1,1,1]; p=p*[-1,1,1]
    yp=norm(Y-(Y@a)*a); zc=np.cross(a,yp); f=norm(np.array(aim)-np.array(pos)); up=np.array([-np.sin(np.radians(lean)),np.cos(np.radians(lean)),0]); u=norm(up-(up@f)*f); w=np.cross(f,u); R=np.stack([f,u,w],1)@np.stack([a,yp,zc],0); return (P-p)@R.T+np.array(pos),R
if __name__=='__main__':
    th,y0,z,r=[float(v) for v in (sys.argv[2:6] or (68,80,27,13.4))]; import solve
    P0,A=bar(th,r,z,y0); P={'metacarpal3':(5,0,0),'metacarpal4':(12,0,0),'metacarpal1':(0,0,0)}
    for f in (2,3,4,5): sp={2:-1,3:0,4:1,5:3}[f]; q=finger(f,P,P0,A,r,spread=sp); P.update({f'finger{f}-{i+1}':(float(q[i]),sp if i==0 else 0,0) for i in range(3)})
    q=thumb(P,P0,A,r); P['finger1-1']=(float(q[0]),float(q[1]),float(q[2])); P['finger1-2']=(float(q[3]),0,0); P['finger1-3']=(float(q[4]),0,0)
    json.dump({'P':P,'P0':P0.tolist(),'A':A.tolist(),'r':r},open(sys.argv[1]+'.json','w'))
