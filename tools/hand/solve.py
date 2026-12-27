from grip_pose import *
import sys,json,time
def finger(f,P,P0,A,r,tar=(-1.4,-1.4,-1.6),spread=0,base=None):
    """how far the three joints of a finger bend until every piece of it touches the bar"""
    sel=[np.nonzero(main==f'finger{f}-{k}'+S)[0] for k in (1,2,3)]
    def cost(q):
        Q=dict(P); 
        for k in (1,2,3): Q[f'finger{f}-{k}']=(q[k-1],spread if k==1 else 0,0)
        X,_=go(Q); c=0
        for k in range(3):
            d,_h=dist(X[sel[k]],P0,A,r); d=np.sort(d)[:4].mean(); c+=(d-tar[k])**2*(1 if d>tar[k] else 2.5)
        return c+.004*(q[2]-.55*q[1])**2+.0015*(q[0]-q[1]*.8)**2+(50*max(0,-q[2])**2)
    best=None
    for s in ((40,55,25),(60,60,30),(30,75,40)):
        m=minimize(cost,s,method='Nelder-Mead',options={'maxiter':120,'xatol':.3,'fatol':.02}); 
        if best is None or m.fun<best.fun: best=m
    print('finger',f,best.x.round(1),round(best.fun,2)); return best.x
def thumb(P,P0,A,r,along=.8,tar=(0.,-1.2),reg=.004,start=None,side=None):
    """the thumb lies along the bar: its last two pieces touch, and it points the way the bar goes"""
    s2=np.nonzero(main=='finger1-2'+S)[0]; s3=np.nonzero(main=='finger1-3'+S)[0]
    def cost(q):
        Q=dict(P); Q['finger1-1']=(q[0],q[1],q[2]); Q['finger1-2']=(q[3],0,0); Q['finger1-3']=(q[4],0,0); X,j=go(Q)
        d2=np.sort(dist(X[s2],P0,A,r)[0])[:4].mean(); d3=np.sort(dist(X[s3],P0,A,r)[0])[:5].mean(); u=norm(j['finger1-3'+S+'t']-j['finger1-2'+S+'t']); c=(d3-tar[1])**2*(1 if d3>tar[1] else 3)+.5*(max(0,tar[0]-d2))**2*3+.12*max(0,d2-3)**2+90*(u@A-along)**2
        if side is not None: e=j['finger1-3'+S+'t']-P0; e=norm(e-(e@A)*A); c+=60*(1-e@norm(np.array(side,float)))
        return c+reg*(q[0]**2+q[1]**2+.5*q[2]**2)+.01*max(0,-q[4]-12)**2+.01*max(0,-q[3]-5)**2+.002*(q[3]**2+q[4]**2)
    best=None
    for s in (start or ((0,0,0,5,5),(15,-15,10,10,10),(-15,15,-10,10,0),(20,10,0,20,10))):
        m=minimize(cost,s,method='Nelder-Mead',options={'maxiter':420,'xatol':.3,'fatol':.02,'adaptive':True}); 
        if best is None or m.fun<best.fun: best=m
    print('thumb',best.x.round(1),round(best.fun,2)); return best.x
def bar(theta,r,z,y0=88.):
    t=np.radians(theta); A=np.array([-np.sin(t),np.cos(t),0.]); return np.array([0,y0,z+r]),A
def close(theta=65,r=14.,z=27.5,y0=88.,meta=True,**k):
    P0,A=bar(theta,r,z,y0); P={'metacarpal3':(3,0,0),'metacarpal4':(7,0,0)} if meta else {}
    for f in (2,3,4,5): q=finger(f,P,P0,A,r,spread={2:-1,3:0,4:1,5:3}[f]*1.); P.update({f'finger{f}-{i+1}':(float(q[i]),{2:-1,3:0,4:1,5:3}[f]*1. if i==0 else 0,0) for i in range(3)})
    q=thumb(P,P0,A,r,**k); P['finger1-1']=(float(q[0]),float(q[1]),float(q[2])); P['finger1-2']=(float(q[3]),0,0); P['finger1-3']=(float(q[4]),0,0); return P,P0,A
if __name__=='__main__':
    t=time.time(); P,P0,A=close(); print(round(time.time()-t,1),'s'); json.dump({'P':P,'P0':P0.tolist(),'A':A.tolist(),'r':14.},open('torch_pose.json','w')); print(P)
