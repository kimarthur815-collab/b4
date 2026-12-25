# preview.py who out.mp4 : one film as it looks in the game, wear of the print and sound included, to send to somebody
import cv2,numpy as np,subprocess,sys
who,out=sys.argv[1],sys.argv[2]; W,H=800,600; rng=np.random.default_rng(5); c=cv2.VideoCapture(f'/home/claude/film/{who}.mp4'); n=256; A=rng.random((3,n,n)).sum(0)-1.5; k=np.array([[0,.22,0],[.22,.5,.22],[0,.22,0]]); V=cv2.filter2D(np.tile(A,(3,3)),-1,k)[n:2*n,n:2*n]; T=np.tile(V,(4,5)).astype(np.float32); al=np.where(T>0,np.minimum(T*30,255),np.minimum(-T*46,255))/255; to=np.where(T>0,255,0).astype(np.float32); M=np.zeros((H,W),np.uint8); cv2.rectangle(M,(33,8),(W-33,H-8),255,-1); cv2.rectangle(M,(9,32),(W-9,H-32),255,-1); [cv2.circle(M,p,24,255,-1) for p in((33,32),(W-33,32),(33,H-32),(W-33,H-32))]; M=(M/255.).astype(np.float32)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','16','-i','-','-i',f'/home/claude/film/{who}.mp3','-c:v','libx264','-preset','veryfast','-b:v','2800k','-maxrate','4200k','-bufsize','6000k','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE); cuts=[]
while True:
    ok,f=c.read()
    if not ok: break
    f=cv2.resize(f,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32); a,b=rng.integers(0,256,2); g=al[a:a+H,b:b+W]*M; f=f*(1-g[...,None])+to[a:a+H,b:b+W,None]*g[...,None]; f=f.clip(0,255).astype(np.uint8)
    if rng.random()<.14 and len(cuts)<4: cuts.append(dict(x=rng.uniform(.06,.94)*W,v=rng.uniform(-.7,.7),n=int(rng.integers(4,40)),a=rng.uniform(.10,.34),d=rng.random()<.3))
    cuts=[q for q in cuts if q['n']>0]; o=f.copy()
    for q in cuts: q['n']-=1; q['x']+=q['v']+rng.uniform(-.8,.8); x=int(np.clip(q['x'],10,W-11)); a=q['a']*rng.uniform(.45,1); y0=int(rng.uniform(0,H*.6)) if rng.random()<.4 else 8; col=np.array([4,6,8] if q['d'] else [228,247,255],np.float32); s=f[y0:H-8,x:x+1].astype(np.float32); f[y0:H-8,x:x+1]=(s*(1-a)+col*a).astype(np.uint8)
    if rng.random()<.6:
        for _ in range(int(rng.integers(1,4))): x,y,r=rng.uniform(12,W-12),rng.uniform(12,H-12),rng.uniform(.8,3.2); an=np.arange(7)/7*6.283; P=np.stack([x+np.cos(an)*r*rng.uniform(.5,1.4,7),y+np.sin(an)*r*rng.uniform(.5,1.2,7)],1); cv2.fillPoly(f,[(P*16).astype(np.int32)],(5,8,10) if rng.random()<.72 else (225,245,255),cv2.LINE_AA,4)
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
