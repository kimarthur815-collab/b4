# what 25 years do to a basement: lines, wear, tyre marks, leaks, puddles
import numpy as np,cv2,pickle
from PIL import Image,ImageDraw,ImageFont
X,Z,GX=48.6,33.2,8.1; ZC=[3.9,12.7,20.5,29.3]
_h=lambda i,j,k,s: (np.sin(i*127.1+j*311.7+k*74.7+s*53.3)*43758.5453)%1.
def noise(P,s=0):
    i=np.floor(P); q=P-i; q=q*q*(3-2*q); i=i.astype('i8')%4096; o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): o=o+_h((i[...,0]+a)%4096,(i[...,1]+b)%4096,(i[...,2]+c)%4096,s)*(q[...,0] if a else 1-q[...,0])*(q[...,1] if b else 1-q[...,1])*(q[...,2] if c else 1-q[...,2])
    return o
def fbm(P,s=0,o=4,g=.5):
    r=0;a=1;t=0
    for k in range(o): r=r+a*noise(P*2.03**k+k*17.3,s+k); t+=a; a*=g
    return r/t
sm=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
PUD=[(12.9,9.2,1.5,.9,.3),(31.2,1.1,1.3,.6,0.),(46.6,24.6,1.0,2.3,.1),(20.4,24.2,.9,.55,.8),(3.9,28.9,.9,.6,.2),(38.0,13.4,.8,.5,1.2)]
LEAK=[('n',12.55,.9,2.9),('n',30.9,.5,2.6),('s',23.3,.7,3.0),('s',40.2,.45,2.2),('w',28.9,.6,2.8),('w',7.4,.35,1.9),('e',12.2,.8,3.0),('e',30.6,.5,2.4),('n',44.0,.3,1.7),('s',6.6,.35,2.0)]
def floor_masks(S=63.2):
    W_,H_=3072,2096; K=3; R=W_*K/X; img=np.zeros((H_*K,W_*K),'u1'); px=lambda x,z:(int(round(x*R)),int(round(z*R))); r=np.random.default_rng(11)
    def rect(x0,z0,x1,z1): cv2.rectangle(img,px(x0,z0),(px(x1,z1)[0]-1,px(x1,z1)[1]-1),255,-1)
    w=.055
    for (z0,z1) in ((0,5.1),(11.5,16.6),(16.6,21.7),(28.1,Z)):
        for i in range(6):
            for b in range(4): x=i*GX+.30+2.5*b; rect(x-w,z0,x+w,z1)
    for z in(5.1,11.5,16.6,21.7,28.1): rect(0,z-w,X,z+w)
    # no-parking strip in front of the lift
    m=np.zeros_like(img); 
    for t in np.arange(-12,14,.62): cv2.fillPoly(m,[np.array([px(.36,11.5+t),px(2.74,11.5+t+2.38),px(2.74,11.5+t+2.62),px(.36,11.5+t+.24)],np.int32)],255)
    a,b=px(.36,11.56),px(2.74,21.64); img[a[1]:b[1],a[0]:b[0]]=np.maximum(np.where((np.mgrid[a[1]:b[1],a[0]:b[0]][0]/R>15.0)&(np.mgrid[a[1]:b[1],a[0]:b[0]][0]/R<18.2),0,img[a[1]:b[1],a[0]:b[0]]),np.where((np.mgrid[a[1]:b[1],a[0]:b[0]][0]/R>15.0)&(np.mgrid[a[1]:b[1],a[0]:b[0]][0]/R<18.2),0,m[a[1]:b[1],a[0]:b[0]]))
    # crossing in both lanes, arrows, words
    for z0,z1 in((5.1,11.5),(21.7,28.1)):
        for q in np.arange(z0+.35,z1-.4,.92): rect(.5,q,2.6,q+.46)
    def arrow(x,z,d,L=3.1): p=np.array([(-.5*L,-.085),(.12*L,-.085),(.12*L,-.32),(.5*L,0),(.12*L,.32),(.12*L,.085),(-.5*L,.085)])*[d,1]; cv2.fillPoly(img,[np.array([px(x+a,z+b) for a,b in p],np.int32)],255)
    for x in(6.6,21.5,35.6): arrow(x,8.3,1)
    for x in(43.4,28.6,12.4): arrow(x,24.9,-1)
    def word(t,x,z,d,h,st,wt=800): # d=+1: read while driving east
        F=ImageFont.truetype('fonts/kr.ttf',400); F.set_variation_by_axes([wt]); bb=F.getbbox(t); im=Image.new('L',(bb[2]-bb[0]+8,bb[3]-bb[1]+8)); ImageDraw.Draw(im).text((4-bb[0],4-bb[1]),t,font=F,fill=255); a=np.array(im); a=cv2.resize(a,(int(a.shape[1]/a.shape[0]*h*R),int(h*st*R)),interpolation=cv2.INTER_AREA); a=np.rot90(a,-1 if d>0 else 1); y,xx=px(x,z)[1]-a.shape[0]//2,px(x,z)[0]-a.shape[1]//2; img[y:y+a.shape[0],xx:xx+a.shape[1]]=np.maximum(img[y:y+a.shape[0],xx:xx+a.shape[1]],a)
    word('천천히',14.4,8.3,1,.62,2.5); word('출구',39.4,8.3,1,.62,2.5); word('천천히',36.2,24.9,-1,.62,2.5); word('B4',19.6,24.9,-1,.75,2.3,900)
    img=(img>127).astype('u1'); D=.04*R; d=np.clip(cv2.distanceTransform(img,cv2.DIST_L2,5),0,D)-np.clip(cv2.distanceTransform(1-img,cv2.DIST_L2,5),0,D); sdf=cv2.resize((d/D*.5+.5).astype('f4'),(W_,H_),interpolation=cv2.INTER_AREA); del img,d,m
    xs=(np.arange(W_)+.5)/W_*X; zs=(np.arange(H_)+.5)/H_*Z; xx,zz=np.meshgrid(xs,zs); P=np.stack([xx,zz,0*xx],-1); lane=np.maximum(((zz>5.1)&(zz<11.5)),((zz>21.7)&(zz<28.1))).astype('f4'); lane=np.where((xx<2.8)&(zz>11.5)&(zz<21.7),1,lane)
    c1=np.minimum(abs(zz-8.3),abs(zz-24.9)); tr=np.exp(-((abs(c1-1.05)-.0)/.30)**2)*.8+np.exp(-(c1/.35)**2)*.35; bayx=((xx-.30)%GX)%2.5-1.25; inb=1-lane; tb=np.exp(-((abs(bayx)-.72)/.17)**2)*inb
    n1=fbm(P*.55,3,5,.6); n2=fbm(P*3.1,9,5,.62); wear=np.clip((tr*lane*.42+tb*.30)+(n1-.5)*1.5+(n2-.5)*.9+.12,0,1)
    n3=fbm(P*[1.7,1.7,1],21,4,.55); wet=np.zeros_like(xx)
    for x,z,a,b,t in PUD: u=(xx-x)*np.cos(t)+(zz-z)*np.sin(t); v=-(xx-x)*np.sin(t)+(zz-z)*np.cos(t); wet=np.maximum(wet,sm(.05,.38,1-np.sqrt((u/a)**2+(v/b)**2)+(n3-.5)*1.9))
    n4=fbm(P*2.3,5,4); gloss=np.clip(.62-.34*wear+.22*(n4-.5)*2-.10*inb,0.08,.80); gloss=gloss*(1-wet)+wet
    out=np.dstack([sdf,wear,lane,gloss]).astype('f4'); 
    # ---- dirt that multiplies the light map
    w2,h2=2430,1660; R2=w2/X; g=np.ones((h2,w2),'f4'); q=lambda x,z:(int(x*R2),int(z*R2)); r=np.random.default_rng(4)
    def stroke(pts,wd,al,blur=1.2): c=np.zeros((h2,w2),'u1'); cv2.polylines(c,[np.array([q(*p) for p in pts],np.int32)],False,255,max(1,int(wd*R2)),cv2.LINE_AA); c=cv2.GaussianBlur(c.astype('f4')/255,(0,0),blur); g[:]*=1-c*al
    for _ in range(64): # tyres turning into the bays
        row=r.integers(4); i=r.integers(6); b=r.integers(3); x=i*GX+.3+1.25+2.5*b+r.normal(0,.12); lz=8.3 if row<2 else 24.9; ez,sg=[(5.1,-1),(11.5,1),(21.7,-1),(28.1,1)][row]; dr=r.choice([-1,1]); Rr=r.uniform(3.4,4.6); al=r.uniform(.05,.30)
        for t in(-.72,.72):
            a=np.linspace(0,np.pi/2,26); cx,cz=x+dr*(Rr),ez-sg*0+sg*(-.0); pts=[(cx-dr*(Rr-t*dr)*np.cos(k),cz-sg*(Rr-t*dr)*np.sin(k)*.92) for k in a]; pts=[(x+t,ez+sg*3.6)]+pts; stroke(pts,r.uniform(.13,.20),al*r.uniform(.6,1.1),1.6)
    for _ in range(9): z=r.choice([8.3,24.9])+r.uniform(-1.4,1.4); x=r.uniform(4,40); L=r.uniform(1.5,6); bend=r.normal(0,.5); [stroke([(x+L*k,z+t+bend*k*k) for k in np.linspace(0,1,14)],.17,r.uniform(.25,.55),1.3) for t in(-.72,.72)]   # hard braking
    for i in range(6): # drips where engines stand
        for (z,s) in((3.6,1),(13.0,1),(20.2,-1),(29.7,-1)):
            for b in range(3):
                for _ in range(r.integers(1,7)): x_=i*GX+1.55+2.5*b+r.normal(0,.28); z_=z+r.normal(0,.5); c=np.zeros((h2,w2),'u1') if False else None; rr=r.uniform(.03,.20); a,b_=q(x_,z_); k=int(rr*R2*3)+3; ys=slice(max(b_-k,0),min(b_+k,h2)); xs_=slice(max(a-k,0),min(a+k,w2)); yy,xj=np.mgrid[ys,xs_]; dd=np.hypot(xj-a,yy-b_)/(rr*R2); nn=noise(np.stack([xj*.21,yy*.21,0*xj+i],-1),b); g[ys,xs_]*=1-r.uniform(.25,.62)*sm(1.15,.55,dd+(nn-.5)*.9)
    xs=(np.arange(w2)+.5)/R2; zs=(np.arange(h2)+.5)/R2; xx,zz=np.meshgrid(xs,zs); P=np.stack([xx,zz,0*xx],-1); a=fbm(P*.23,1,5,.6); b=fbm(P*1.9,2,5,.62); g*=1+(a-.5)*.75+(b-.5)*.55; ed=np.minimum(np.minimum(xx,X-xx),np.minimum(zz,Z-zz)); 
    for i in range(7):
        for z in ZC: dx=np.maximum(abs(xx-i*GX)-.30,0); dz=np.maximum(abs(zz-z)-.40,0); ed=np.minimum(ed,np.hypot(dx,dz))
    g*=1-.42*np.exp(-ed/.16)*(.6+.8*b)
    st=sm(.60,.70,fbm(P*.9,31,5,.6)); rim=np.exp(-((fbm(P*.9,31,5,.6)-.60)/.012)**2); g*=1-.16*st-.20*rim*(b>.45)
    wt=cv2.resize(wet.astype('f4'),(w2,h2),interpolation=cv2.INTER_AREA); g*=1-.42*wt; halo=cv2.GaussianBlur(wt,(0,0),14); g*=1-.22*np.clip(halo*1.4-wt,0,1)
    # something heavy was dragged from the lift towards the stairs
    for o in(-.16,.17): stroke([(2.2,17.2+o),(3.6,18.3+o),(4.4,20.2+o*.8),(4.3,22.4+o),(3.2,24.0+o*.7),(1.3,24.7+o*.5),(.15,24.72+o*.4)],.055,.33,1.6)
    col=np.ones((h2,w2,3),'f4')*g[...,None]; dust=np.clip(np.exp(-ed/.5)*.5+(a-.42)*1.2,0,1)[...,None]; col*=1+dust*np.array([.10,.03,-.10]); hz=((xx>.3)&(xx<2.8)&(zz>11.5)&(zz<21.7)|(xx>.45)&(xx<2.65)&((zz>5.1)&(zz<11.5)|(zz>21.7)&(zz<28.1)))[...,None]; col*=np.where(hz,np.array([1.12,.92,.42]),1.)
    j=np.ones((h2,w2),'f4'); 
    for i in range(1,6): xj=i*GX+4.05; j*=1-.75*np.exp(-((xx-xj)/.011)**2)
    for z in(8.3+3.2-6.4+.02,16.62,24.9): j*=1-.65*np.exp(-((zz-z)/.011)**2)
    return out,np.clip(col*j[...,None],.05,2.)
