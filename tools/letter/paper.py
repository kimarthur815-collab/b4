# her letter: a wet sheet, folded once. inside it is written full, outside there is a heart. the ink has run, and in the end nothing of it is left
# letter.png: left half inside, right half outside. red: the paper, green: the ink as it is now, blue: the same after more rain, alpha: how the paper bulges
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
R=np.random.default_rng(4); S=2; W,H=512,704; G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
FONT='x/fontsource-nanum-pen-script-5.3.1/package/files/nanum-pen-script-korean-400-normal.woff2'
from fontTools.ttLib import TTFont
f=TTFont(FONT); f.flavor=None; f.save('/tmp/pen.ttf')
def noise(w,h,s,o=4):
    a=np.zeros((h,w),np.float32); v=1.0; t=0
    for k in range(o): n=max(2,int(round(w/s*2**k))),max(2,int(round(h/s*2**k))); a+=v*cv2.resize(R.random((n[1],n[0])).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); t+=v; v*=.5
    return a/t
# ---------- what she wrote while she waited
LINES=['비가 와요.','늦는 거 알아요. 천천히 와도 돼요.','저는 여기 있을게요.','우산은 안 샀어요. 같이 쓰고 가요.','','아까 어떤 분이 불을 끄고 가셨어요.','조금 무서운데 그래도 있을게요.','오면 제일 먼저 저 봐 주세요.','','기다릴게요.']
def write():
    im=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(im); y=64*S; f=ImageFont.truetype('/tmp/pen.ttf',46*S)
    for i,l in enumerate(LINES):
        x=46*S+R.uniform(-3,5)*S; by=y
        for c in l:
            q=Image.new('L',(80*S,80*S),0); ImageDraw.Draw(q).text((14*S,8*S),c,font=f,fill=int(R.uniform(205,255))); q=q.rotate(R.uniform(-3.5,3.5),resample=Image.BICUBIC); w=f.getlength(c); im.paste(255,(int(x-14*S),int(by-8*S+R.uniform(-1.6,1.6)*S)),q); x+=w*R.uniform(.93,1.04)+(.6*S)
        y+=58*S if l else 26*S
    return np.asarray(im,np.float32)/255
def heart():
    im=np.zeros((H*S,W*S),np.float32); t=np.linspace(0,6.45,240); x=16*np.sin(t)**3; y=-(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t)); k=4.7*S; cx,cy=W*S*.50,H*S*.255; p=np.stack([cx+x*k+4*S*np.sin(t*2.3)+R.normal(0,.3*S,240).cumsum()*.10,cy+y*k+3*S*np.cos(t*1.7)],1)
    for a,b,w in zip(p[:-1],p[1:],3.6+1.5*np.sin(t*3+1)): cv2.line(im,tuple(np.int32(a*16)),tuple(np.int32(b*16)),.95,int(w*S),cv2.LINE_AA,4)
    q=p+np.array([2.5*S,-1.5*S])
    for a,b,w in zip(q[20:150],q[21:151],2.2+1.2*np.sin(t[20:150]*5)): cv2.line(im,tuple(np.int32(a*16)),tuple(np.int32(b*16)),.8,max(1,int(w*S)),cv2.LINE_AA,4)
    return im
