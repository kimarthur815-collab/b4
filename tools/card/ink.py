# what is drawn by hand around them: strokes, the light of a torch, water. all in the print's own size
import numpy as np,cv2
def stroke(o,P,w,v):
    P=np.array(P,np.float32); n=len(P)
    for k in range(n-1):
        t=(k+.5)/(n-1); r=w*(.62+.38*np.sin(np.pi*min(1,t*1.15+.08))); a,b=P[k],P[k+1]; cv2.line(o,(int(a[0]*16),int(a[1]*16)),(int(b[0]*16),int(b[1]*16)),float(v),max(1,int(round(r))),cv2.LINE_AA,4)
def dash(o,x,y,ang,l,w=7,v=.30,bend=.0,rng=None):
    a=np.deg2rad(ang); n=9; t=np.linspace(-.5,.5,n); q=np.stack([t*l,bend*l*(t*t*4-1)*-1],1); j=(rng.normal(0,.45,(n,2)) if rng is not None else 0); P=np.stack([x+q[:,0]*np.cos(a)-q[:,1]*np.sin(a),y-(q[:,0]*np.sin(a)+q[:,1]*np.cos(a))],1)+j; stroke(o,P,w,v)
def arc(o,cx,cy,r,a0,a1,w=6,v=.30,ry=1.,rng=None):
    n=22; t=np.deg2rad(np.linspace(a0,a1,n)); P=np.stack([cx+r*np.cos(t),cy-r*ry*np.sin(t)],1); P+=rng.normal(0,.5,P.shape) if rng is not None else 0; stroke(o,P,w,v)
