# puts the pictures, the cards and the sound together: what comes out looks like a print that has been shown a few hundred times
import cv2,numpy as np,subprocess,sys,os,glob
FPS=16; W,H=640,480; OUT='/home/claude/film/out/'
G=[('card','g_a',24),('flow_g1',1.06),('flow_g2',1.02,1,9),('card','g_b',22),('g2b',1.0),('flow_g3',1.0),('flow_g4',.95),('card','g_c',24),('g5',1.32)]
L=[('flow_l1',1.0),('card','l_a',23),('l2a',1.08),('l2b',1.08),('card','l_b',21),('l3a',.84),('l3b',1.22,2),('card','l_c',24),('l5',1.18)]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); u=(xx-W/2)/(W/2); v=(yy-H/2)/(H/2); R=np.sqrt(u*u*.92+v*v*.80)
VIG=1-.50*np.clip((R-.38)/.92,0,1)**1.9; EDGE=np.clip((R-.55)/.6,0,1)[...]
def gate():
    """the window of the projector: round corners, not quite sharp"""
    S=4; m=np.zeros((H*S,W*S),np.uint8); a,b,r=7*S,6*S,20*S; cv2.rectangle(m,(a+r,b),(W*S-a-r,H*S-b),255,-1); cv2.rectangle(m,(a,b+r),(W*S-a,H*S-b-r),255,-1); [cv2.circle(m,(x,y),r,255,-1,cv2.LINE_AA) for x in(a+r,W*S-a-r) for y in(b+r,H*S-b-r)]; m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255; return cv2.GaussianBlur(m,(0,0),1.1)
GATE=gate()
def look(y,k,g=1.,weave=(0,0),jump=0.,flick=1.,rng=None):
    """y: 0..1 as it is seen on a screen"""
    y=np.clip(y*g,0,1.25); lin=y**2.2; hl=np.clip(lin-.45,0,1); s=cv2.resize(hl,(W//4,H//4),interpolation=cv2.INTER_AREA); a=cv2.resize(cv2.GaussianBlur(s,(0,0),1.6),(W,H)); b=cv2.resize(cv2.GaussianBlur(s,(0,0),6.5),(W,H)); lin=lin+.30*a+.26*b
    y=np.clip(lin,0,None)**(1/2.2); y=cv2.GaussianBlur(y,(0,0),.62); far=cv2.GaussianBlur(y,(0,0),1.9); y=y*(1-EDGE*.75)+far*EDGE*.75
    # the curve of an old print: no real black, whites that have run together
    y=y*VIG*flick; y=1.06*(1-np.exp(-(np.clip(y,0,None)**1.22)*1.72))/(1-np.exp(-1.72)); y=.035+.945*np.clip(y,0,1.03)
    M=np.float32([[1,0,weave[0]],[0,1,weave[1]+jump]]); y=cv2.warpAffine(y,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=.02); 
    if abs(jump)>3: n=int(abs(jump)); # one sees the line between two pictures
    y=np.clip(y,0,1)*GATE; return y
TINT=np.array([.875,.965,1.0],np.float32) # b g r: a print that has gone a little brown
def mend(w,i,a):
    """the lamp shone back out of the closed door in two small spots"""
    shut=(w=='l2a' and (i<3 or i>=37)) or (w=='l2b' and i>=9)
    if not shut: return a
    a=a.copy(); r=a[120:262,262:352]; k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19)); o=cv2.GaussianBlur(cv2.morphologyEx(r,cv2.MORPH_OPEN,k),(0,0),3); m=((r-cv2.GaussianBlur(o,(0,0),2))>.045).astype(np.uint8); n,lab,st,ce=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((5,5),np.uint8)),connectivity=8)
    for q in range(1,n):
        x,y,ww,hh,ar=st[q]
        if ww<26 and hh<26 and 0<x and 0<y and x+ww<90 and y+hh<142: M=cv2.GaussianBlur((lab==q).astype(np.float32),(0,0),1.6); M=np.clip(M*1.8,0,1); r[:]=r*(1-M)+o*M
    if (w=='l2b' and i>=11) or i>=38: t=np.linspace(0,1,34)[:,None]; A,B=a[172:178,246:274].mean(0),a[212:218,246:274].mean(0); q=(A*(1-t)+B*t).astype(np.float32); k=np.clip(np.minimum(np.arange(34),33-np.arange(34))/4.,0,1)[:,None]*np.clip(np.minimum(np.arange(28),27-np.arange(28))/3.,0,1)[None]; a[178:212,246:274]=a[178:212,246:274]*(1-k)+q*k
    return a