def run(k,far,drip,wet):
    """ink under water: it runs down, spreads, and gathers at the edge of every drop"""
    h,w=k.shape; o=k.copy(); acc=k*0; p=1.0; dx=(noise(w,h,90*S,3)-.5)*26*S*far
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    for i in range(1,26): t=i/25; m=cv2.remap(k,xx-dx*t,yy-(far*46*S*t*(.25+1.5*wet)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); acc+=m*(1-t)**1.6
    acc/=6.2; b=G(k,2.2*S*(1+far))*wet*.9+G(k,.7*S)*(1-wet); o=np.maximum(b*(1-.55*far),np.clip(acc*1.15,0,1)*(.30+.75*wet)); 
    for i in range(int(drip)):
        x=int(R.uniform(.06,.94)*w); y0=int(R.uniform(.05,.7)*h); src=k[y0:y0+30*S,max(0,x-9*S):x+9*S].mean(); 
        if src<.05: continue
        L=int(R.uniform(50,210)*S); v=np.linspace(0,1,L); xs=x+np.cumsum(R.normal(0,.10*S,L)); q=np.zeros_like(k)
        for j in range(0,L-3,3): cv2.line(q,(int(xs[j]*16),(y0+j)*16),(int(xs[j+3]*16),(y0+j+3)*16),float(src*2.2*(1-v[j])**.7),max(1,int((2.4-1.1*v[j])*S)),cv2.LINE_AA,4)
        o=np.maximum(o,G(q,.8*S)*.75)
    return np.clip(o,0,1)
def blots(n,lo,hi):
    m=np.zeros((H*S,W*S),np.float32); e=m.copy()
    for i in range(n):
        r=R.uniform(lo,hi)*S; x,y=R.uniform(0,W*S),R.uniform(0,H*S); a=np.linspace(0,6.283,40); q=1+.06*np.sin(a*2+R.uniform(0,6))+.05*np.sin(a*3+R.uniform(0,6))+.03*np.sin(a*5+R.uniform(0,6)); P=np.int32(np.stack([x+r*q*np.cos(a),y+r*q*np.sin(a)*R.uniform(.85,1.15)],1)*16); t=np.zeros_like(m); cv2.fillPoly(t,[P],1,cv2.LINE_AA,4); m=np.maximum(m,t); u=np.zeros_like(m); cv2.polylines(u,[P],True,1,int(1.6*S),cv2.LINE_AA,4); e=np.maximum(e,u)
    return m,e
def side(ink,seed):
    big=noise(W*S,H*S,230*S,4); wet=np.clip((big-.47)*6,0,1); m,e=blots(22,4,38); m=G(m,2*S); wet=np.maximum(wet*.8,m*.9)
    a=run(ink,.42,9,wet); a=a*(1-.45*m)+G(e*G(ink,9*S),1.0*S)*1.6; b=run(ink,1.35,30,np.clip(wet+.45,0,1))*.72; b=G(b,1.6*S)
    yy=np.linspace(0,1,H*S)[:,None]; xx=np.linspace(0,1,W*S)[None]; fib=noise(W*S,H*S,5*S,2)
    # creases: one across the middle, the small ones of a sheet that was wet and dried and got wet again
    bump=noise(W*S,H*S,150*S,2)*1.0+noise(W*S,H*S,60*S,2)*.22+fib*.012; fold=np.exp(-((yy-.5)/.0045)**2); bump=bump+fold*.13
    X,Y=np.meshgrid(np.arange(W*S,dtype=np.float32),np.arange(H*S,dtype=np.float32))
    for i in range(15): x0,y0,an=R.uniform(0,W*S),R.uniform(0,H*S),R.uniform(0,np.pi); c,q=np.cos(an),np.sin(an); u=(X-x0)*c+(Y-y0)*q; v=-(X-x0)*q+(Y-y0)*c+3.2*S*np.sin(u/(47*S)+i)+1.2*S*np.sin(u/(13*S)); L=R.uniform(60,230)*S; k=np.clip(1-(np.abs(u)/L)**2,0,1); bump+=R.uniform(.03,.085)*k*np.exp(-np.abs(v)/(R.uniform(3,9)*S))*(1 if R.random()<.6 else -1)
    edge=np.minimum(np.minimum(xx,1-xx)*W/H*1.0,np.minimum(yy,1-yy)); paper=.86-.115*wet-.05*(noise(W*S,H*S,300*S,3)-.5)*2-.09*np.exp(-edge/.012)-.07*G(e,.9*S)-.10*fold+.035*(fib-.5)
    if seed==0: paper-=.055*np.clip(1-np.abs(((yy*H-64-52)/29)%1-.02)*29/.55,0,1)*(yy>.10)*(yy<.95) # faint lines to write on
    return paper,np.clip(a,0,1),np.clip(b,0,1),bump
def make():
    P=[side(write(),0),side(heart(),1)]; T=[np.hstack([p[i] for p in P]) for i in range(4)]; b=T[3]; b=(b-b.min())/(b.max()-b.min()); T[3]=b; o=np.stack([np.clip(t,0,1) for t in T],-1); return cv2.resize(o.astype(np.float32),(W*2,H),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    o=make(); im=np.uint8(o*255+.5); Image.fromarray(im,'RGBA').save('out/letter.png'); 
    # a look at it in flat light, now and after more rain
    def show(w):
        gx,gy=cv2.Sobel(o[...,3],cv2.CV_32F,1,0,ksize=5),cv2.Sobel(o[...,3],cv2.CV_32F,0,1,ksize=5); sh=np.clip(1-(gx*.030+gy*.055),.6,1.3)[...,None]; p=o[...,0:1]*np.float32([1.0,.975,.915]); ink=(o[...,1]*(1-w)+o[...,2]*w)*(1-.0*w); c=np.zeros_like(p); c[:,:W]=np.float32([.10,.12,.26]); c[:,W:]=np.float32([.42,.05,.10]); return np.clip((p*(1-ink[...,None]*.92)+c*ink[...,None]*.92)*sh,0,1)
    cv2.imwrite('out/show.jpg',np.uint8(np.vstack([show(0),show(1)])*255)[:,:,::-1],[1,90])
