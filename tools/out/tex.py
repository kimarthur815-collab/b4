# the pictures on the things outside the shutter: the ramp, the walls beside it, the houses across the street
import numpy as np, cv2
rg=np.random.default_rng(5); S=300
lin=lambda k:(cv2.imread(f'c{k}.png').astype('f4')/255)**2*2.6
def tile(im,w,h,m,ox=0,oy=0,px=S): # so many metres of it
    n=int(round(m*px)); a=cv2.resize(im,(n,n),interpolation=cv2.INTER_AREA); W,H=int(round(w*px)),int(round(h*px)); a=np.roll(a,(int(oy*px),int(ox*px)),(0,1)); return np.tile(a,(H//n+1,W//n+1,1))[:H,:W]
def noise(w,h,cell,oct=5,gain=.5,seed=0): # fractal, 0..1, w x h pixels, cell: size of the largest patch in pixels
    r=np.random.default_rng(seed); o=np.zeros((h,w),'f4'); a=1; s=0
    for k in range(oct):
        c=max(1.5,cell/2**k); g=r.random((int(h/c)+4,int(w/c)+4)).astype('f4'); g=cv2.resize(g,(int((g.shape[1])*c),int((g.shape[0])*c)),interpolation=cv2.INTER_CUBIC)[int(c):int(c)+h,int(c):int(c)+w]; o+=a*g; s+=a; a*=gain
    o/=s; return np.clip((o-.5)*1.9+.5,0,1)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def out(n,c): cv2.imwrite(f't/{n}.png',(np.clip(np.where(c<.0031308,c*12.92,1.055*np.maximum(c,1e-6)**(1/2.4)-.055),0,1)*255).round().astype('u1'))
def grey(n,g): cv2.imwrite(f't/{n}.png',(np.clip(g,0,1)*65535).astype('u2'))
# ---- the ramp: x 0..3.25 (left to right), y -.2..18.8 (downwards in the picture)
W,L=3.25,19.; w,h=int(W*S),int(L*S); X,Y=np.meshgrid((np.arange(w)+.5)/S,(np.arange(h)+.5)/S-.2); X=X.astype('f4'); Y=Y.astype('f4')
a=tile(lin(0),W,L,2.7)*.55+tile(lin(6),W,L,1.9,.7,.3)*.45; big=noise(w,h,520,5,.55,1); mid=noise(w,h,120,5,.6,2)
c=a*np.array([.245,.262,.268],'f4')*(.72+.56*big)[...,None]
lane=sum(np.exp(-(np.abs(X-W/2-o+.05*np.sin(Y*.7+o))/.24)**2.4) for o in(-.74,.74)); c*=(1-lane*(.24+.22*mid))[...,None]
# rings pressed into it, so that no tyre slips
P=.150; q=P*.866; j=np.floor(Y/q); u=(X/P+.5*(j%2))%1-.5; v=Y/q-j-.5; r=np.hypot(u*P,v*q); ring=np.exp(-((r-.050)/.0062)**2); on=ss(1.55,1.62,Y)*(1-ss(16.6,16.7,Y))*ss(.10,.13,X)*ss(.10,.13,W-X); wear=.55+.45*noise(w,h,200,4,.6,3); ring*=on*wear*(1-.45*lane)
joint=sum(np.exp(-((Y-y0)/.006)**2) for y0 in(1.3,4.9,8.5,12.1,15.7)); c*=(1-.52*ring)[...,None]; c*=(1-.6*joint)[...,None]
# water: along the kerb on the right and before the grating
n=noise(w,h,330,6,.55,7); wet=ss(.52,.60,n+.30*np.exp(-((X-W+.42)/.26)**2)+.26*np.exp(-((Y-.30)/.75)**2)+.12*np.exp(-((X-.40)/.16)**2)-.10*ss(6,15,Y)); damp=ss(.40,.68,n+.34*np.exp(-((X-W+.42)/.34)**2)+.30*np.exp(-((Y-.35)/1.1)**2)+.10); c*=(1-.36*damp)[...,None]
edge=np.exp(-np.minimum(X-.16,W-.16-X)/.10); c*=(1-.45*np.clip(edge,0,1)*(.6+.4*mid))[...,None]; c=c*(1-(.30*edge*mid)[...,None])+np.array([.030,.050,.040],'f4')*(.30*edge*mid)[...,None]
oil=np.zeros((h,w),'f4')
for _ in range(16): cv2.ellipse(oil,(int(rg.uniform(.9,2.4)*S),int(rg.uniform(.9,14)*S)),(int(rg.uniform(.02,.11)*S),int(rg.uniform(.03,.16)*S)),rg.uniform(0,180),0,360,float(rg.uniform(.3,.9)),-1)
oil=cv2.GaussianBlur(oil,(0,0),S*.012)*(.5+mid*.7); c*=(1-.6*np.clip(oil,0,1))[...,None]
out('ramp',c); grey('ramp_r',np.clip(.80-.70*wet-.18*damp,.06,1)); f=a.mean(-1); f=f-cv2.GaussianBlur(f,(0,0),20); grey('ramp_h',.55+f*.06*(1-.9*wet)-.42*ring*(1-.75*wet)-.2*joint-.10*wet)
# ---- the walls beside it: y -.1..18.9 along, 3.4 m high. picture from top to bottom
def wall(name,seed,moss):
    L,Hh=19.,3.4; w,h=int(L*S*.8),int(Hh*S*.8); px=S*.8; X,Z=np.meshgrid((np.arange(w)+.5)/px,Hh-(np.arange(h)+.5)/px); a=tile(lin(4),L,Hh,2.7,seed*.7,.35,px)*.62+tile(lin(2),L,Hh,2.7,.2,.55,px)*.38; big=noise(w,h,620,5,.55,seed); c=a*np.array([.300,.322,.330],'f4')*(.74+.5*big)[...,None]
    r=np.random.default_rng(seed); st=cv2.resize(r.random((1,int(L*9))).astype('f4'),(w,1),interpolation=cv2.INTER_CUBIC)*.55+cv2.resize(r.random((1,int(L*34))).astype('f4'),(w,1),interpolation=cv2.INTER_CUBIC)*.45; st=np.clip(st,0,1); len_=cv2.resize(r.random((1,int(L*7))).astype('f4'),(w,1),interpolation=cv2.INTER_CUBIC)*2.2+.35; run=ss(.50,.85,st)*np.exp(-(Hh-.2-Z)/np.maximum(len_,.1)); c*=(1-.66*np.clip(run,0,1))[...,None]
    lime=ss(.78,.95,np.roll(st,w//3,1))*np.exp(-((Z-1.9)/.8)**2)*noise(w,h,90,4,.6,seed+3); c=c+np.array([.17,.18,.18],'f4')*(lime*.55)[...,None]
    n=noise(w,h,150,6,.6,seed+9); fine=noise(w,h,34,4,.6,seed+31); foot=np.exp(-np.maximum(Z-h_(X-.1),0)/.17)*ss(.30,.80,n*.6+fine*.4); c=c*(1-.62*foot)[...,None]+np.array([.013,.026,.018],'f4')*(foot*moss)[...,None]
    top=np.exp(-(Hh-.2-Z).clip(0)/.22)*ss(.3,.7,n); c*=(1-.45*top)[...,None]
    out(name,c); f=a.mean(-1); grey(name+'_h',.5+(f-cv2.GaussianBlur(f,(0,0),16))*.12)
def h_(y): return np.interp(y,[-5,1.3,3.3,14.3,16.8,99],[0,0,.17,2.04,2.2525,2.2525])
wall('wl',11,1.); wall('wr',12,1.7)
# ---- the kerb: yellow and black, half a metre each, most of it driven off
w,h=int(19*S*.6),int(.36*S*.6); px=S*.6; X,Z=np.meshgrid((np.arange(w)+.5)/px,(np.arange(h)+.5)/px); k=(np.floor((X-.1)/.5)%2)[...,None]; paint=k*np.array([.020,.36,.56],'f4')+(1-k)*.022; n=noise(w,h,60,5,.65,21); m=ss(.34,.52,n+.12)[...,None]; b=tile(lin(6),19,.37,1.4,0,0,px)[:h,:w]*.17; out('kerb',(paint*(.55+.6*noise(w,h,26,4,.6,22))[...,None]*m+b*(1-m))*(1-.45*ss(.5,.9,noise(w,h,180,4,.5,23)))[...,None])
# ---- a brick house of four floors, 13 x 12.6 m
def brick(name,wd,hh,col,seed,px=80):
    w,h=int(wd*px),int(hh*px); X,Z=np.meshgrid((np.arange(w)+.5)/px,hh-(np.arange(h)+.5)/px); r=np.random.default_rng(seed); j=np.floor(Z/.075); u=(X/.21+.5*(j%2)); tone=r.random((400,400)).astype('f4')[(j%400).astype(int),(np.floor(u)%400).astype(int)]; mort=np.maximum(np.exp(-((u%1)*.21/.008)**2),np.exp(-((Z/.075-j)*.075/.008)**2)); c=np.array(col,'f4')*(.72+.56*tone)[...,None]*(1-.0*mort)[...,None]*(1-mort)[...,None]+np.array([.30,.31,.32],'f4')*mort[...,None]*.8; c*=(.75+.4*noise(w,h,240,5,.55,seed))[...,None]
    st=cv2.resize(r.random((1,int(wd*5))).astype('f4'),(w,1),interpolation=cv2.INTER_CUBIC); c*=(1-.38*ss(.55,.95,st)*np.exp(-(hh-Z)/3.))[...,None]
    for f in range(1,5): z=f*2.85+.05; m=np.exp(-((Z-z)/.09)**8)[...,None]; c=c*(1-m)+np.array([.40,.42,.43],'f4')*(.8+.3*noise(w,h,120,4,.6,seed+f))[...,None]*m
    out(name,c)
brick('brick',13,12.8,[.085,.12,.24],31); brick('ivory',12,12.8,[.33,.40,.46],32)
# ---- flats far away: 15 floors
def flats(name,n,fl,seed,num):
    px=16; w,h=int(n*8.4*px),int(fl*2.8*px+3.5*px); X,Z=np.meshgrid((np.arange(w)+.5)/px,(fl*2.8+3.5)-(np.arange(h)+.5)/px); r=np.random.default_rng(seed); c=np.ones((h,w,3),'f4')*np.array([.50,.53,.55],'f4')*(.9+.16*noise(w,h,200,4,.5,seed))[...,None]; band=(np.floor(X/8.4)%2)==0
    c[...]*=np.where((np.abs(X%8.4-8.4)<.0),.7,1)[...,None]
    for i in range(n):
        for f in range(fl):
            x0=i*8.4+.55; z0=f*2.8+.75
            for a,b,q0,q1 in((0,3.4,0,1.75),(4.1,5.6,.35,1.65),(6.1,7.4,.35,1.65)):
                y1=int((fl*2.8+3.5-(z0+q0))*px); y0=int((fl*2.8+3.5-(z0+q1))*px); xa,xb=int((x0+a)*px),int((x0+b)*px); lit=r.random()<.055; g=np.array([.12,.13,.13],'f4')*r.uniform(.6,1.5)
                c[y0:y1,xa:xb]=np.array([.25,.62,1.05],'f4')*r.uniform(.5,1.1) if lit else g; mid=(xa+xb)//2; c[y0:y1,mid:mid+2]=.42; c[y0:y0+2,xa:xb]=.45; c[y1-2:y1,xa:xb]=.40
    c[:int(3.0*px)]=np.array([.42,.44,.45],'f4')
    for i in range(0,n*2+1): x=int(i*4.2*px); c[:,max(0,x-3):x+3]*=.80
    out(name,c)
flats('flat1',6,17,41,'103'); flats('flat2',5,19,42,'104')
