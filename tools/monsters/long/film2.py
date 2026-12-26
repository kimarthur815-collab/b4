# film2.py a|b [frames] : the second piece. a: a child that has lost her way, and somebody very tall, of whom one only sees the shadow. b: they play
import asyncio,sys,os,json,cv2,numpy as np,time
from playwright.async_api import async_playwright
import shoot,own
src=open('/home/claude/film/tall/film3.py').read(); exec(src[src.index('# the frame of the wall'):src.index('async def take')]); W,H=1280,960
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
LAMP="const p=__W(o.lamp); g.car.lamp(p[0],p[1],p[2],o.pw,[1,1,1]); app.night.set(me.x,me.z,0,true);"; NONE="U.f.on=false; __g.on=false;"
N=dict(a=48,b=51); D=json.dumps
def when(part,i):
    t=i/16; k=i/(N[part]-1)
    if part=='a':
        # his steps, then he bends down and holds out a hand
        go=ss(.45,1.75,t); z=3.30-1.72*go; b=ss(1.75,2.70,t); him=dict(p=[4.45,0,z],to=[2.2,0,-1.2],ph=.2+go*2.9,spine=.92*b,knee=.12*b,see=[2.0,.8,-.55],right=[4.32,1.70-.78*b,z-.28-.07*b],k=.10+.90*b)
        s=np.sin(t*7.5)*.05*(1-ss(1.5,2.0,t)); up=ss(2.0,2.55,t); kid=dict(p=[1.0,0,-.62],to=[.0,0,-.95+.62*up],t=.4+t*.4,bow=.62*(1-up)+s,see=[.05,1.62,-.10],sk=.85*up)
        if not up: kid.pop('see')
        return dict(eye=[5.1-.22*k,.95,.50],at=[.2,1.16,.36],fov=41),[7.4,.62,1.5],6.0,4.1,f"__free({D(him)});",f"__kid({D(kid)});"
    # quick little steps, and stand still in the middle of one
    q=max(0,min(1,(t-.05)/2.12)); go=q+.055*np.sin(q*np.pi*2)*-1; d=1.1475*go; fr=ss(1.98,2.22,t); wob=fr*.05*np.sin((t-2.1)*9)*np.exp(-(t-2.1)*1.1) if t>2.1 else 0
    kid=dict(p=[3.95-d,0,.98-.40*d+wob*.5],to=[.6,0,.0+wob*3],clip='walk',t=.18+d*2.0,see=[.5,1.9,.0],sk=.7)
    if fr>0: kid['mix']=['run',.12,round(.92*fr,3)]
    him=dict(arms=1,T=min(t,2.3)*1.4,jaw=.10+(.05*np.sin(t*9) if t<2.25 else 0))
    return dict(eye=[5.75-.16*k,.64,2.70-.10*k],at=[1.5,1.04,-.02],fov=39),[9.0,1.15,-1.3],6.0,4.0,f"__him({D(him)});",f"__kid({D(kid)});"
