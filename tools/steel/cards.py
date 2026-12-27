# what lies behind the windscreen of a parked car: a number one can call. four of them, 160 by 57 mm. none of these numbers exists (010-0...)
import sys; sys.path.insert(0,'/home/claude/work/things'); from paint import *
PK,PL='/home/claude/work/fonts/pen/pen_ko.ttf','/home/claude/work/fonts/pen/pen_la.ttf'; k=6.4
def pen(p,t,x,y,mm,col,rot=0,seed=0):
    im=Image.new('L',(p.W,p.H)); d=ImageDraw.Draw(im); X=x*p.k; fk,fl=ImageFont.truetype(PK,int(mm*p.k)),ImageFont.truetype(PL,int(mm*p.k)); w=[(c,fl if ord(c)<256 else fk) for c in t]; tot=sum(d.textlength(c,font=f) for c,f in w); X-=tot/2; r=np.random.default_rng(seed)
    for c,f in w: d.text((X,y*p.k+r.normal(0,.35)*p.k),c,font=f,fill=255,anchor='ls'); X+=d.textlength(c,font=f)
    if rot: im=im.rotate(rot,resample=Image.BICUBIC)
    m=np.asarray(im,np.float32)/255; m=cv2.dilate(m,np.ones((3,3),np.uint8)); m*=.80+.20*p.noise(4,3); p.c=p.c*(1-m[...,None])+np.asarray(col,np.float32)*m[...,None]
def worn(p,q=.35):
    n=np.clip((p.noise(26,4)-.45)*1.6,0,1)[...,None]*q; p.c=p.c*(1-n)+np.array((.20,.165,.10),np.float32)*n; e=np.minimum(np.minimum(p.X,p.w-p.X),np.minimum(p.Y,p.h-p.Y)); s=np.clip(1-e/5,0,1)[...,None]*.35; p.c=p.c*(1-s)+np.array((.12,.10,.07),np.float32)*s; return p
def roll():
    p=Panel(160,57,k,1); p.c[:]=(.012,.012,.013); p.fill(p.rr(80,28.5,154,51,4),(.022,.022,.024)); p.text('연 락 처',80,11.5,7.5,(.55,.55,.52),'Bold',chip=.05)
    for i,c in enumerate('01004820404'):
        x=15.5+i*12.0+(3.2 if i>2 else 0)+(3.2 if i>6 else 0); p.fill(p.rr(x,34,10.4,25,1.4),(.60,.60,.57)); p.text(c,x,34,19,(.010,.010,.012),'Black',chip=.04); p.fill(np.maximum(p.rr(x,34,10.4,25,1.4),np.abs(p.Y-34)-.35),(.20,.20,.19))
    return worn(p,.25)
def note():
    p=Panel(160,57,k,2); p.c[:]=(.66,.65,.59); pen(p,'잠시 주차중입니다',80,22,20,(.020,.030,.16),1.2,3); pen(p,'010-0317-2288',80,46,25,(.020,.030,.16),.8,4); return worn(p,.5)
def printed():
    p=Panel(160,57,k,3); p.c[:]=(.70,.69,.64); p.fill(p.rr(80,9,160,18,0),(.030,.090,.240)); p.text('주차 불편 시 연락 주세요',80,9.4,9.2,(.72,.71,.67),'Bold',chip=.04); p.text('010-0129-7754',80,37,17.5,(.018,.018,.020),'Black',chip=.05); return worn(p,.45)
def soon():
    p=Panel(160,57,k,4); p.c[:]=(.36,.245,.125); p.c*=(.88+.24*p.noise(1.2,2,.5,(24,1)))[...,None]; pen(p,'금방 옵니다',74,25,25,(.012,.012,.014),-1.6,5); pen(p,'010-0558-1031',82,48,24,(.012,.012,.014),-1.0,6); return worn(p,.55)
if __name__=='__main__':
    C=[q() for q in (roll,note,printed,soon)]; W,H=256,92; a=np.zeros((4*H,W,3),np.uint8)
    for i,q in enumerate(C): a[i*H:(i+1)*H]=(cv2.resize(np.sqrt(np.clip(q.c,0,1)),(W,H),interpolation=cv2.INTER_AREA)*255+.5).astype(np.uint8)
    n=np.zeros((4*H,W,3),np.float16); n[...,2]=1; np.savez_compressed('/home/claude/work/things/out/cab_card.npz',c=a,n=n); cv2.imwrite('/tmp/cards.png',cv2.cvtColor(a,cv2.COLOR_RGB2BGR))
