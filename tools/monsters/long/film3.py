# film3.py [frames] : the third piece up to the moment when it goes dark. taken in the game itself; the shadow he throws in the light that comes is put on the wall and the floor afterwards
import asyncio,sys,os,cv2,numpy as np,time
from playwright.async_api import async_playwright
import shoot
OUT='/home/claude/film/out/tall_c/'; os.makedirs(OUT,exist_ok=True); W,H=1280,960
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
A,B,C=36,17,13 # he stands there and says it; the light; his face
def when(i):
    """camera, light, how he stands"""
    if i<A+B:
        k=i/(A+B); t=i/16; cam=dict(eye=[4.10-.30*k,.92,1.25-.10*k],at=[.2,2.10,.15],fov=20.5)
        g=ss(A-13,A+B-2,i); lamp=[7.4-3.1*g,.72,5.3-3.1*g]; pw=.0 if i<A-13 else .20+6.6*g**2.0
        head=ss(A+4,A+B-1,i); him=dict(arms=1-.12*head,head=head,turn=.12*head,spin=2.75-.4*head,T=t*1.5,jaw=.10+.16*head,side=1)
        return cam,lamp,pw,him,3.4+1.6*g
    j=i-A-B; k=j/max(1,C-1); s=np.sin
    q=ss(-3,4,j); return dict(eye=[1.78-.10*k,1.84,.78],at=[.56,2.265,.245],fov=28.2-1.6*k),[3.4-.9*k,.80,1.75-.5*k],8+4*k,dict(arms=.75-.2*q,head=1,turn=.26+.12*q,spin=1.9-.4*q,T=4+j*.05,jaw=.34+.26*q+.02*s(j*2.1),side=1,tilt=.05+.015*s(j*1.7),eye=[1.78-.10*k,1.80,.78]),5.0+.8*k
LAMP="const W=q=>[A.cx+A.dx*q[0]+Math.cos(A.yaw)*q[2],q[1],A.cz+A.dz*q[0]+Math.sin(A.yaw)*q[2]]; const p=W(o.lamp); g.car.lamp(p[0],p[1],p[2],o.pw,[1,1,1]); if(window.__g) __g.on=false; app.night.set(me.x,me.z,0,true);"
# the frame of the wall: x away from it, y up, z to the side
def basis(cam):
    e,a=np.array(cam['eye'],float),np.array(cam['at'],float); f=a-e; f/=np.linalg.norm(f); r=np.cross(f,[0,1.,0]); r/=np.linalg.norm(r); return e,f,r,np.cross(r,f)
HAND=None
def rays(cam,w,h):
    e,f,r,u=basis(cam); T=np.tan(np.radians(cam['fov'])/2); x,y=np.meshgrid((np.arange(w)+.5)/w*2-1,1-(np.arange(h)+.5)/h*2); d=f[None,None]+(x*T*w/h)[...,None]*r*HAND+(y*T)[...,None]*u; return e,d
def project(cam,P,w,h):
    e,f,r,u=basis(cam); T=np.tan(np.radians(cam['fov'])/2); q=P-e; z=q@f; return ((q@r)*HAND/(z*T*w/h)+1)*w/2-.5,(1-(q@u)/(z*T))*h/2-.5
def solid(m,small):
    # what lies far from him is not him, and small holes in him are none
    b=(m>.5).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(b,connectivity=8)
    if n>1: big=1+np.argmax(st[1:,4]); keep=np.zeros(n,bool); keep[big]=True; box=st[big]; keep|=(st[:,4]>.02*st[big,4])&(np.arange(n)>0)&(st[:,0]+st[:,2]>box[0]-8)&(st[:,0]<box[0]+box[2]+8); K=cv2.dilate(keep[l].astype(np.uint8),np.ones((5,5),np.uint8)); m=m*K
    n,l,st,_=cv2.connectedComponentsWithStats((m<=.5).astype(np.uint8),connectivity=4)
    for i in range(1,n):
        if st[i,4]<small and st[i,0]>0 and st[i,1]>0 and st[i,0]+st[i,2]<m.shape[1] and st[i,1]+st[i,3]<m.shape[0]: m[cv2.dilate((l==i).astype(np.uint8),np.ones((3,3),np.uint8))>0]=1
    return m