async def main():
    global HAND
    part=sys.argv[1]; pics=eval(sys.argv[2]) if len(sys.argv)>2 else range(N[part]); OUT=f'/home/claude/film/out/long_{"ab"[part=="b"]}2/'; os.makedirs(OUT,exist_ok=True); V=[]; t0=time.time()
    async with async_playwright() as p:
        pg=await (own.page(p) if 'own' in sys.argv else shoot.page(p)); HAND=await pg.evaluate("()=>{ const A=window.__game.app.statues.A; const s=[Math.cos(A.yaw),0,Math.sin(A.yaw)], d=[A.dx,0,A.dz]; return Math.sign(d[2]*s[0]-d[0]*s[2]); }")
        async def take(js,cam,lamp,pw,ex,acc=4): return (await shoot.shot(pg,dict(js=js+LAMP,lamp=lamp,pw=pw,expo=ex,acc=acc,**cam)))[0]
        for i in pics:
            cam,lamp,pw,ex,him,kid=when(part,i); both=him+kid; hide="U.f.on=false;" if part=='a' else ''
            F=await take(both+hide,cam,lamp,pw,ex); G=await take(NONE,cam,lamp,pw,ex); F0=await take(both+hide,cam,lamp,0,4.5,2); G0=await take(NONE,cam,lamp,0,4.5,2); M=solid(np.maximum(matte(F,G),matte(F0,G0)),900); 
            Mh=None
            if part=='b': # his legs get trousers: what of him is below the hem becomes as dark as the cloth
                K=await take(him+"__g.on=false;",cam,lamp,pw,ex,2); K0=await take(him+"__g.on=false;",cam,lamp,0,4.5,2); Mh=solid(np.maximum(matte(K,G),matte(K0,G0)),900); KM=await take(kid+"U.f.on=false;",cam,lamp,pw,ex,2); KM0=await take(kid+"U.f.on=false;",cam,lamp,0,4.5,2); Mk=solid(np.maximum(matte(KM,G),matte(KM0,G0)),900)
            M=cv2.GaussianBlur(cv2.erode(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))),(0,0),.9)
            lc=dict(eye=lamp,at=[.0,1.75,.85] if part=='a' else [.0,1.35,.1],fov=84 if part=='a' else 40); S=0
            for p_,e_ in ((4,7),(0,7)): S=np.maximum(S,matte(await take(both,lc,lamp,p_,e_,2),await take(NONE,lc,lamp,p_,e_,2),.05,.12))
            b_=(S>.5).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(b_,connectivity=8); keep=np.zeros(n,bool); keep[1:]=st[1:,4]>900; S=S*cv2.dilate(keep[l].astype(np.uint8),np.ones((5,5),np.uint8))
            w,h=W//2,H//2; e,d=rays(cam,w,h); tw=np.where(d[...,0]<-1e-4,(0-e[0])/np.minimum(d[...,0],-1e-4),1e9); tf=np.where(d[...,1]<-1e-4,-e[1]/np.minimum(d[...,1],-1e-4),1e9); t=np.minimum(tw,tf); P=e+d*t[...,None]
            x,y=project(lc,P,W,H); sh=cv2.remap(cv2.GaussianBlur(S,(0,0),3.6 if part=='a' else 6),x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0); sh=cv2.resize(sh,(W,H),interpolation=cv2.INTER_CUBIC)
            g_=G.astype(np.float32)/255; dark=g_*(1-(.80 if part=='a' else np.where(cv2.resize((tf<tw).astype(np.float32),(W,H))[...,None]>.5,.24,.44))*np.clip(sh,0,1)[...,None]); a=F.astype(np.float32)/255*M[...,None]+dark*(1-M[...,None]); y=a[...,0]*.12+a[...,1]*.58+a[...,2]*.30
            if Mh is not None: hem=project(cam,np.array([[.6,1.40,.0]]),W,H)[1][0]; yy=np.mgrid[0:H,0:W][0]; m=np.clip(Mh-Mk,0,1)*np.clip((yy-hem)/26,0,1); m=cv2.GaussianBlur(m,(0,0),1.2); y=y*(1-m)+(y*.10+.030)*m
            cv2.imwrite(OUT+'%03d.png'%i,(np.clip(cv2.resize(y,(640,480),interpolation=cv2.INTER_AREA),0,1)*65535).astype(np.uint16)); V.append(cv2.resize((np.clip(y,0,1)*255).astype(np.uint8),(480,360),interpolation=cv2.INTER_AREA)); print(i,round(time.time()-t0),flush=True)
    if len(V)<=12:
        while len(V)%4: V.append(np.zeros_like(V[0]))
        cv2.imwrite(f'/home/claude/out/f2{part}.jpg',np.vstack([np.hstack(V[i:i+4]) for i in range(0,len(V),4)]),[1,90])
asyncio.run(main())
