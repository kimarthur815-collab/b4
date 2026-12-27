# from the bare shapes to a print: soft greys, worn edges, coarse grain. and the dark sheet it lies on
import numpy as np,cv2
def band(h,w,rng,a=.62,b=1.5):
    n=rng.standard_normal((h,w)).astype(np.float32); g=cv2.GaussianBlur(n,(0,0),a)-cv2.GaussianBlur(n,(0,0),b); return g/g.std()
def fbm(h,w,rng,cells,oct=5,gain=.55):
    o=np.zeros((h,w),np.float32); a=1.
    for k in range(oct):
        c=cells*2**k; n=rng.standard_normal((int(h/w*c)+3,int(c)+3)).astype(np.float32); o+=a*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC); a*=gain
    return (o-o.mean())/o.std()
def shade(B,TONE,light=1.,amb=.20,fill=.22,rim=.30):
    m=B[...,0].astype(int); hit=(B[...,3]>0); nx,ny,nz=B[...,1],B[...,2],B[...,3]; ao=B[...,4]; dif=B[...,5]
    base=np.zeros(m.shape,np.float32); gl=np.zeros(m.shape,np.float32)
    for k,t in TONE.items():
        q=(m==k)&hit; base[q]=t[0] if isinstance(t,tuple) else t; gl[q]=t[1] if isinstance(t,tuple) else 0
    f=np.clip(-.55*nx+.35*ny+.55*nz,0,1); s=(amb+light*dif**.85*.95+fill*f)*(.30+.70*ao)+rim*(1-np.clip(nz,0,1))**2.6*ao**.5*(.6+.4*np.clip(ny+.4,0,1)); return base*s+gl*np.clip(nx*.5+nz*.86,0,1)**24, hit.astype(np.float32), m
def lines(B,hit,m,w):
    # where one thing ends before another: a thin worn light line on the nearer one, a dark gap beside it
    d=np.where(hit>0,B[...,6],99.).astype(np.float32); k=np.ones((3,3),np.uint8); far=cv2.dilate(np.minimum(d,40),k); step=(far-d)>.05; e=cv2.GaussianBlur(step.astype(np.float32),(0,0),w*.55); gap=(d-cv2.erode(d,np.ones((int(5*w)|1,)*2,np.uint8)))>.06; g=cv2.GaussianBlur((gap&(hit>0)).astype(np.float32),(0,0),w*1.3); return e,g
def develop(B,TONE,q,seed=1,amount=1.,edge=.34,extra=None,**kw):
    rng=np.random.default_rng(seed); g,a,m=shade(B,TONE,**kw); e,gap=lines(B,a,m,q); H,W=int(round(B.shape[0]/q)),int(round(B.shape[1]/q)); g=g*(1-.62*np.clip(gap*1.5,0,1))
    if extra is not None: g,a=extra(g,a,B)
    dn=lambda i:cv2.resize(i,(W,H),interpolation=cv2.INTER_AREA); al=dn(a); g=dn(g*a)/np.maximum(al,1e-3); e=dn(e*a)/np.maximum(al,1e-3)
    wear=fbm(H,W,rng,26,3)*.5+.55; g=g+edge*np.clip(e*2.2,0,1)*np.clip(wear,0,1)*(.25+.75*g)
    g=np.clip(g,0,1.5); g=np.where(g<.5,g,.5+(g-.5)*1.16); g=np.clip(g/(1+.10*g),0,1.02)
    n=band(H,W,rng,.50,1.15)*.86+band(H,W,rng,.9,2.0)*.26; amp=amount*(.026+.27*np.sqrt(np.clip(g,0,1))*np.clip(1.12-g,.16,1)); out=g+amp*n
    blot=fbm(H,W,rng,9,4); out*=1+.055*blot
    return np.clip(out,0,1),np.clip(al,0,1)
def scratches(h,w,rng,n,longest,thick=1.,curve=.12,bias=None):
    S=8; o=np.zeros((h,w),np.float32)
    for _ in range(n):
        x,y=rng.uniform(-.05,1.05)*w,rng.uniform(-.05,1.05)*h; a=rng.uniform(0,np.pi) if bias is None or rng.random()<.35 else rng.normal(bias,.28); l=longest*rng.uniform(.10,1)**1.8; c=rng.normal(0,curve)/max(l,1); P=[]; t=0; k=0
        while t<l: P.append([x,y]); x+=np.cos(a)*S; y+=np.sin(a)*S; a+=c*S+rng.normal(0,.004); t+=S
        if len(P)<2: continue
        P=np.array(P); v=rng.uniform(.18,1)**1.6; layer=np.zeros((h,w),np.uint8); cv2.polylines(layer,[np.round(P*16).astype(np.int32)],False,255,1,cv2.LINE_AA,4)
        f=cv2.resize(rng.random((1,max(2,int(l/40)+2))).astype(np.float32),(64,1)); o=np.maximum(o,layer.astype(np.float32)/255*v*(.55+.45*rng.random()))
    return cv2.GaussianBlur(o,(0,0),.42*thick)*1.25
