# worn painted steel, drawn as a height field: from the heights come the normals, the shade in the gaps and the places where the paint has gone. everything in millimetres, y downwards
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc'
def font(w,px): return ImageFont.truetype(F%w,int(px),index=1)
class Panel:
    def __init__(s,w,h,k,seed=1):
        s.w,s.h,s.k=w,h,k; s.W,s.H=int(round(w*k)),int(round(h*k)); s.X,s.Y=np.meshgrid((np.arange(s.W)+.5)/k,(np.arange(s.H)+.5)/k); s.X=s.X.astype(np.float32); s.Y=s.Y.astype(np.float32); s.z=np.zeros((s.H,s.W),np.float32); s.r=np.random.default_rng(seed); s.c=np.zeros((s.H,s.W,3),np.float32); s.wear=np.ones((s.H,s.W),np.float32) # how far the paint can go here
        s.shine=np.zeros((s.H,s.W),np.float32)
    # distances: below zero inside
    def rr(s,cx,cy,w,h,r=0): qx=np.abs(s.X-cx)-w/2+r; qy=np.abs(s.Y-cy)-h/2+r; return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
    def ci(s,cx,cy,r): return np.hypot(s.X-cx,s.Y-cy)-r
    def ln(s,x0,y0,x1,y1): dx,dy=x1-x0,y1-y0; t=np.clip(((s.X-x0)*dx+(s.Y-y0)*dy)/(dx*dx+dy*dy+1e-9),0,1); return np.hypot(s.X-x0-dx*t,s.Y-y0-dy*t)
    def up(s,d,z,bev=1.2): t=np.clip(-d/bev,0,1); s.z+=z*np.sqrt(np.clip(1-(1-t)**2,0,1))
    def dome(s,d,z,rad): t=np.clip(1+d/rad,0,1); s.z+=z*np.sqrt(np.clip(1-t*t,0,1))*(d<0)
    def cut(s,d,w,z,soft=.7): s.z-=z*np.clip((w/2-np.abs(d))/soft+.5,0,1)
    def mask(s,d,soft=None): soft=soft or 1/s.k; return np.clip(.5-d/soft,0,1)
    def fill(s,d,col,wear=None):
        m=s.mask(d)[...,None]; s.c=s.c*(1-m)+np.asarray(col,np.float32)*m
        if wear is not None: s.wear=s.wear*(1-m[...,0])+wear*m[...,0]
    # noise with so many millimetres to a lump, 0..1
    def noise(s,size,oct=4,fall=.55,stretch=(1,1)):
        o=np.zeros((s.H,s.W),np.float32); a=1.; t=0.
        for _ in range(oct):
            n=(max(2,int(s.h/size/stretch[1])+3),max(2,int(s.w/size/stretch[0])+3)); g=s.r.random(n).astype(np.float32); o+=a*cv2.resize(g,(s.W,s.H),interpolation=cv2.INTER_CUBIC); t+=a; a*=fall; size/=2.1
            if size*s.k<1.2: break
        o/=t; lo,hi=np.percentile(o[::4,::4],[1,99]); return np.clip((o-lo)/(hi-lo+1e-6),0,1)
    def blur(s,a,mm): return cv2.GaussianBlur(a,(0,0),max(.4,mm*s.k))
    def text(s,t,cx,cy,mm,col,weight='Bold',anchor='mm',chip=.35,spacing=0,rot=0):
        im=Image.new('L',(s.W,s.H)); d=ImageDraw.Draw(im); f=font(weight,mm*s.k*1.12)
        if spacing: 
            ws=[d.textlength(c,font=f) for c in t]; tot=sum(ws)+spacing*s.k*(len(t)-1); x=cx*s.k-tot/2
            for c,w in zip(t,ws): d.text((x+w/2,cy*s.k),c,font=f,fill=255,anchor='mm'); x+=w+spacing*s.k
        else: d.multiline_text((cx*s.k,cy*s.k),t,font=f,fill=255,anchor=anchor,align='center',spacing=mm*s.k*.35)
        if rot: im=im.rotate(rot,center=(cx*s.k,cy*s.k),resample=Image.BICUBIC)
        m=np.asarray(im,np.float32)/255
        if chip>0: n=s.noise(9,4,.7)*.6+s.noise(1.6,2)*.4; m*=np.clip((n-chip*.55)*9+.5,0,1)*(1-.12*s.noise(20))
        s.c=s.c*(1-m[...,None])+np.asarray(col,np.float32)*m[...,None]; return m
    def ao(s):
        o=np.ones((s.H,s.W),np.float32)
        for mm,k in ((1.2,.55),(4,.42),(14,.30)): b=s.blur(s.z,mm); o*=1-np.clip((b-s.z)/mm*k*1.6,0,.8)
        return o
    def edges(s,mm=1.0): b=s.blur(s.z,mm); return np.clip((s.z-b)/mm*3.2,0,1)
    def normal(s,power=1.):
        z=s.blur(s.z,.35); gx=cv2.Sobel(z,cv2.CV_32F,1,0,ksize=3,scale=1/8)*s.k*power; gy=cv2.Sobel(z,cv2.CV_32F,0,1,ksize=3,scale=1/8)*s.k*power; n=np.dstack([-gx,gy,np.ones_like(gx)]); return n/np.linalg.norm(n,axis=2,keepdims=True)
    # paint comes off at the edges and in spots, the steel under it rusts, water has run down, dirt gathers at the bottom and in the gaps
    def age(s,wear=.5,rust=.5,dirt=.5,drip=(),scratch=40,steel=(.20,.19,.18),low=None):
        e=np.maximum(s.edges(.9),s.edges(3.4)*1.15); n=s.noise(34,6,.66); f=s.noise(5,3,.6); low=low if low is not None else np.clip((s.Y-s.h*.80)/(s.h*.20),0,1)
        chip=np.clip((e*1.15+(n-.70)*2.5*wear+low*.42*wear+(f-.5)*.42-.66+wear*.20)*7,0,1)*s.wear; core=np.clip((s.blur(chip,.5)-.35)*2.2,0,1)
        scr=np.zeros((s.H,s.W),np.uint8)
        for _ in range(scratch):
            x,y=s.r.random()*s.w,s.r.random()*s.h; a=s.r.normal(0,.35)+(np.pi/2 if s.r.random()<.25 else 0); l=s.r.gamma(2,14); p=[(int((x+np.cos(a)*l*t+s.r.normal(0,.3))*s.k),int((y+np.sin(a)*l*t+s.r.normal(0,.3))*s.k)) for t in np.linspace(0,1,5)]
            cv2.polylines(scr,[np.array(p)],False,int(90+s.r.random()*140),max(1,int(s.k*s.r.choice([.18,.3,.5]))),cv2.LINE_AA)
        scr=scr.astype(np.float32)/255*s.wear*np.clip(s.noise(30)*1.6-.2,0,1)
        # under the paint: grey ground coat first, then steel, then rust
        base=s.c; g=np.array([.30,.29,.27],np.float32); st=np.array(steel,np.float32); r1=np.array([.165,.062,.022],np.float32); r2=np.array([.065,.028,.014],np.float32); m2=s.noise(3,3)[...,None]; ru=(r1*(1-m2)+r2*m2)*(.75+.5*s.noise(1.2,2)[...,None]); rk=np.clip((s.noise(14,4)-.5+rust*.9+low*.35)*2.2,0,1)[...,None]
        under=st*(1-rk)+ru*rk; c=base*(1-chip[...,None])+g*chip[...,None]; c=c*(1-core[...,None])+under*core[...,None]; c=c*(1-scr[...,None]*.75)+(g*1.05)*scr[...,None]*.75
        # a brown halo around bare places, and what has run down from them
        src=np.clip(core*rk[...,0]*1.2,0,1); run=np.zeros_like(src); acc=np.zeros(s.W,np.float32); keep=np.exp(-1/(38*s.k)); jit=cv2.GaussianBlur(s.r.random((s.H//6+2,s.W)).astype(np.float32),(0,0),1.2); 
        for y in range(s.H): acc=np.maximum(acc*keep,src[y]*.9); run[y]=acc*np.clip((jit[y//6]-.42)*5,0,1)
        for (x,y,w,l,q) in drip:
            nx=s.noise(4,3,.6,(1,40)); d=np.clip(1-np.abs(s.X-x)/w*2,0,1)*np.clip((s.Y-y)/6,0,1)*np.exp(-np.maximum(0,s.Y-y)/l); run=np.maximum(run,q*d*np.clip(nx*1.9-.35,0,1))
        run=s.blur(run,.6); halo=s.blur(src,2.2)*.6; q=np.clip(run*.8+halo,0,.9)[...,None]*rust*1.35; q=np.clip(q,0,.85); c=c*(1-q)+c*np.array([.62,.40,.26],np.float32)*q*.55+ru*q*.45
        # dirt
        a=s.ao(); d=np.clip((1-a)*1.5+low*.55+(s.noise(70,4)-.62)*.9+(s.noise(9,3)-.7)*.35,0,1)*dirt; streak=s.noise(7,4,.6,(1,14)); d=np.clip(d+(streak-.66)*.9*dirt*np.clip(s.Y/s.h*1.6,0,1),0,.85)[...,None]; dc=np.array([.075,.066,.054],np.float32); c=c*(1-d)+(c*.25+dc*.75)*d
        # faded where the light falls, and never quite one colour
        c*=(.86+.28*s.noise(120,3)[...,None])*(.95+.10*s.noise(2,2)[...,None]); s.z-=core*.25+s.blur(scr,.2)*.12; s.c=np.clip(c*(.35+.65*a[...,None]),0,1); s.core=core; return s
    def out(s,scale,power=1.):
        W,H=int(round(s.w*scale)),int(round(s.h*scale)); c=cv2.resize(np.sqrt(np.clip(s.c,0,1)),(W,H),interpolation=cv2.INTER_AREA); n=cv2.resize(s.normal(power),(W,H),interpolation=cv2.INTER_AREA); n/=np.linalg.norm(n,axis=2,keepdims=True); return (c*255+.5).astype(np.uint8),n
