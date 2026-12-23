# the drawing on the first wall: what one has to know, in a few strokes of a wide brush
import numpy as np,cv2,json,base64,io,glob,sys
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont
S=3; W,H=1024,420; rng=np.random.default_rng(8)
def smooth(n,wave,amp): # a slow unrest along a line
    k=max(2,int(np.ceil(n/wave))+3); p=rng.normal(0,1,k); x=np.linspace(0,k-1.001,n); i=x.astype(int); f=x-i; f=f*f*(3-2*f); return (p[i]*(1-f)+p[np.minimum(i+1,k-1)]*f)*amp
def font():
    import os; out='/tmp/dokdo.ttf'
    if not os.path.exists(out):
        F=sorted(glob.glob('node_modules/@fontsource/dokdo/files/*400-normal.woff2')); print(len(F),'parts'); json.dump(F,open('/tmp/dokdo.json','w'))
    return F if not os.path.exists(out) else out
class Sheet:
    def __init__(s): s.a=np.zeros((H*S,W*S),'f4')
    def stroke(s,P,w=7.,dry=.5,end=.35):
        """P: points; w: width of the brush; dry: how much the hairs show; the paint gets thinner towards the end"""
        P=np.array(P,'f8')*S; d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; n=max(8,int(d[-1]/1.2)); t=np.linspace(0,d[-1],n); x,y=np.interp(t,d,P[:,0]),np.interp(t,d,P[:,1]); am=min(1.,d[-1]/(170*S)); x+=smooth(n,90,1.6*S*am); y+=smooth(n,90,1.6*S*am); dx,dy=np.gradient(x),np.gradient(y); l=np.hypot(dx,dy)+1e-6; nx,ny=-dy/l,dx/l; ww=w*S*(1+smooth(n,120,.10)); u=t/d[-1]; press=np.clip(u/.03,0,1)*.25+.75; press*=1-.30*np.clip((u-.86)/.14,0,1)**2; hairs=17
        for h in range(hairs):
            o=(h/(hairs-1)-.5); edge=1-(abs(o)*2)**6*.4; ink=rng.uniform(.72,1.)*edge; g=smooth(n,16,.30*dry)+smooth(n,60,.22*dry); load=ink*(1-end*np.clip((u-.35)/.65,0,1)*rng.uniform(.2,1.4)*dry)+g; load=np.clip(load,0,1); X=x+nx*o*ww*press; Y=y+ny*o*ww*press; r=ww.mean()/hairs*.95
            for i in range(0,n-1):
                if load[i]<.12: continue
                v=float(load[i]); p,q=(int(X[i]),int(Y[i])),(int(X[i+1]),int(Y[i+1])); cv2.line(s.tmp,p,q,v,max(1,int(round(r*1.5))))
            np.maximum(s.a,s.tmp,out=s.a); s.tmp[:]=0
    tmp=np.zeros((H*S,W*S),'f4')
    def arrow(s,x0,y0,x1,y1,h=11,w=6.):
        s.stroke([(x0,y0),(x1,y1)],w); a=np.arctan2(y1-y0,x1-x0); L=[(x1-h*np.cos(a+k),y1-h*np.sin(a+k)) for k in (.62,-.62)]; s.stroke([L[0],(x1,y1)],w,.35,.1); s.stroke([L[1],(x1,y1)],w,.35,.1)
    def round_(s,x,y,r,w=7.,turn=1.06,sq=1.):
        a0=rng.uniform(-2.4,-1.8); a=np.linspace(a0,a0+2*np.pi*turn,60); k=1+np.linspace(0,.05,60); s.stroke(np.c_[x+r*k*np.cos(a),y+r*sq*k*np.sin(a)],w)
    def box(s,x0,y0,x1,y1,r=12,w=6.):
        P=[]; 
        for cx,cy,a in ((x1-r,y0+r,-np.pi/2),(x1-r,y1-r,0),(x0+r,y1-r,np.pi/2),(x0+r,y0+r,np.pi)):
            for q in np.linspace(a,a+np.pi/2,7): P.append((cx+r*np.cos(q),cy+r*np.sin(q)))
        P=[(x0+r+(x1-x0)*.1,y0)]+P+[(x0+r+(x1-x0)*.16,y0+1.5)]; s.stroke(P,w,.45,.3)
    def dot(s,x,y,r):
        for q in np.linspace(r*.8,1,4): s.round_(x,y,q,max(3.,r*.5),1.1)
    def tri(s,x,y,r,w=6.,fill=True):
        P=[(x,y-r),(x+r*.95,y+r*.72),(x-r*.95,y+r*.72),(x+1,y-r)]; s.stroke(P,w,.4,.2)
        if fill:
            for k in np.linspace(.2,.92,7): s.stroke([(x-r*.95*k*.86,y-r+r*1.72*k-1),(x+r*.95*k*.86,y-r+r*1.72*k-1)],5.,.6,.5)
    def text(s,t,x,y,px,anchor='mm'):
        px=px*1.06
        im=Image.new('L',(W*S,H*S)); d=ImageDraw.Draw(im); F=[ImageFont.truetype(io.BytesIO(b),int(px*S)) for b in FONTS]; cw=[]
        for c in t:
            for f,cm in zip(F,CMAP):
                if ord(c) in cm: cw.append((c,f)); break
            else: cw.append((c,F[0]))
        wd=[f.getlength(c)*(.87 if c!=' ' else .72) for c,f in cw]; tot=sum(wd); X=x*S-(tot/2 if anchor[0]=='m' else 0)
        for (c,f),q in zip(cw,wd): d.text((X+rng.normal(0,.6*S),y*S+rng.normal(0,.9*S)),c,font=f,fill=255,anchor='lm'); X+=q
        m=cv2.dilate(np.array(im),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))).astype('f4')/255; m=cv2.GaussianBlur(m,(0,0),1.2); h,w=m.shape; gx,gy=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4')); n=lambda c,a: cv2.resize(rng.normal(0,a,(h//c+3,w//c+3)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC); m=cv2.remap(m,gx+n(40,1.1*S),gy+n(40,1.1*S),cv2.INTER_LINEAR); st=cv2.GaussianBlur(rng.random((h,w)).astype('f4'),(0,0),sigmaX=9,sigmaY=.9); st=(st-st.mean())/st.std(); m*=np.clip(.90+.13*st,.35,1); np.maximum(s.a,m,out=s.a)
    def torch(s,x,y,k=1.,w=5.):
        q=lambda P: [(x+a*k,y+b*k) for a,b in P]; s.stroke(q([(-15,-16),(15,-16),(9,-2),(9,25),(-9,25),(-9,-2),(-15,-16)]),w,.4,.2); s.stroke(q([(-14,-9),(13,-9)]),w*.8,.4,.2); s.stroke(q([(0,6),(0,12)]),w,.2,.1)
        for a in (-.55,0,.55): s.stroke(q([(np.sin(a)*24,-16-np.cos(a)*9),(np.sin(a)*34,-16-np.cos(a)*21)]),w*.8,.4,.3)
    def out(s): 
        a=cv2.resize(s.a,(W,H),interpolation=cv2.INTER_AREA); return np.clip(a*255,0,255).astype('u1')
