# paint, wear and dirt that can go on for ever: every picture repeats without a seam
import numpy as np,cv2
from paint import fbm,noise,sm
from PIL import Image,ImageDraw,ImageFont
S=48.6; GX=8.1; rows=[(7.05+16.2*k,17.25+16.2*k) for k in range(-1,4)]
def per(f,xx,zz,L,m=5.): # cross-fade the last metres into the start
    wx=sm(L-m,L,xx); wz=sm(L-m,L,zz); return (f(xx,zz)*(1-wx)+f(xx-L,zz)*wx)*(1-wz)+(f(xx,zz-L)*(1-wx)+f(xx-L,zz-L)*wx)*wz
F3=lambda s,seed,o=4,g=.6,y=0.: (lambda x,z: fbm(np.stack([x*s,z*s,0*x+y],-1),seed,o,g))
def floor(N=3072):
    K=2; R=N*K/S; M=int(2*R); n=N*K+2*M; img=np.zeros((n,n),'u1'); px=lambda x,z:(int(round(x*R))+M,int(round(z*R))+M); w=.055
    def rect(x0,z0,x1,z1): cv2.rectangle(img,px(x0,z0),(px(x1,z1)[0]-1,px(x1,z1)[1]-1),255,-1)
    for a,b in rows:
        for i in range(-1,8):
            for q in range(4): x=i*GX+.30+2.5*q; rect(x-w,a,x+w,b)
        for z in(a,(a+b)/2,b): rect(-3,z-w,S+3,z+w)
    def arrow(x,z,d,L=3.1): p=np.array([(-.5*L,-.085),(.12*L,-.085),(.12*L,-.32),(.5*L,0),(.12*L,.32),(.12*L,.085),(-.5*L,.085)])*[d,1]; cv2.fillPoly(img,[np.array([px(x+a,z+b) for a,b in p],np.int32)],255)
    def word(t,x,z,d,h,st,wt=800):
        F=ImageFont.truetype('fonts/kr.ttf',400); F.set_variation_by_axes([wt]); bb=F.getbbox(t); im=Image.new('L',(bb[2]-bb[0]+8,bb[3]-bb[1]+8)); ImageDraw.Draw(im).text((4-bb[0],4-bb[1]),t,font=F,fill=255); a=np.array(im); a=cv2.resize(a,(int(a.shape[1]/a.shape[0]*h*R),int(h*st*R)),interpolation=cv2.INTER_AREA); a=np.rot90(a,-1 if d>0 else 1); y,xx=px(x,z)[1]-a.shape[0]//2,px(x,z)[0]-a.shape[1]//2; img[y:y+a.shape[0],xx:xx+a.shape[1]]=np.maximum(img[y:y+a.shape[0],xx:xx+a.shape[1]],a)
    for x in(6.6,30.5): arrow(x,4.05,1)
    for x in(12.4,40.2): arrow(x,20.25,-1)
    for x in(21.2,44.0): arrow(x,36.45,1)
    word('천천히',14.4,4.05,1,.62,2.5); word('출구',39.0,4.05,1,.62,2.5); word('천천히',30.2,20.25,-1,.62,2.5); word('B4',22.6,20.25,-1,.75,2.3,900); word('출구',10.6,36.45,-1,.62,2.5); word('B4',33.4,36.45,1,.75,2.3,900)
    img=(img>127).astype('u1'); D=.04*R; d=np.clip(cv2.distanceTransform(img,cv2.DIST_L2,5),0,D)-np.clip(cv2.distanceTransform(1-img,cv2.DIST_L2,5),0,D); sdf=cv2.resize((d/D*.5+.5)[M:-M,M:-M].astype('f4'),(N,N),interpolation=cv2.INTER_AREA); del img,d
    q=(np.arange(N)+.5)/N*S; xx,zz=np.meshgrid(q,q); zl=(zz-1.05)%16.2; lane=(zl<6.).astype('f4'); c1=np.abs(zl-3.); tr=np.exp(-((abs(c1-1.05))/.30)**2)*.8+np.exp(-(c1/.35)**2)*.35; bay=((xx-.30)%GX)%2.5-1.25; inb=1-lane; tb=np.exp(-((abs(bay)-.72)/.17)**2)*inb
    n1=per(F3(.55,3,5),xx,zz,S); n2=per(F3(3.1,9,5,.62),xx,zz,S); wear=np.clip((tr*lane*.42+tb*.30)+(n1-.5)*1.6+(n2-.5)*.9+.13,0,1); n3=per(F3(1.7,21,4,.55),xx,zz,S); wet=np.zeros_like(xx); rg=np.random.default_rng(5)
    for _ in range(13):
        x,z,a,b,t=rg.uniform(0,S),rg.uniform(0,S),rg.uniform(.6,2.1),rg.uniform(.4,1.2),rg.uniform(0,3)
        for ox in(-S,0,S):
            for oz in(-S,0,S):
                if not(-3<x+ox<S+3 and -3<z+oz<S+3): continue
                u=(xx-x-ox)*np.cos(t)+(zz-z-oz)*np.sin(t); v=-(xx-x-ox)*np.sin(t)+(zz-z-oz)*np.cos(t); wet=np.maximum(wet,sm(.05,.38,1-np.sqrt((u/a)**2+(v/b)**2)+(n3-.5)*1.9))
    n4=per(F3(2.3,5,4,.5),xx,zz,S); gloss=np.clip(.62-.34*wear+.22*(n4-.5)*2-.10*inb,.08,.80); gloss=gloss*(1-wet)+wet
    m=(np.dstack([sdf,wear,lane,gloss])*255).round().clip(0,255).astype('u1'); cv2.imwrite('t/mask.png',m[...,[2,1,0,3]]); print('mask',m.shape,flush=True)
    # dirt, half the size, repeating by drawing everything nine times
    n=1536; R2=n/S; g=np.ones((n,n),'f4'); r=np.random.default_rng(4)
    def stroke(P,wd,al,bl): 
        P=np.array(P); c=np.zeros((n,n),'u1')
        for ox in(-S,0,S):
            for oz in(-S,0,S): cv2.polylines(c,[((P+[ox,oz])*R2*16).astype(np.int32)],False,255,max(1,int(wd*R2)),cv2.LINE_AA,4)
        g[:]*=1-cv2.GaussianBlur(c.astype('f4')/255,(0,0),bl)*al
    for _ in range(70):
        k=r.integers(3); a,b=rows[1+k]; s=r.integers(2); ez,sg=((a,1),(b,-1))[s]; lz=0; x=r.integers(6)*GX+1.55+2.5*r.integers(3)+r.normal(0,.12); dr=r.choice([-1,1]); Rr=r.uniform(3.4,4.6); al=r.uniform(.05,.30)
        for t in(-.72,.72): h=np.linspace(0,np.pi/2,26); cx,cz=x+dr*Rr,ez; stroke([(x+t,ez+sg*3.6)]+[(cx-dr*(Rr-t*dr)*np.cos(q),cz-sg*(Rr-t*dr)*np.sin(q)*.92) for q in h],r.uniform(.13,.20),al*r.uniform(.6,1.1),1.3)
    for _ in range(12): z=r.integers(3)*16.2+4.05+r.uniform(-1.4,1.4); x=r.uniform(0,S); L=r.uniform(1.5,6); bend=r.normal(0,.5); [stroke([(x+L*k,z+t+bend*k*k) for k in np.linspace(0,1,14)],.17,r.uniform(.25,.55),1.1) for t in(-.72,.72)]
    q=(np.arange(n)+.5)/R2; xx,zz=np.meshgrid(q,q)
    for _ in range(230):
        k=r.integers(3); a,b=rows[1+k]; x=r.integers(6)*GX+1.55+2.5*r.integers(3)+r.normal(0,.28); z=((a+1.5) if r.random()<.5 else (b-1.5))+r.normal(0,.5); z%=S; x%=S; rr=r.uniform(.03,.20); i0,j0=int(x*R2),int(z*R2); k=int(rr*R2*3)+3; ys=slice(max(j0-k,0),min(j0+k,n)); xs=slice(max(i0-k,0),min(i0+k,n)); yy,xj=np.mgrid[ys,xs]; dd=np.hypot(xj-i0,yy-j0)/(rr*R2); nn=noise(np.stack([xj*.33,yy*.33,0*xj+k],-1),3); g[ys,xs]*=1-r.uniform(.25,.62)*sm(1.15,.55,dd+(nn-.5)*.9)
    a=per(F3(.23,1,5),xx,zz,S,8); b=per(F3(1.9,2,5,.62),xx,zz,S); g*=1+(a-.5)*.75+(b-.5)*.55; dx=np.maximum(np.abs((xx+GX/2)%GX-GX/2)-.30,0); dz=np.maximum(np.abs((zz+GX/2)%GX-GX/2)-.40,0); ed=np.hypot(dx,dz); g*=1-.42*np.exp(-ed/.16)*(.6+.8*b); s0=per(F3(.9,31,5),xx,zz,S); st=sm(.60,.70,s0); rim=np.exp(-((s0-.60)/.012)**2); g*=1-.16*st-.20*rim*(b>.45)
    wt=cv2.resize(wet.astype('f4'),(n,n),interpolation=cv2.INTER_AREA); g*=1-.42*wt; col=np.ones((n,n,3),'f4')*g[...,None]; dust=np.clip(np.exp(-ed/.5)*.5+(a-.42)*1.2,0,1)[...,None]; col*=1+dust*np.array([.10,.03,-.10]); j=np.ones((n,n),'f4')
    for i in range(3): j*=1-.6*np.exp(-((xx-(i*16.2+4.05))/.016)**2)
    for i in range(3): j*=1-.6*np.exp(-((zz-(i*16.2+12.15))/.016)**2)
    cv2.imwrite('t/dirt.png',(np.sqrt(np.clip(col*j[...,None]/2.,0,1))*255).round().astype('u1')[...,::-1]); print('dirt',flush=True)
