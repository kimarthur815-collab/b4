# a windscreen that something has struck: where the lines run, how bright each of them is, what is crushed, and how long something would need that seeps along them.
# crack.py outdir ; the glass is 1.60 m wide and .80 m along its slope, 0 0 is its middle at the foot. see README.md
import sys,math,numpy as np,cv2
from skimage.graph import MCP_Geometric
OUT=sys.argv[1]; W,H=2048,1024; Q=3; X0,X1,Y0,Y1=-.80,.80,0,.80; C=(.03,.375); R=np.random.default_rng(38)
px=lambda p:(( (p[0]-X0)/(X1-X0)*W-.5)*Q,((Y1-p[1])/(Y1-Y0)*H-.5)*Q)
line=np.zeros((H*Q,W*Q),np.float32); core=np.zeros_like(line)
def stroke(P,b,w,img=line):
    for a,c,v,u in zip(P,P[1:],b,w):
        t=np.zeros_like(img[:1,:1]); p,q=[tuple(int(round(k*16)) for k in px(z)) for z in(a,c)]; m=max(1,int(round(u*Q))); x0=max(0,min(p[0],q[0])//16-m-3); y0=max(0,min(p[1],q[1])//16-m-3); x1=min(W*Q,max(p[0],q[0])//16+m+4); y1=min(H*Q,max(p[1],q[1])//16+m+4)
        if x1<=x0 or y1<=y0: continue
        s=np.zeros((y1-y0,x1-x0),np.float32); cv2.line(s,(p[0]-x0*16,p[1]-y0*16),(q[0]-x0*16,q[1]-y0*16),1.,m,cv2.LINE_AA,4); img[y0:y1,x0:x1]=np.maximum(img[y0:y1,x0:x1],s*v)
# rays from where it was struck: they bend a little, split, and some of them run on to the edge
N=17; A=np.sort((np.arange(N)+R.uniform(-.34,.34,N))/N*2*math.pi); rays=[]
def ray(a,r0,r1,w0,depth=0,b0=1.):
    P=[(C[0]+math.cos(a)*r0,C[1]+math.sin(a)*r0)]; r=r0; bend=R.normal(0,.10); B=[];S=[]; k=R.uniform(.45,1.)*b0
    while r<r1:
        d=R.uniform(.010,.028)*(1+r*1.5); r+=d; a+=bend*d*3+R.normal(0,.030); P.append((P[-1][0]+math.cos(a)*d,P[-1][1]+math.sin(a)*d)); f=1-(r/r1)**1.6*.62
        if R.random()<.22: k=R.uniform(.25,1.)*b0
        B.append(k*f); S.append(max(.7,w0*f))
        if depth<2 and r>.05 and R.random()<.055: ray(a+R.choice([-1,1])*R.uniform(.25,.75),0,0,0) if False else rays.append(fork(P[-1],a+R.choice([-1,1])*R.uniform(.22,.62),R.uniform(.05,.20)*(1-.3*depth),w0*.72,b0*.8))
    stroke(P,B,S); return P
def fork(p,a,l,w,b):
    P=[p];B=[];S=[];r=0
    while r<l: d=R.uniform(.009,.020); r+=d; a+=R.normal(0,.05); P.append((P[-1][0]+math.cos(a)*d,P[-1][1]+math.sin(a)*d)); f=1-r/l*.7; B.append(b*R.uniform(.4,1.)*f); S.append(max(.7,w*f))
    stroke(P,B,S); return P
L=[.12+.20*R.random()**1.3 for _ in range(N)]
for a in (math.pi*1.02,math.pi*.80,.10,math.pi*1.42,math.pi*.42): L[int(np.argmin(np.abs(np.angle(np.exp(1j*(A-a))))))]=R.uniform(.52,.80)
main=[ray(a,.004,l,2.1) for a,l in zip(A,L)]
# rings between them, in pieces: close together near the middle
def on(P,r):
    for p,q in zip(P,P[1:]):
        a,b=[math.hypot(z[0]-C[0],z[1]-C[1]) for z in(p,q)]
        if a<=r<=b: k=(r-a)/(b-a+1e-9); return (p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k)
r=.010
while r<.215:
    for i in range(N):
        if R.random()<(.10 if r<.06 else .30 if r<.12 else .56): continue
        a,b=on(main[i],r*R.uniform(.93,1.07)),on(main[(i+1)%N],r*R.uniform(.93,1.07))
        if not a or not b: continue
        m=[(a[0]+b[0])/2,(a[1]+b[1])/2]; d=math.hypot(m[0]-C[0],m[1]-C[1])+1e-6; k=1+R.uniform(-.02,.05); m=(C[0]+(m[0]-C[0])*k,C[1]+(m[1]-C[1])*k); v=R.uniform(.25,1.)*(1-r*2.2); stroke([a,m,b],[v,v*R.uniform(.6,1.)],[max(.8,1.9-r*5)]*2)
    r+=.0075+r*.105*R.uniform(.8,1.3)
# where it is crushed: splinters, white powder
for _ in range(1500):
    r_=abs(R.normal(0,.019)); a=R.uniform(0,2*math.pi); p=(C[0]+math.cos(a)*r_*1.15,C[1]+math.sin(a)*r_); a2=R.uniform(0,2*math.pi); l=R.uniform(.0008,.0045); stroke([p,(p[0]+math.cos(a2)*l,p[1]+math.sin(a2)*l)],[R.uniform(.15,1.)],[R.uniform(.6,1.6)],core)
for P in main: # and along the first piece of every ray
    for p in P[:7]:
        for _ in range(7): a2=R.uniform(0,2*math.pi); l=R.uniform(.0008,.004); q=(p[0]+R.normal(0,.0022),p[1]+R.normal(0,.0022)); stroke([q,(q[0]+math.cos(a2)*l,q[1]+math.sin(a2)*l)],[R.uniform(.1,.7)],[.8],core)
small=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
line,core=small(line),small(core); yy,xx=np.mgrid[0:H,0:W]; gx=X0+(xx+.5)/W*(X1-X0); gy=Y1-(yy+.5)/H*(Y1-Y0); d=np.hypot(gx-C[0],gy-C[1]); haze=np.exp(-(d/.016)**2)*.55+np.exp(-(d/.045)**2)*.10
powder=np.clip(core*.9+haze*(.55+.45*cv2.GaussianBlur(R.random((H,W)).astype(np.float32),(0,0),1.1)*2-.45),0,1)
# how long until it is black there: along the lines it runs, through the glass between them it only creeps
def cloud(s,seed): r=np.random.default_rng(seed); o=np.zeros((H//2,W//2),np.float32); a=1; t=0
def noise(s,seed):
    r=np.random.default_rng(seed); o=np.zeros((H//2,W//2),np.float32); t=0
    for k in range(4): n=max(2,int(s*2**k)); o+=cv2.resize(r.random((n//2+2,n+2)).astype(np.float32),(W//2,H//2),interpolation=cv2.INTER_CUBIC)*.55**k; t+=.55**k
    return o/t
h=cv2.resize(np.maximum(line,core),(W//2,H//2),interpolation=cv2.INTER_AREA); n=noise(14,5); cost=1/(1+26*np.clip(h*2.2,0,1))*(.35+1.5*n**1.5); c0=(int((Y1-C[1])/(Y1-Y0)*H/2),int((C[0]-X0)/(X1-X0)*W/2)); T=MCP_Geometric(cost).find_costs([c0])[0]; T=np.where(np.isfinite(T),T,T[np.isfinite(T)].max()).astype(np.float32); T/=np.percentile(T,99.6); T=np.clip(T,0,1)**.8; T=cv2.GaussianBlur(T,(0,0),.8)
# what lies on the glass: a grey film, wiped away in two arcs, streaks, spots of dried drops
f=noise(20,8)*.6+noise(90,9)*.4; g=np.zeros((H//2,W//2),np.float32); X=gx[::2,::2]; Y=gy[::2,::2]
for cx,r0,r1 in((-.40,.12,.58),(.24,.14,.52)):
    a=np.arctan2(Y+.03,X-cx); q=np.hypot(X-cx,Y+.03); inn=np.clip((q-r0)/.012,0,1)*np.clip((r1-q)/.012,0,1)*np.clip((a-.10)/.03,0,1)*np.clip((2.75-a)/.03,0,1); st=np.interp(q,np.linspace(0,.7,900),np.convolve(np.random.default_rng(int(r1*100)).random(900),np.ones(3)/3,'same')); g=np.maximum(g,inn*(.80+.20*(st>.46))); g=np.where(np.abs(q-r1)<.004,np.minimum(g,.2),g)
drop=np.zeros((H//2,W//2),np.float32)
for _ in range(620): x,y,r_=R.integers(0,W//2),R.integers(0,H//2),R.uniform(1.0,3.4); cv2.circle(drop,(int(x*8),int(y*8)),int(r_*8),float(R.uniform(.2,.8)),1,cv2.LINE_AA,3)
dirt=np.clip((.30+.9*f)*(1-g*.86)*.8+drop*(1-g)*.6+.05*f,0,1); dirt=cv2.resize(dirt,(W//2,H//2))
w=lambda n,a,q:cv2.imwrite(f'{OUT}/{n}.webp',(np.clip(a,0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
w('line',line,88); w('powder',powder,80); w('black',T,90); w('dirt',dirt,70)
prev=np.clip(line+powder,0,1); cv2.imwrite(f'{OUT}/see.png',np.hstack([(prev[::2,::2]*255).astype(np.uint8),(T*255).astype(np.uint8)])); cv2.imwrite(f'{OUT}/see2.png',np.hstack([((T<k)*255).astype(np.uint8)[::2,::2] for k in(.10,.25,.45,.7)])); cv2.imwrite(f'{OUT}/see3.png',(dirt*255).astype(np.uint8))
