# the cards between the pictures: white letters on black, a thin line around, photographed a little unsharp
import glob,os,cv2,numpy as np
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont
SRC='/home/claude/film/src/fontsource-song-myung-5.3.2/package/files/'; HAVE={}
def face(ch):
    if ch in HAVE: return HAVE[ch]
    for f in sorted(glob.glob(SRC+'*.woff2')):
        t='/home/claude/film/font/'+os.path.basename(f)[:-6]+'.ttf'
        if not os.path.exists(t): q=TTFont(f); q.flavor=None; q.save(t)
        c=TTFont(t,lazy=True).getBestCmap()
        for u in c: HAVE.setdefault(chr(u),t)
        if ch in HAVE: return HAVE[ch]
    raise KeyError(ch)
def card(name,lines,size=62,gap=1.42,W=640,H=480,S=4,seed=1,line=True):
    rng=np.random.default_rng(seed); im=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(im); n=len(lines)
    for i,l in enumerate(lines):
        F=[ImageFont.truetype(face(c),size*S) if c!=' ' else None for c in l]; w=[f.getlength(c)*.985 if f else size*S*.30 for f,c in zip(F,l)]; x=(W*S-sum(w))/2; y=H*S/2+(i-(n-1)/2)*size*S*gap
        for f,c,a in zip(F,l,w):
            if f: t=Image.new('L',(size*S*2,size*S*2),0); ImageDraw.Draw(t).text((size*S,size*S),c,font=f,fill=255,anchor='mm'); t=t.rotate(rng.normal(0,.45),resample=Image.BICUBIC); im.paste(255,(int(x+a/2-size*S+rng.normal(0,.5*S)),int(y-size*S+rng.normal(0,.6*S))),t)
            x+=a
    # the line around: its corners are cut in
    m,r=34*S,15*S; L,T,R_,B=m,m,W*S-m,H*S-m; c=205
    for k,wd in((0,2.0),(6*S,1.0)) if line else ():
        l,t,q,b=L+k,T+k,R_-k,B-k; wd=int(wd*S); rr=r
        d.line([(l+rr,t),(q-rr,t)],fill=c,width=wd); d.line([(l+rr,b),(q-rr,b)],fill=c,width=wd); d.line([(l,t+rr),(l,b-rr)],fill=c,width=wd); d.line([(q,t+rr),(q,b-rr)],fill=c,width=wd)
        for cx,cy,a0 in((l,t,0),(q,t,90),(q,b,180),(l,b,270)): d.arc([cx-rr,cy-rr,cx+rr,cy+rr],a0,a0+90,fill=c,width=wd)
    a=np.asarray(im,np.float32)/255; a=cv2.GaussianBlur(a,(0,0),S*.62); a=np.clip((a-.18)/.62,0,1); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA); a=.055+a*.80; cv2.imwrite(f'/home/claude/film/out/card_{name}.png',(np.clip(a,0,1)*65535).astype(np.uint16)); return a
CARDS=dict(b_a=['이 건물을','지을 때'],b_b=['한 명이','안 나왔다'],b_c=['“나 여기','있어요”'],s_a=['결승전 날'],s_b=['“따님이','주차장에서…”'],g_a=['신인왕 결승 날'],g_b=['“딸이 태어난대!”'],g_c=['결승은','부전패'],l_a=['맞는 체급이','없다'],l_b=['또 부전승'],l_c=['그래도','기다렸다'])
if __name__=='__main__':
    for i,(k,v) in enumerate(CARDS.items()): card(k,v,seed=i+1)
    V=[(cv2.imread(f'/home/claude/film/out/card_{k}.png',-1)/256).astype(np.uint8) for k in CARDS]; cv2.imwrite('/home/claude/film/two.jpg',np.vstack([np.hstack(V[:3]),np.hstack(V[3:])]),[1,92])