def leakmap(side,s,y,H=3.45):
    m=np.zeros(s.shape,'f4'); r=np.zeros(s.shape,'f4')
    for (d,c,w,l) in LEAK:
        if d!=side: continue
        q=np.stack([s*9.,y*.55,0*s+c],-1); st=fbm(q,7,4,.6); q2=np.stack([s*2.2,y*1.1,0*s+c],-1); bl=fbm(q2,8,4,.6); e=np.exp(-((s-c)/w)**2*1.1)*np.clip(1-(H-y)/l,0,1)**.6; k=sm(.18,.62,e*(.35+1.3*st)); m=np.maximum(m,k); r=np.maximum(r,sm(.52,.70,e*(.5+.95*bl)))
    return m,r
def macro(p,P):
    k=p['kind']; n=np.cross(p['u'],p['v']); a=fbm(P*.45,41,4,.6); b=fbm(P*2.6,42,5,.62); g=1+(a-.5)*.42+(b-.5)*.40; col=np.ones(P.shape,'f4'); y=P[...,1]
    if k in('wall','ramp','stair','col'):
        g=g*(1-.50*np.exp(-y/.10)*(.5+b))*(1-.20*sm(2.6,3.4,y)*(.4+a)); sp=sm(.50,.72,fbm(P*np.array([5.,9.,5.]),43,4,.6))*np.exp(-y/.5); g=g*(1-.35*sp)
    if k=='wall':
        side='n' if n[2]>.5 else 's' if n[2]<-.5 else 'w' if n[0]>.5 else 'e'; s=P[...,0] if side in 'ns' else P[...,2]; m,rr=leakmap(side,s,y); g=g*(1-.55*m); col=col*(1+m[...,None]*np.array([.16,.02,-.26])); col=col*(1-rr[...,None]*np.array([.60,.62,.62]))
        scr=sm(.66,.74,fbm(np.stack([s*1.1,y*26.,0*s],-1),44,3,.6))*np.exp(-((y-.55)/.18)**2); g=g*(1-.45*scr)
    if k=='col':
        t=P[...,0]+P[...,2]; q=np.stack([t*2.4,y*30.,P[...,0]*0+np.round(P[...,0])],-1); sc=sm(.64,.72,fbm(q,45,3,.6))*np.exp(-((y-.62)/.24)**2); g=g*(1-.62*sc); g=g*(1+.55*sm(.70,.76,fbm(q*[1,1.3,1],46,3,.6))*np.exp(-((y-.70)/.2)**2))
    if k in('slab','beam'):
        w=fbm(P*np.array([.55,.55,.55]),47,5,.62); st=sm(.60,.66,w); rim=np.exp(-((w-.60)/.010)**2); g=g*(1-.20*st-.34*rim*(b>.4)); mold=sm(.63,.74,w)*sm(.52,.70,fbm(P*3.4,48,4,.6)); g=g*(1-.34*mold); col=col*(1+(st*.6+rim)[...,None]*np.array([.10,.0,-.16]))
    if k=='hall': g=1+(a-.5)*.10+(b-.5)*.06
    return np.clip(col*g[...,None],.04,2.).astype('f4')
if __name__=='__main__':
    m,c=floor_masks(); np.save('m_floor.npy',(m*255).round().clip(0,255).astype('u1')); np.save('m_dirt.npy',c.astype('f2')); v=np.hstack([cv2.resize(m[...,0],(1000,683)),cv2.resize(m[...,1],(1000,683))]); v2=np.hstack([cv2.resize(m[...,3],(1000,683)),cv2.resize(c.mean(-1).astype('f4')*.6,(1000,683))]); cv2.imwrite('z1.jpg',(np.vstack([v,v2])*255).clip(0,255).astype('u1'))
