# the small plates of the floors: machine room, switchboard, shutter. signs.py -> m/d/prints5.json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,json,base64,io,cv2
S=4; W,H=528,64; im=Image.new('RGB',(W*S,H*S),(120,120,116)); d=ImageDraw.Draw(im)
F=lambda w,s: ImageFont.truetype(f'/home/claude/work/signs/k{w}.ttf',round(s*S))
def text(x,y,t,f,c,sp=0,anchor='mm'):
    if not sp: d.text((x*S,y*S),t,font=f,fill=c,anchor=anchor); return
    w=[d.textlength(ch,font=f) for ch in t]; tot=sum(w)+sp*S*(len(t)-1); X=x*S-tot/2
    for ch,q in zip(t,w): d.text((X,y*S),ch,font=f,fill=c,anchor='lm'); X+=q+sp*S
rect=lambda x,y,w,h,c:d.rectangle([x*S,y*S,(x+w)*S-1,(y+h)*S-1],fill=c)
# 0: machine room 200 x 60 at 4,2 (sheet 500,514)
x,y=4,2; rect(x-2,y-2,204,64,(226,225,216)); rect(x,y,200,60,(228,227,218)); rect(x,y,200,37,(28,66,58)); text(x+100,y+19.5,'기계실',F(900 if __import__('os').path.exists('/home/claude/work/signs/k900.ttf') else 700,27),(236,235,226),9); text(x+100,y+48.5,'관계자 외 출입금지',F(700,15.5),(176,30,24),1.2)
# 1: switchboard 96 x 60 at 208,2 (sheet 704,514)
x,y=208,2; rect(x-2,y-2,100,64,(222,168,22)); rect(x,y,96,60,(224,170,20)); P=[(x+24,y+7),(x+45,y+43),(x+3,y+43)]; d.polygon([(a*S,b*S) for a,b in P],fill=(20,20,18)); P2=[(x+24,y+12.5),(x+40.4,y+40.4),(x+7.6,y+40.4)]; d.polygon([(a*S,b*S) for a,b in P2],fill=(224,170,20)); Z=[(x+26.6,y+17),(x+18.4,y+29.6),(x+23.6,y+29.6),(x+20.8,y+38.6),(x+30.2,y+26),(x+24.8,y+26)]; d.polygon([(a*S,b*S) for a,b in Z],fill=(20,20,18)); text(x+71,y+18,'고압',F(700,18),(20,20,18)); text(x+71,y+37,'위험',F(700,18),(20,20,18)); rect(x,y+47,96,13,(20,20,18)); text(x+48,y+53.7,'배전반',F(700,9.5),(224,170,20),4)
# 2: shutter 216 x 60 at 308,2 (sheet 804,514)
x,y=308,2; rect(x-2,y-2,220,64,(222,221,212)); rect(x,y,216,60,(226,225,216)); rect(x,y,58,60,(176,34,24)); cx,cy,r=x+29,y+30,16
d.arc([(cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S],-150,120,fill=(236,234,226),width=round(4.6*S)); import math; a=math.radians(120); ax,ay=cx+r*math.cos(a),cy+r*math.sin(a); t=(-math.sin(a),math.cos(a)); n=(math.cos(a),math.sin(a)); d.polygon([((ax+n[0]*7.5)*S,(ay+n[1]*7.5)*S),((ax-n[0]*7.5)*S,(ay-n[1]*7.5)*S),((ax+t[0]*11)*S,(ay+t[1]*11)*S)],fill=(236,234,226)); text(x+137,y+21,'셔터 수동 손잡이',F(700,18.5),(24,24,22)); text(x+137,y+43,'돌리면 올라갑니다',F(700,14),(80,79,74))
im=im.resize((W,H),Image.LANCZOS); A=np.asarray(im).astype(np.float32)/255
# years down here: grime from above, scratches, rust at the corners
R=np.random.default_rng(5); n=lambda k,s: cv2.GaussianBlur(cv2.resize(R.random((max(2,H//k),max(2,W//k)),np.float32),(W,H),interpolation=cv2.INTER_CUBIC),(0,0),s); g=n(9,2.0)*.6+n(3,.8)*.4; A*=(1-.34*np.clip((g-.44)*3,0,1))[...,None]; A*=(1-.10*R.random((H,W,1)))
for (x0,y0,w,h) in ((4,2,200,60),(208,2,96,60),(308,2,216,60)):
    Y,X=np.mgrid[0:h,0:w]; e=np.minimum(np.minimum(X,w-1-X),np.minimum(Y,h-1-Y)); c=np.minimum.reduce([np.hypot(X-a,Y-b) for a in (5,w-6) for b in (5,h-6)]); B=A[y0:y0+h,x0:x0+w]; B*=(1-.35*np.exp(-e/1.6))[...,None]; B[:]=B*(1-np.exp(-(c/2.0)**2))[...,None]+np.array([.20,.19,.17])*np.exp(-(c/2.0)**2)[...,None]; ru=np.clip(1-c/11,0,1)*g[y0:y0+h,x0:x0+w]*1.1; B[:]=B*(1-ru[...,None])+np.array([.33,.17,.07])*ru[...,None]
    for _ in range(int(w/16)):
        a=(int(R.integers(0,w)),int(R.integers(0,h))); l=R.uniform(4,22); t=R.uniform(-.5,.5); m=np.zeros((h,w),np.float32); cv2.line(m,a,(int(a[0]+l*math.cos(t)),int(a[1]+l*math.sin(t))),float(R.uniform(.15,.45)),1,cv2.LINE_AA); B[:]=B*(1-m[...,None])+np.array([.62,.61,.57])*m[...,None]
im=Image.fromarray((np.clip(A,0,1)*255).astype(np.uint8)); b=io.BytesIO(); im.save(b,'WEBP',quality=90,method=6); json.dump({'signs':base64.b64encode(b.getvalue()).decode()},open('/home/claude/b4/m/d/prints5.json','w')); print(len(b.getvalue())); im.resize((W*3,H*3),Image.LANCZOS).save('/tmp/lay/signs.png')