def walls(V=8,H=4.05,Y=3.45,w=512,h=512):
    s=(np.arange(w)+.5)/w*H; y=(h-.5-np.arange(h))/h*Y; ss,yy=np.meshgrid(s,y); win=sm(0,.55,ss)*sm(0,.55,H-ss)
    def base(seed): # what every wall has: grime at the foot and under the slab
        P=np.stack([ss+seed*7.3,yy,0*ss+seed],-1); a=fbm(P*.45,41,4,.6); b=fbm(P*2.6,42,5,.62); g=1+(a-.5)*.42+(b-.5)*.40; g=g*(1-.50*np.exp(-yy/.10)*(.5+b))*(1-.20*sm(2.6,3.4,yy)*(.4+a)); sp=sm(.50,.72,fbm(P*np.array([5.,9.,5.]),43,4,.6))*np.exp(-yy/.5); return g*(1-.35*sp)
    edge=np.repeat(base(0)[:, :1],w,1)*0+np.interp(np.arange(h),np.arange(h),cv2.GaussianBlur(base(0).mean(1,keepdims=True).astype('f4'),(1,0),sigmaX=0,sigmaY=3)[:,0])[:,None]; r=np.random.default_rng(3)
    for k in range(V):
        g=base(k); col=np.ones((h,w,3)); 
        if k%2 or k==4: # a leak from the slab
            for _ in range(1+(k==5)):
                c,wd,l=r.uniform(1.,3.05),r.uniform(.3,.9),r.uniform(1.6,3.1); q=np.stack([ss*9.,yy*.55,0*ss+c+k],-1); st=fbm(q,7,4,.6); bl=fbm(np.stack([ss*2.2,yy*1.1,0*ss+c+k],-1),8,4,.6); e=np.exp(-((ss-c)/wd)**2*1.1)*np.clip(1-(Y-yy)/l,0,1)**.6; m=sm(.18,.62,e*(.35+1.3*st)); rr=sm(.52,.70,e*(.5+.95*bl)); g=g*(1-.55*m*win); col=col*(1+(m*win)[...,None]*np.array([.16,.02,-.26])); col=col*(1-(rr*win)[...,None]*np.array([.60,.62,.62]))
        scr=sm(.66,.74,fbm(np.stack([ss*1.1,yy*26.,0*ss+k],-1),44,3,.6))*np.exp(-((yy-.55)/.18)**2); g=g*(1-.45*scr*win); g=edge*(1-win)+g*win; cv2.imwrite(f't/g{k:02d}.png',(np.sqrt(np.clip(col*g[...,None]/2.,0,1))*255).round().astype('u1')[...,::-1])
    print('walls',flush=True)
def ceil(L=24.3,n=1024):
    q=(np.arange(n)+.5)/n*L; xx,zz=np.meshgrid(q,q); a=per(F3(.45,41,4),xx,zz,L,4); b=per(F3(2.6,42,5,.62),xx,zz,L,4); w=per(F3(.55,47,5,.62),xx,zz,L,4); m2=per(F3(3.4,48,4),xx,zz,L,4); g=1+(a-.5)*.42+(b-.5)*.40; st=sm(.60,.66,w); rim=np.exp(-((w-.60)/.010)**2); g=g*(1-.20*st-.34*rim*(b>.4)); g=g*(1-.34*sm(.63,.74,w)*sm(.52,.70,m2)); col=(1+(st*.6+rim)[...,None]*np.array([.10,.0,-.16]))*g[...,None]; cv2.imwrite('t/ceil2.png',(np.sqrt(np.clip(col/2.,0,1))*255).round().astype('u1')[...,::-1]); print('ceil',flush=True)
if __name__=='__main__': walls(); ceil(); floor()