def strokes(h,w,rng,mask,n,lo,hi,bias,spread,v):
    # thousands of short worn hairs where the sheet has been rubbed
    o=np.zeros((h,w),np.uint8); k=0
    while k<n:
        x,y=int(rng.uniform(0,w)),int(rng.uniform(0,h)); m=mask[min(h-1,y),min(w-1,x)]
        if rng.random()>m: k+=.25; continue
        a=rng.normal(bias,spread) if rng.random()<.72 else rng.uniform(0,np.pi); l=rng.uniform(lo,hi)*(.4+m); dx,dy=np.cos(a)*l/2,np.sin(a)*l/2; c=int(255*v*rng.uniform(.25,1)*(.35+.65*m)); t=np.zeros(0); cv2.line(o,(int((x-dx)*16),int((y-dy)*16)),(int((x+dx)*16),int((y+dy)*16)),max(c,int(o[y,x]*.6)),1,cv2.LINE_AA,4); k+=1
    return o.astype(np.float32)/255
def fbm2(h,w,rng,cx,cy,oct=5,gain=.55):
    o=np.zeros((h,w),np.float32); a=1.
    for q in range(oct): o+=a*cv2.resize(rng.standard_normal((int(cy*2**q)+3,int(cx*2**q)+3)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); a*=gain
    return (o-o.mean())/o.std()
def sheet(W,H,seed=7):
    rng=np.random.default_rng(seed); u=W/1600; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot((xx/W-.5)*1.15,(yy/H-.46)*1.0)
    big=fbm2(H,W,rng,3,2,4,.6); mid=fbm2(H,W,rng,17,5,5,.66); mott=fbm2(H,W,rng,190,96,4,.72); clump=fbm2(H,W,rng,64,26,4,.62); curl=1-np.abs(fbm2(H,W,rng,105,58,3,.55))*1.35; curl=np.clip(curl,0,1)**7; comb0=fbm2(H,W,rng,120,6,3,.6)
    worn=np.clip(mid*.36+big*.30-.17+1.05*(r-.36)+.10*comb0,0,1); worn=np.clip(worn*1.1,0,1)**1.2
    comb=fbm2(H,W,rng,330,15,3,.6); hatch=fbm2(H,W,rng,64,210,3,.6); dry=np.clip(mott*.40+clump*.30+comb*.34+hatch*.12+.02,0,1.3)**1.3
    g=.092+.020*np.clip(big,-1.6,2)+.011*np.clip(clump,-1.5,2)+worn*(.018+.205*dry+.15*curl*np.clip(clump*.5+.55,0,1))+.030*curl*np.clip(mid*.5+.2,0,1)
    g+=.34*scratches(H,W,rng,8,W*.40,u,.05)+.26*scratches(H,W,rng,70,W*.035,u,.7)+.20*scratches(H,W,rng,26,W*.10,u,.25,np.pi*.5)
    dust=np.zeros((H,W),np.float32)
    for _ in range(int(2100*u*u)):
        x,y=rng.uniform(0,W),rng.uniform(0,H); q=rng.random()**6; cv2.circle(dust,(int(x*16),int(y*16)),int((.30+1.0*q)*u*16),float(rng.uniform(.12,.50)*(.5+.5*min(1,worn[int(y),int(x)]*2.2))),-1,cv2.LINE_AA,4)
    g=np.maximum(g,dust*.8); g=g*(1-.42*np.clip(1-r/.36,0,1)); g+=.008*band(H,W,rng,.6,1.6)*(1+2.2*worn)
    return np.clip(g,0,1)
def tint(g): # night blue where it is dark, pale violet where it is light
    X=[0,.05,.10,.20,.34,.60,1.]; C=[(.030,.012,.008),(.050,.024,.016),(.085,.048,.034),(.170,.118,.106),(.300,.228,.222),(.560,.462,.458),(.97,.84,.85)]; return np.stack([np.interp(g,X,[c[i] for c in C]) for i in range(3)],-1).astype(np.float32)
def compose(bg,fig,al,at,alpha=1.):
    x,y=at; h,w=fig.shape; o=bg.copy(); R=o[y:y+h,x:x+w]; a=(al*alpha)[...,None]; c=np.stack([fig*1.0+.018,fig*.905+.012,fig*.915+.010],-1); o[y:y+h,x:x+w]=R*(1-a)+c*a; return o