def frames(P):
    for p in P:
        if p[0]=='card': f=OUT+f'card_{p[1]}.png'; a=cv2.imread(f,-1).astype(np.float32)/65535; yield from ((a,1.,i==0,p[1]) for i in range(p[2])); continue
        fs=sorted(glob.glob(OUT+p[0]+'/[0-9]*.png')); fs=fs[2:] if p[0]=='l2b' else fs[p[3]:] if len(p)>3 else fs; o_=2 if p[0]=='l2b' else 0
        for i,f in enumerate(fs):
            a=cv2.imread(f,-1).astype(np.float32)/65535; a=mend(p[0],i+o_,a if a.ndim==2 else a[...,0])
            for q in range(p[2] if len(p)>2 else 1): yield a,p[1],i==0 and q==0,p[0]
def build(name,P,crf=24,seed=1):
    rng=np.random.default_rng(seed); F=list(frames(P)); n=len(F); print(name,n,'pictures',round(n/FPS,2),'s'); 
    sm=lambda k,s: np.convolve(rng.normal(size=n+2*k),np.hanning(k*2+1)/np.hanning(k*2+1).sum(),'valid')*s*np.sqrt(k)
    wx,wy=sm(3,.75),sm(2,.62)+rng.normal(0,.22,n); fl=1+rng.normal(0,.022,n)+sm(6,.028); marks=[]; T=0
    x=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-profile:v','main','-level','3.0','-preset','veryslow','-tune','film','-crf',str(crf),'-g','48','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-movflags','+faststart',f'/home/claude/film/{name}.mp4'],stdin=subprocess.PIPE); K=[]
    for i,(a,g,first,nm) in enumerate(F):
        if first: marks.append((round(i/FPS,3),nm))
        j=rng.choice([-1,1])*rng.uniform(5,11) if first and i else 0.; f=fl[i]*(1.10 if first and i else 1.); 
        if i<5: f*=(.25,.62,1.25,.9,1.04)[i]
        if i>=n-3: f*=(.95,1.35,.5)[i-(n-3)]
        y=look(a,i,g,(wx[i],wy[i]),j,f); im=(y[...,None]*TINT*255+.5).clip(0,255).astype(np.uint8); x.stdin.write(im.tobytes()); K.append(im)
    x.stdin.close(); x.wait(); import json; f_='/home/claude/film/times.json'; T=json.load(open(f_)) if os.path.exists(f_) else {}; q=dict(m[::-1] for m in marks); T[name]=dict(sec=n/FPS,slow=q['g5']+2.30 if name=='guard' else q['l5']+1.50 if 'l5' in q else 0); json.dump(T,open(f_,'w')); print(marks,os.path.getsize(f'/home/claude/film/{name}.mp4')//1024,'KB'); return K,marks
if __name__=='__main__':
    who=sys.argv[1]; K,m=build(who,G if who=='guard' else L,seed=1 if who=='guard' else 2); st=int(sys.argv[2]) if len(sys.argv)>2 else 9; V=[cv2.resize(k,(400,300),interpolation=cv2.INTER_AREA) for k in K[4::st]]
    while len(V)%6: V.append(np.zeros_like(V[0]))
    cv2.imwrite('/home/claude/film/sheet.jpg',np.vstack([np.hstack(V[i:i+6]) for i in range(0,len(V),6)]),[1,88])
