# film1.py [a|b|ab] [frames] : the first piece. two people under one umbrella, from behind; and later only she. the street and she are out of the visual novel, he out of the game, the umbrella is umbrella.py
import cv2,numpy as np,sys,os,shutil
W,H=1280,960; OUT='/home/claude/film/out/'; N=dict(a=50,b=44); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
g8=lambda p:cv2.cvtColor(cv2.imread(p,1),cv2.COLOR_BGR2GRAY).astype(np.float32)/255
def disc(r): k=np.zeros((2*r+3,)*2,np.float32); cv2.circle(k,(r+1,r+1),r,1,-1,cv2.LINE_AA); return k/k.sum()
NV='/home/claude/b4/m/d/novel/'
def street(late):
    a=g8(NV+'bg.webp')[:,18:1458]; a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA); 
    if late: # hours later: the shops have closed, only the sign and a few windows are left
        right=ss(470,640,xx); rng=np.random.default_rng(5); q=(rng.random((H//34+1,W//34+1))>.90).astype(np.float32); keep=cv2.resize(q,(W,H),interpolation=cv2.INTER_NEAREST); wall=cv2.GaussianBlur(cv2.erode(a,np.ones((25,25),np.uint8)),(0,0),14); shut=np.minimum(a,wall*1.06+.02); a=a*(1-right*(1-keep*.75))+shut*right*(1-keep*.75); a=a*(1-.10*right)
    l=a**2.2; l=l+np.clip(l-.42,0,1)*2.2; b=cv2.filter2D(l,-1,disc(8)); b=.75*b+.25*cv2.GaussianBlur(b,(0,0),22); return np.clip(b,0,3)**(1/2.2)
def put(c,y,a): c*=(1-a); c+=y*a
def move(y,a,s,x,ty,rot=0,piv=(0,0)):
    """the picture y with its cover a: size s, the point piv of it comes to x,ty"""
    r=np.radians(rot); M=np.float32([[s*np.cos(r),-s*np.sin(r),0],[s*np.sin(r),s*np.cos(r),0]]); M[:,2]=np.float32([x,ty])-M[:,:2]@np.float32(piv); f=dict(flags=cv2.INTER_AREA if s<.6 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0); return cv2.warpAffine(y*a,M,(W,H),**f),cv2.warpAffine(a,M,(W,H),**f)
def over(c,q): c*=(1-q[1]); c+=q[0]
class Rain:
    def __init__(s,n,L,v,al,wd,seed,lean=.10): r=np.random.default_rng(seed); s.x=r.uniform(-80,W+160,n); s.y=r.uniform(0,H+300,n); s.L=L*r.uniform(.7,1.3,n); s.v=v*r.uniform(.85,1.15,n); s.a=al*r.uniform(.35,1,n); s.w=wd; s.lean=lean; s.r=r
    def at(s,i):
        o=np.zeros((H,W),np.float32); 
        for x,y,L,v,a in zip(s.x,s.y,s.L,s.v,s.a): Y=(y+v*i)%(H+300)-150; k=int((y+v*i)//(H+300)); X=(x+k*137.7)%(W+240)-80-s.lean*Y; cv2.line(o,(int(X*16),int(Y*16)),(int((X-s.lean*L)*16),int((Y+L)*16)),float(a),s.w,cv2.LINE_AA,4)
        return o
def edge(a,x0,x1): # where the upper outline of something is
    q=a>.5; t=np.where(q.any(0),q.argmax(0),-1); return [(x,t[x]) for x in range(max(0,int(x0)),min(W,int(x1))) if t[x]>4]
def splash(c,E,n,rng,k=1.):
    if not E: return
    o=np.zeros((H,W),np.float32)
    for _ in range(n):
        x,y=E[rng.integers(len(E))]; 
        for _ in range(rng.integers(1,4)): dx,dy=rng.normal(0,6),-abs(rng.normal(0,7)); cv2.circle(o,(int((x+dx)*16),int((y+dy)*16)),int(rng.uniform(8,19)),float(rng.uniform(.35,1)),-1,cv2.LINE_AA,4)
    c+=cv2.GaussianBlur(o,(0,0),.8)*.55*k*(1-np.clip(c,0,1)*.6)
def her():
    q=cv2.imread(NV+'b.webp',-1).astype(np.float32)/255; y=cv2.cvtColor(q[...,:3],cv2.COLOR_BGR2GRAY); return y,q[...,3]
def bent(y,a,k):
    """her head goes over to the right, softly: everything above the shoulders is pushed, the more the higher it is"""
    h,w=y.shape; Y,X=np.mgrid[0:h,0:w].astype(np.float32); d=(k*np.clip((520-Y)/520,0,1)**1.35).astype(np.float32); return cv2.remap(y,X-d,Y+abs(d)*.12,cv2.INTER_LINEAR),cv2.remap(a,X-d,Y+abs(d)*.12,cv2.INTER_LINEAR)
def run(part,pics):
    d=OUT+f'long_{part}1/'; os.makedirs(d,exist_ok=True); bg=street(part=='b'); Y,A=her(); rng=np.random.default_rng(11 if part=='a' else 12); V=[]; u=cv2.imread('/home/claude/film/tall/umb.png',-1).astype(np.float32)/65535; uy,ua=u[...,:3].mean(2),u[...,3]; uy=np.where(ua>1e-3,uy/np.maximum(ua,1e-3),0) if False else uy
    h=np.load('/home/claude/film/tall/him.npz') if part=='a' else None; far=Rain(520 if part=='a' else 760,34,118,.20 if part=='a' else .26,1,3); mid=Rain(170 if part=='a' else 300,70,190,.26 if part=='a' else .34,1,4); near=Rain(26 if part=='a' else 46,190,330,.17,3,5); drops=[(rng.integers(0,12),rng.integers(9,15)) for _ in range(6)]
    for i in pics:
        t=i/16; k=i/(N[part]-1); z=1+.030*k; M=np.float32([[z,0,(1-z)*W*.45],[0,z,(1-z)*H*.45]]); c=cv2.warpAffine(bg,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)*(.74 if part=='a' else .86)*(1+.02*np.sin(i*2.3)+rng.normal(0,.008)); c+=far.at(i)*.55
        z=1+.055*k; F=lambda x,y:((x-W*.47)*z+W*.47,(y-H*.62)*z+H*.62)
        if part=='a':
            le=ss(1.15,2.25,t); b=.6*np.sin(t*2.1); n=min(len(h['y'])-1,int(round(le*(len(h['y'])-1)))); hx,hy=F(826,392+113+4*le+b); over(c,move(h['y'][n],h['a'][n],float(h['s'])*z,hx,hy,0,tuple(h['piv'])))
            y,a=bent(Y,A,54*le); x,ty=F(520,398+b*.6); over(c,move(np.clip(y*.92,0,1),a,.600*z,x,ty,0,(512,0)))
            ux,ut=F(722-10*le,306+b*1.4+5*le); U=move(uy*.86,ua,1.37*z,ux,ut,-2.5-3.0*le+.35*np.sin(t*2.6),(482,366)); over(c,U); splash(c,edge(U[1],ux-430,ux+430),34,rng); splash(c,[(p+rng.normal(0,3),q+rng.uniform(0,90)) for p,q in edge(U[1],ux-330,ux+330)[::7]],12,rng,.5)
            # it runs off at the tips of the ribs
            r=np.radians(-2.5-3.0*le); 
            for (px,py),(o,T) in zip(((193,410),(278,500),(506,504),(720,430),(769,320)),drops):
                q=(i+o)%T; f=q/16; X=ux+1.37*z*((px-482)*np.cos(r)-(py-366)*np.sin(r)); Yy=ut+1.37*z*((px-482)*np.sin(r)+(py-366)*np.cos(r)); y0,y1=Yy+2470*f*f,Yy+2470*(f+.018)**2+5
                if y0<H: l=np.zeros((H,W),np.float32); cv2.line(l,(int(X*16),int(y0*16)),(int(X*16),int(min(H+40,y1)*16)),.9,2,cv2.LINE_AA,4); c+=l*.5
        else:
            b=.5*np.sin(t*1.9); y,a=bent(Y,A,-6+2*np.sin(t*1.1)); wet=y+.16*np.clip(y-.16,0,1)*(Y.shape[0]>0); x,ty=F(520,398+b); Q=move(np.clip(wet*.80,0,1),a,.600*z,x,ty,0,(512,0)); over(c,Q); splash(c,edge(Q[1],x-190,x+190),40,rng,.8)
        c+=mid.at(i)*.8; c+=cv2.GaussianBlur(near.at(i),(0,0),1.6)*.8; c=c*(1-.28*ss(.55,1.25,np.hypot((xx-W/2)/W*1.3,(yy-H/2)/H*1.3)))
        cv2.imwrite(d+'%03d.png'%i,(np.clip(cv2.resize(c,(640,480),interpolation=cv2.INTER_AREA),0,1)*65535).astype(np.uint16)); V.append(cv2.resize((np.clip(c,0,1)*255).astype(np.uint8),(640,480),interpolation=cv2.INTER_AREA))
    return V
if __name__=='__main__':
    V=[]
    for p in (sys.argv[1] if len(sys.argv)>1 else 'ab'): V+=run(p,eval(sys.argv[2]) if len(sys.argv)>2 else range(N[p]))
    if len(V)<=9:
        while len(V)%3: V.append(np.zeros_like(V[0]))
        cv2.imwrite('/home/claude/out/f1.jpg',np.vstack([np.hstack(V[i:i+3]) for i in range(0,len(V),3)]),[1,90])
