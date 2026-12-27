import sys; sys.path.insert(0,'/home/claude/art')
from look import *; from dev import *; from ink import *; from all import SC
P_=np.pi/180
def proj(n,x,y,z):
    W,H,k,cx,cy,yaw,pit=SC[n]; c,s=np.cos(pit*P_),np.sin(pit*P_); return ((x-cx)*k+W/2, H/2-((c*y-s*z)-cy)*k)
D=(.46,.52,.47)
TONE={'long':{0:D[0],1:D[1],2:D[2],10:1.0,11:1.04},'cover':{0:D[0],1:D[1],2:D[2],10:.9,20:1.0},'crawler':{0:D[0],1:D[1],2:D[2],10:1.0,11:1.05},'guard':{0:.44,1:.47,2:.50,5:.36,6:(.17,.5),7:(1.0,.4),8:(.75,.6),30:1.02,31:1.05,32:1.06},'woman':{0:D[0],1:D[1],2:D[2],10:1.0,12:(.150,.34),20:1.06},'boxer':{0:D[0],1:D[1],2:D[2],5:(.23,.25),6:(.22,.30),9:.85,10:.86,11:.92,15:(1.02,.35)}}
LIT={'guard':(.75,.35,.62)}
def after(n,rng,H,W):
    o=np.zeros((H,W),np.float32); p=lambda *a:proj(n,*a)
    if n=='long':
        x,y=p(-1.02,.10,-.1); dash(o,x-34,y-34,62,30,8,.31,.12,rng); dash(o,x-52,y-14,48,26,8,.27,.12,rng); x,y=p(-.10,1.62,.2); dash(o,x+26,y+30,-28,30,8,.30,.1,rng); dash(o,x+40,y+10,-20,26,8,.26,.1,rng)
    if n=='cover':
        x,y=392,290; dash(o,x+16,y-44,58,26,8,.33,.12,rng); dash(o,x+40,y-26,30,26,8,.29,.12,rng); dash(o,x-10,y-54,88,22,8,.26,.12,rng)
    if n=='crawler':
        x,y=p(1.42,.02,-.2)
        for k,r in enumerate((44,70,96)): arc(o,x-8,y+2,r,128,176,8,(.36,.30,.23)[k],.86,rng)
        x,y=p(.66,.62,-.5); dash(o,x-6,y+6,176,34,8,.26,.05,rng); dash(o,x-2,y+27,178,24,8,.22,.05,rng)
    if n=='woman':
        x,y=p(-.62,0,0)
        for k,(r,a0,a1) in enumerate(((58,196,352),(58,14,150),(96,204,330),(96,30,118),(140,212,300))): arc(o,x+2,y+6,r,a0,a1,5,(.42,.30,.30,.22,.20)[k],.27,rng)
        for dx,dy,l in ((-46,-104,12),(-41,-62,8),(47,-96,10),(18,-34,9),(-14,-22,7)): dash(o,x+dx,y+dy,90,l,5,.62,0,rng)
    if n=='boxer':
        x,y=p(.02,1.86,-.3)
        x+=112; y+=36
        for k in range(4): dash(o,x+k*17,y+rng.normal(0,1.5),84+rng.normal(0,3),40,7,.62,.03,rng)
        dash(o,x+25,y,28,84,7,.62,.03,rng)
        for k in range(2): dash(o,x+88+k*17,y+rng.normal(0,1.5),84+rng.normal(0,3),40,7,.62,.03,rng)
    return o
def beam(g,a,B,q,rng):
    # the light of the torch: it ends on him, and behind him it is dark
    n='guard'; h,w=g.shape; W,H,k,cx,cy,yaw,pit=SC[n]; x0,y0=[v*q for v in proj(n,-.225,1.19,.13)]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); d=np.maximum(xx-x0,1e-3); t=(yy-y0)/d; far=d/(k*q); cone=np.clip((.60-np.abs(t-.02))/(.030+.05/np.maximum(far,.05)),0,1); on=(xx>x0); L=cone*on*np.clip(1.15-.30*far,.0,1)*(.60-.25*np.clip(far/2.2,0,1))
    man=(np.floor(B[...,0])>=30)&(B[...,3]>0); sh=np.zeros((h,w),np.float32); src=man.astype(np.float32); K=64
    for i in range(1,K+1): # his shadow, away from the lens
        s=1+i*.011; M=np.float32([[s,0,x0*(1-s)],[0,s,y0*(1-s)]]); sh=np.maximum(sh,cv2.warpAffine(src,M,(w,h),flags=cv2.INTER_LINEAR))
    L=L*(1-cv2.GaussianBlur(sh,(0,0),1.6*q)); L=cv2.GaussianBlur(L,(0,0),.8*q); a2=np.maximum(a,np.clip(L*1.55,0,1)*(1-a)); g2=np.where(a>.5,g,L/np.maximum(np.clip(L*1.55,1e-3,1),1e-3)*np.clip(L*1.55,0,1)+0); g2=np.where(a>.5,g,np.where(L>1e-4,L*1.10/np.maximum(np.clip(L*1.55,0,1),1e-3),0)); return g2,a2
def figure(n,q=2.,seed=None):
    W,H=SC[n][:2]; rng=np.random.default_rng(sum(map(ord,n))+(seed or 0)); B=render(n,*SC[n],L=LIT.get(n,(.55,.75,.62)),q=q); T=TONE[n]; m=np.floor(B[...,0]); fr=B[...,0]-m; B2=B.copy(); B2[...,0]=m
    def ex(g,a,B_): g=g*(1-.80*fr); return (beam(g,a,B2,q,rng) if n=='guard' else (g,a))
    g,a=develop(B2,T,q,seed=11+sum(map(ord,n)),extra=ex); s=after(n,rng,H,W); al=np.clip(s*4.2,0,1)*.96
    if s.max()>0:
        nz=band(H,W,rng,.55,1.35); sv=np.clip(s*(1+.20*nz),0,1); vis=al*(1-a); g=np.where(vis>a*.02+1e-4,(g*a+sv/np.maximum(al,.02)*np.minimum(al,1)*vis)/np.maximum(a+vis,1e-3),g); a=np.clip(a+vis,0,1)
    return g,a
if __name__=='__main__':
    q=float(sys.argv[1]); N=sys.argv[2:] or list(SC); bg=tint(sheet(1600,900)); I=[]
    for n in N: g,a=figure(n,q); o=compose(bg,g,a,(380,66)); I.append(cv2.resize((np.clip(o,0,1)*255).astype(np.uint8),(800,450),interpolation=cv2.INTER_AREA))
    while len(I)%2: I.append(np.zeros_like(I[0]))
    cv2.imwrite('/tmp/fig.jpg',np.vstack([np.hstack(I[k:k+2]) for k in range(0,len(I),2)]),[1,92])