FL=sorted(glob.glob('node_modules/@fontsource/dokdo/files/*400-normal.woff2')); FONTS=[];CMAP=[]
for f in FL:
    t=TTFont(f); b=io.BytesIO(); t.flavor=None; t.save(b); FONTS.append(b.getvalue()); CMAP.append(set(t.getBestCmap()))
def lamps(s,x,y,n=4,g=34):
    for k in range(n): s.dot(x+k*g,y+(k%2)*2,5.5)
    s.arrow(x+n*g-12,y,x+n*g+26,y,13,6)
def touch():
    s=Sheet(); s.box(38,24,476,226,22,7); s.round_(146,122,42,6.5); s.dot(146,122,11)
    for dx,dy in ((0,-1),(1,0),(0,1),(-1,0)): s.arrow(146+dx*56,122+dy*56,146+dx*82,122+dy*82,9,5.5)
    s.dot(356,122,11); s.arrow(334,122,276,122,13,6.5); s.arrow(378,122,436,122,13,6.5); s.text('걷기',150,266,52); s.text('둘러보기',356,266,52); s.text('멀리 밀면 뛰기',176,332,43)
    s.round_(606,82,46,6.5); s.tri(606,80,19); s.text('엘리베이터',616,164,46); lamps(s,690,78,5,40); s.text('초록 등을 따라가',830,140,44)
    s.round_(606,262,46,6.5); s.torch(606,266,.80); s.text('손전등',616,346,46); s.text('숨을 곳은',838,252,44); s.text('사물함, 차 밑',838,314,48); return s.out()
def pc():
    s=Sheet(); K=lambda x0,y0,x1,y1,t,px=34: (s.box(x0,y0,x1,y1,9,5.5),s.text(t,(x0+x1)/2,(y0+y1)/2+1,px))
    K(118,18,186,82,'W',44); K(40,90,108,154,'A',44); K(118,90,186,154,'S',44); K(196,90,264,154,'D',44); s.text('걷기',152,190,46); K(318,90,452,154,'Shift',42); s.text('뛰기',385,190,46)
    s.stroke([(560,60),(543,64),(533,82),(533,122),(540,143),(560,151),(580,143),(587,122),(587,82),(577,64),(560,60)],6,.4,.2); s.stroke([(534,98),(586,98)],5,.4,.2); s.stroke([(560,62),(560,96)],5,.4,.2); s.arrow(518,106,482,106,12,6); s.arrow(602,106,638,106,12,6); s.text('둘러보기',560,190,46); K(700,90,960,154,'Space',42); s.text('숨 참기',830,190,46)
    K(40,250,108,314,'E',44); s.text('엘리베이터, 숨기',236,284,46); s.tri(384,282,15,5); lamps(s,420,282,4,32); s.text('초록 등을 따라가',470,346,42); K(640,250,708,314,'F',44); s.torch(748,284,.72); s.text('손전등',838,284,46); s.text('숨을 곳은 사물함, 차 밑',812,366,42); return s.out()
A,B=touch(),pc(); cv2.imwrite('/home/claude/work/shots/how2.png',np.vstack([A,B])); e=lambda i: base64.b64encode(cv2.imencode('.webp',i,[cv2.IMWRITE_WEBP_QUALITY,88])[1].tobytes()).decode(); json.dump({'pc':e(B),'touch':e(A)},open('how.json','w'),separators=(',',':')); print(len(e(A)),len(e(B)))