def matte(a,b,lo=.030,hi=.085):
    d=np.abs(cv2.GaussianBlur(a,(0,0),.7).astype(np.float32)-cv2.GaussianBlur(b,(0,0),.7).astype(np.float32)).max(2)/255; m=np.clip((d-lo)/(hi-lo),0,1); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))); return cv2.GaussianBlur(m,(0,0),.8)
async def take(pg,cam,lamp,pw,him,ex,on=True,acc=4):
    import json
    js=("__him("+json.dumps(him)+");" if on else "U.f.on=false;")+LAMP; a,r=await shoot.shot(pg,dict(js=js,lamp=lamp,pw=pw,expo=ex,acc=acc,**cam)); return a
async def main():
    global HAND
    pics=eval(sys.argv[1]) if len(sys.argv)>1 else range(A+B+C); V=[]; t0=time.time()
    async with async_playwright() as p:
        pg=await shoot.page(p)
        # which way is right? the wall's own side vector against the camera's
        HAND=await pg.evaluate("()=>{ const A=window.__game.app.statues.A; const s=[Math.cos(A.yaw),0,Math.sin(A.yaw)], d=[A.dx,0,A.dz]; return Math.sign(d[2]*s[0]-d[0]*s[2]); }"); print('hand',HAND)
        for i in pics:
            cam,lamp,pw,him,ex=when(i); F=await take(pg,cam,lamp,pw,him,ex); 
            if pw>.3:
                G=await take(pg,cam,lamp,pw,him,ex,False); lc=dict(eye=lamp,at=[.3,1.45,.05],fov=min(70,2*np.degrees(np.arctan(1.75/np.hypot(lamp[0],lamp[2])))))
                q=dict(him); 
                E=[cam['eye'][0],cam['eye'][1],cam['eye'][2]]; q=dict(him); q.setdefault('eye',E); S=0
                for l_,p_,e_ in (([2.5,1.2,.8],6,8),([2.5,1.2,.8],0,7)): S=np.maximum(S,matte(await take(pg,lc,l_,p_,q,e_,True,2),await take(pg,lc,l_,p_,q,e_,False,2),.05,.12))
                S=solid(S,900); F0=await take(pg,cam,lamp,0,him,4.5,True,2); G0=await take(pg,cam,lamp,0,him,4.5,False,2)
                M=solid(np.maximum(matte(F,G),matte(F0,G0)),7000 if i>=A+B else 260); M=cv2.GaussianBlur(cv2.erode(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))),(0,0),.9); w,h=W//2,H//2; e,d=rays(cam,w,h); tw=np.where(d[...,0]<-1e-4,(0-e[0])/np.minimum(d[...,0],-1e-4),1e9); tf=np.where(d[...,1]<-1e-4,-e[1]/np.minimum(d[...,1],-1e-4),1e9); t=np.minimum(tw,tf); P=e+d*t[...,None]
                x,y=project(lc,P,W,H); sh=cv2.remap(cv2.GaussianBlur(S,(0,0),3.5),x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0); sh=cv2.resize(sh,(W,H),interpolation=cv2.INTER_CUBIC)
                lit=ss(.3,3,pw); g_=G.astype(np.float32)/255; dark=g_*(1-.86*lit*np.clip(sh,0,1)[...,None]); a=F.astype(np.float32)/255; a=a*M[...,None]+np.where(True,dark,g_)*(1-M[...,None])
            else: a=F.astype(np.float32)/255
            y=a[...,0]*.12+a[...,1]*.58+a[...,2]*.30; cv2.imwrite(OUT+'%03d.png'%i,(np.clip(cv2.resize(y,(640,480),interpolation=cv2.INTER_AREA),0,1)*65535).astype(np.uint16)); V.append(cv2.resize((np.clip(y,0,1)*255).astype(np.uint8),(480,360),interpolation=cv2.INTER_AREA)); print(i,round(time.time()-t0),flush=True)
    while len(V)%4: V.append(np.zeros_like(V[0]))
    cv2.imwrite('/home/claude/out/f3.jpg',np.vstack([np.hstack(V[i:i+4]) for i in range(0,len(V),4)]),[1,90])
asyncio.run(main())
