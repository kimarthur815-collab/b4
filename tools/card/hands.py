# three prints of hands in pale dust
import sys; sys.path.insert(0,'/home/claude/art')
from dev import *
def seg(X,Y,a,b,ra,rb):
    ax,ay=a; bx,by=b; dx,dy=bx-ax,by-ay; l=dx*dx+dy*dy; t=np.clip(((X-ax)*dx+(Y-ay)*dy)/max(l,1e-6),0,1); return np.hypot(X-ax-dx*t,Y-ay-dy*t)-(ra+(rb-ra)*t)
def egg(X,Y,c,rx,ry,ang):
    a=np.deg2rad(ang); x,y=X-c[0],Y-c[1]; u,v=x*np.cos(a)+y*np.sin(a),-x*np.sin(a)+y*np.cos(a); k=np.hypot(u/rx,v/ry); return (k-1)*min(rx,ry)
def sm(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def bump(X,Y,c,rx,ry,ang,pw=1.6):
    a=np.deg2rad(ang); x,y=X-c[0],Y-c[1]; u,v=x*np.cos(a)+y*np.sin(a),-x*np.sin(a)+y*np.cos(a); return np.clip(1-(np.hypot(u/rx,v/ry))**2,0,1)**(1/pw)
def hand(seed,q=2,W=300,H=420,turn=0,smear=0,mirror=False):
    # how hard every place was pressed. where it was not enough nothing is left on the wall
    rng=np.random.default_rng(seed); w,h=W*q,H*q; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); X=(xx/q-W/2); Y=(H*.605-yy/q); wob=2.2*fbm(h,w,rng,9,3); X=X+wob; Y=Y+2.2*fbm(h,w,rng,9,3); a=np.deg2rad(turn); X,Y=X*np.cos(a)+Y*np.sin(a),-X*np.sin(a)+Y*np.cos(a)
    if mirror: X=-X
    P=np.zeros_like(X); put=lambda c,rx,ry,an,v=1.,pw=1.6: np.maximum(P,v*bump(X,Y,c,rx,ry,an,pw),out=P)
    put((31,-40),24,56,-9,.98,2.4); put((20,-76),30,22,20,.86,2.2); put((-29,-50),25,42,24,1.,2.4); put((-12,-82),26,15,-10,.72,2.2); put((-30,8),24,19,-14,.96,2.4); put((0,17),23,18,-4,.98,2.4); put((28,12),24,20,12,.96,2.4); put((2,-18),40,40,0,.50,2.6)
    base=[(-37,33,112,-12.5,12.6),(-11,42,134,-3,13.0),(15,39,124,5.5,12.6),(38,24,94,17,10.8)]
    for i,(bx,by,l,an,r) in enumerate(base):
        an+=rng.normal(0,2.4); l*=rng.uniform(.96,1.05); b=np.deg2rad(90-an); u=(np.cos(b),np.sin(b)); at=lambda s:(bx+u[0]*l*s,by+u[1]*l*s)
        for c,hl,rr,v in ((.20,.165,.98,.90),(.50,.150,.94,.84),(.815,.170,1.02,1.)): put(at(c),r*rr,l*hl,-an,v*rng.uniform(.86,1.04),2.6)
    b=np.deg2rad(137+rng.normal(0,3)); u=(np.cos(b),np.sin(b)); at=lambda s:(-42+u[0]*s,-26+u[1]*s); put(at(22),14.2,23,137-90,.90,2.6); put(at(63),14.6,23,137-90,1.,2.6)
    grit=fbm(h,w,rng,26,5,.66); fine=fbm(h,w,rng,150,3,.75); flow=np.sin(.55*(Y*.9+.004*X*X+5*fbm(h,w,rng,4,2)))
    # two creases across, one round the ball of the thumb
    cr=np.exp(-((Y-(-2+.16*X-.0016*X*X))/2.3)**2)*(np.abs(X)<54)*.55+np.exp(-((Y-(-24-.10*X-.002*X*X))/2.2)**2)*((X>-46)&(X<50))*.45+np.exp(-((np.hypot(X+44,Y+52)-47)/2.4)**2)*(Y<2)*.6
    m=np.clip((P-.30+.150*grit+.10*fine+.05*flow-.30*cr*(P>0))*2.7,0,1); m*=np.clip(.62+.55*P+.12*grit,0,1); m*=np.clip((cv2.GaussianBlur(P,(0,0),2.2*q)-.05)*7,0,1)
    if smear:
        o=m.copy(); comb=np.clip(.35+.55*fbm2(h,w,rng,150,3,3,.6),0,1)
        for k in range(1,60): o=np.maximum(o,np.roll(m,int(k*smear*q),0)*(1-k/60)**1.5*.75*comb)
        m=o
    m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA); n=band(H,W,rng,.5,1.15); g=np.clip(.90+.13*n,0,1); return g,np.clip(m*(1+.26*n)-.02,0,1)
if __name__=='__main__':
    I=[hand(3,turn=-8),hand(8,turn=9,mirror=True,smear=1.15),hand(21,turn=-5,smear=.55)]; g=np.hstack([i[0] for i in I]); a=np.hstack([i[1] for i in I]); from PIL import Image
    c=np.stack([g*.915+.010,g*.905+.012,g*1.0+.018,a],-1); Image.fromarray((np.clip(c,0,1)*255+.5).astype(np.uint8),'RGBA').save(sys.argv[1]); bg=np.full((420,900,3),(.034,.022,.018),np.float32); o=bg*(1-a[...,None])+np.stack([g,g*.905,g*.915],-1)*a[...,None]; cv2.imwrite('/tmp/hands.png',(o*255).astype(np.uint8))
