# the flat hand that leans against something: bent back in the wrist, all of it touches one plane
from poses4 import *
P=flat(); P['wrist']=(-52,0,0); P.update({'finger2-1':(-2,-6,0),'finger2-2':(6,0,0),'finger2-3':(4,0,0),'finger3-1':(-2,-1,0),'finger3-2':(7,0,0),'finger3-3':(4,0,0),'finger4-1':(-2,5,0),'finger4-2':(8,0,0),'finger4-3':(4,0,0),'finger5-1':(-3,13,0),'finger5-2':(9,0,0),'finger5-3':(4,0,0),'finger1-1':(-10,-18,0),'finger1-2':(2,0,0),'finger1-3':(6,0,0)})
X,j=go(P); Y=norm(j['finger3-1'+S+'h']-j['wrist'+S+'h']); side=norm(j['finger5-1'+S+'h']-j['finger2-1'+S+'h']); n=np.cross(side,Y); n=norm(n); n=n if n@(j['finger3-3'+S+'t']-j['finger3-1'+S+'h'])*1>-1e9 and n[2]>0 else -n
# the plane: under the finger tips and the ball of the hand
sel=np.array([m.startswith('finger') and not m.startswith('finger1') or m.startswith('metacarpal') or m.startswith('wrist') for m in main]); Q=X[sel]; best=None
from scipy.optimize import minimize
def f(a): v=norm(n+a[0]*Y+a[1]*side); h=Q@v; t=[np.sort((X[np.nonzero(main==f'finger{k}-3'+S)[0]])@v)[-4:].mean() for k in (2,3,4,5)]; heel=np.sort(X[np.nonzero([m.startswith('metacarpal') or m.startswith('wrist') for m in main])[0]]@v)[-10:].mean(); top=h.max(); return sum((top-q)**2 for q in t)+1.5*(top-heel)**2
m=minimize(f,(0,0),method='Nelder-Mead'); v=norm(n+m.x[0]*Y+m.x[1]*side); top=np.sort(Q@v)[-12:].mean(); d=norm(Y-(Y@v)*v); c=(j['finger3-1'+S+'h']+j['wrist'+S+'h'])/2; o=c+v*(top-c@v); print('gaps',round(m.fun,1),'n',v.round(2),'d',d.round(2),'o',o.round(1),'forearm against the plane',np.degrees(np.arcsin(abs(v[1]))).round(0))
json.dump({'P':{k:list(map(float,q)) for k,q in P.items()},'o':list(map(float,o)),'n':list(map(float,v)),'d':list(map(float,d))},open('pose_open.json','w'))
