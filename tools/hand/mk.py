# mk.py name theta y0 z r wristdev [thumb along] : theta is seen from the hand; the wrist is bent sideways towards the little finger afterwards
import sys,json
from solve import *
n,th,y0,z,r,dev=sys.argv[1],*[float(v) for v in sys.argv[2:7]]; along=float(sys.argv[7]) if len(sys.argv)>7 else .8
P0,A=bar(th,r,z,y0); P={'metacarpal3':(5,0,0),'metacarpal4':(12,0,0)}
for f in (2,3,4,5): sp={2:-1,3:0,4:1,5:3}[f]; q=finger(f,P,P0,A,r,spread=sp); P.update({f'finger{f}-{i+1}':(float(q[i]),sp if i==0 else 0,0) for i in range(3)})
q=thumb(P,P0,A,r,along=along); P['finger1-1']=(float(q[0]),float(q[1]),float(q[2])); P['finger1-2']=(float(q[3]),0,0); P['finger1-3']=(float(q[4]),0,0)
# turn the hand in the wrist, and the bar with it
if dev:
    X0,j0=go(P); 
    for s in (1,-1):
        P['wrist']=(0,s*dev,0); X1,j1=go(P); a,b=j0['finger3-1'+S+'h'],j1['finger3-1'+S+'h']
        if b[0]>a[0]: break   # towards +x: the side of the little finger
    U0=np.stack([norm(j0['finger2-1'+S+'h']-j0['finger5-1'+S+'h']),norm(j0['finger3-1'+S+'h']-j0['finger5-1'+S+'h']-0)],0); k=np.radians(dev); o=j0['wrist'+S+'h']
    ids_=[j0[q] for q in ('finger2-1.Lh','finger5-1.Lh','finger3-1.Lh','finger4-1.Lh')]; ids2=[j1[q] for q in ('finger2-1.Lh','finger5-1.Lh','finger3-1.Lh','finger4-1.Lh')]; a_=np.array(ids_); b_=np.array(ids2); ca,cb=a_.mean(0),b_.mean(0); H_=(a_-ca).T@(b_-cb); u_,s_,vt_=np.linalg.svd(H_); D=np.diag([1,1,np.sign(np.linalg.det(vt_.T@u_.T))]); R=vt_.T@D@u_.T; P0=R@(P0-ca)+cb; A=R@A; print('bar turned to',np.degrees(np.arccos(A[1])).round(1))
json.dump({'P':P,'P0':list(map(float,P0)),'A':list(map(float,A)),'r':r},open(n+'.json','w'))
