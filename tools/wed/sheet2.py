# the picture for flowers, ribbons, runner and cones, and the lace of the veil
import numpy as np,cv2; from PIL import Image; from props import PATCH; rng=np.random.default_rng(5); R=1024; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); lin=lambda c:np.where(np.asarray(c)<=.04045,np.asarray(c)/12.92,((np.asarray(c)+.055)/1.055)**2.4)
col=np.ones((R,R,3),np.float32)*.7; ao=np.ones((R,R),np.float32); ro=np.full((R,R),.7,np.float32); sk=np.zeros((R,R),np.float32); nor=np.zeros((R,R,2),np.float32)
def noise(h,w,f,seed=0): r=np.random.default_rng(seed); n=r.random((max(2,int(f*h/w)+2),int(f)+2)).astype(np.float32); return cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)
def cell(k,m=6): x0,y0,x1,y1=[int(round(v*R)) for v in PATCH[k]]; x0-=m*(x0>m);y0-=m*(y0>m);x1+=m;y1+=m; x1=min(x1,R);y1=min(y1,R); X0,Y0,X1,Y1=[v*R for v in PATCH[k]]; v,u=np.mgrid[y0:y1,x0:x1].astype(np.float32); return (slice(y0,y1),slice(x0,x1)),np.clip((u+.5-X0)/(X1-X0),0,1),np.clip((v+.5-Y0)/(Y1-Y0),0,1)
s,u,v=cell('petal'); w=np.abs(u-.5)*2; vein=.5+.5*np.sin((u-.5)*70/(.35+v)+3*noise(*u.shape,6,1)); a=np.array([.955,.94,.905]); b=np.array([.93,.86,.80]); t=ss(.0,.55,v)[...,None]; col[s]=(b*(1-t)+a*t)*(1-.025*vein*ss(.1,.6,v))[...,None]*(1-.05*ss(.94,1,v))[...,None]; ao[s]=.30+.70*ss(.05,.75,v); ro[s]=.58; sk[s]=.55
s,u,v=cell('leaf'); w=np.abs(u-.5)*2; side=np.abs(np.sin((v*9-w*1.6)*np.pi)); c=np.array([.24,.36,.17])*(1+.35*(noise(*u.shape,9,2)-.5))[...,None]*(1-.22*(1-ss(0,.12,side)))[...,None]; c=c+(np.array([.34,.43,.25])-c)*(1-ss(.0,.05,w))[...,None]; col[s]=c; ao[s]=.45+.55*ss(0,.5,v); ro[s]=.62; sk[s]=.35; nor[s]=np.stack([.18*np.sign(u-.5)*(1-ss(.0,.25,w)),.10*np.cos((v*9-w*1.6)*np.pi)],-1)
s,u,v=cell('satin'); col[s]=np.array([.93,.92,.89])*(1-.05*ss(.93,1,np.abs(u-.5)*2))[...,None]; ro[s]=.34+.06*noise(*u.shape,14,3); ao[s]=.96; nor[s]=np.stack([.05*np.sin(u*40+4*noise(*u.shape,5,4)),0*u],-1)
s,u,v=cell('stem'); col[s]=np.array([.20,.28,.13])*(1+.4*(noise(*u.shape,24,5)-.5))[...,None]; ro[s]=.5; ao[s]=.7
s,u,v=cell('runner'); weave=.5+.25*np.sin(u*900)+.25*np.sin(v*1300); n=noise(*u.shape,7,6); col[s]=np.array([.86,.85,.825])*(1-.04*n-.02*weave)[...,None]*(1-.10*(1-ss(.0,.02,np.abs(np.abs(u-.5)*2-.93))))[...,None]; ro[s]=.88; ao[s]=1; g=cv2.GaussianBlur(noise(*u.shape,9,7),(0,0),4); gy,gx=np.gradient(g); nor[s]=np.clip(np.stack([gx,gy],-1)*9,-.3,.3)
s,u,v=cell('gold'); col[s]=np.array([.82,.81,.78]); ro[s]=.40; ao[s]=1
s,u,v=cell('bulb'); col[s]=1; ao[s]=1; ro[s]=.5
s,u,v=cell('cone'); band=((v>.36)&(v<.60)); c=np.where(band[...,None],[.90,.90,.88],[.86,.25,.07]); g=noise(*u.shape,8,8)*noise(*u.shape,30,9); c=c*(1-.35*ss(.25,.7,g)*(.5+v))[...,None]; c=np.where((u>.96)[...,None]&(v>.96)[...,None],[.10,.10,.10],c); c=np.where((v<.03)[...,None],[.5,.14,.05],c); col[s]=c; ro[s]=np.where(band,.40,.55); ao[s]=1
A=np.dstack([np.sqrt(lin(col)),ao]); B=np.dstack([nor*.5+.5,ro,sk]); f=lambda I:cv2.resize((np.clip(I,0,1)*255+.5).astype(np.uint8),(2048,2048),interpolation=cv2.INTER_CUBIC); 
for n_,I in (('c',A),('n',B)): Image.fromarray((np.clip(I,0,1)*255+.5).astype(np.uint8),'RGBA').save(f't2{n_}.webp',quality=86,alpha_quality=85,method=4,exact=True)
# ---------- lace: a strip that goes on and on. 0 above: net only; 1 below: the edge. S: drawn four times as large
S=4; W,H=512*S,256*S; I=np.zeros((H,W),np.uint8)
def at(p): return tuple(int(round(q*S*8)) for q in p)
def shape(pts,v): 
    for dx in (-512,0,512): cv2.fillPoly(I,[np.array([[int((x+dx)*S*8),int(y*S*8)] for x,y in pts],np.int32)],v,cv2.LINE_AA,3)
def line(pts,v,w):
    for dx in (-512,0,512): cv2.polylines(I,[np.array([[int((x+dx)*S*8),int(y*S*8)] for x,y in pts],np.int32)],False,v,max(1,int(w*S)),cv2.LINE_AA,3)
def petal_(c,a,l,w,v=235):
    t=np.linspace(0,1,18); s=np.sin(np.pi*t**.8)*w/2*(1+.10*np.sin(t*20)); e=np.array([np.cos(a),np.sin(a)]); n=np.array([-e[1],e[0]]); P=np.concatenate([np.array(c)+e*(t[:,None]*l)+n*s[:,None],(np.array(c)+e*(t[:,None]*l)-n*s[:,None])[::-1]]); shape(P,v); q=np.concatenate([P,P[:1]]); line(q,255,2.2)
    for k in (-.5,0,.5): line([np.array(c)+e*l*.25+n*w*.10*k,np.array(c)+e*l*.86+n*w*.55*k],min(255,int(v*1.35)),1.1)
def flower(c,r,k=6,g=0):
    for q,(rr,m) in enumerate(((1,k),(.62,k-1),(.34,4))):
        for i in range(m): a=g+(i+.5*q)*2*np.pi/m; petal_((c[0]+np.cos(a)*r*.06,c[1]+np.sin(a)*r*.06),a,r*rr,r*rr*.98,[112,150,205][q])
    for i in range(7): a=i*.9; cv2.circle(I,at((c[0]+np.cos(a)*r*.07,c[1]+np.sin(a)*r*.07)),int(r*.035*S*8),255,-1,cv2.LINE_AA,3)
def spray(c,a,n,l,g=1):
    P=[np.array(c,float)]; an=a
    for i in range(n*4): P.append(P[-1]+np.array([np.cos(an),np.sin(an)])*l/4); an+=.09*g
    line(P,225,2.6)
    for i in range(1,n+1): p=P[i*4-1]; aa=np.arctan2(*(P[i*4]-P[i*4-1])[::-1]); [petal_(p,aa+q*.95,l*.92*(1-.05*i),l*.42,165) for q in (-1,1)]
    petal_(P[-1],an,l*.9,l*.45,215)
# scallops with a corded edge, then flowers and sprays
for i in range(4): t=np.linspace(0,np.pi,30); x=i*128+64-64*np.cos(t); y=212+34*np.sin(t); line(np.stack([x,y],1),255,4); line(np.stack([x,y-9],1),215,2); [cv2.circle(I,at((i*128+64-50*np.cos(k),206+26*np.sin(k))),int(3.4*S*8),225,-1,cv2.LINE_AA,3) for k in np.linspace(.3,np.pi-.3,7)]
flower((64,176),40,6,.2); flower((320,182),44,6,.7); flower((192,194),27,5,.1); flower((448,196),28,5,.5); flower((150,120),20,5,.9); flower((392,112),22,5,.3)
spray((96,150),-1.0,4,24,-1); spray((34,150),-1.9,3,22,1); spray((350,150),-1.05,4,25,-1); spray((290,152),-2.1,4,24,1); spray((224,190),-.6,3,20,-1); spray((480,186),-.7,3,20,-1); spray((160,190),-2.5,2,20,1); spray((416,190),-2.5,2,20,1); spray((160,104),-.9,3,18,1); spray((402,96),-.8,3,18,1); spray((138,108),-2.2,2,17,-1); spray((380,98),-2.3,2,17,-1)
A=I.astype(np.float32)/255
# what lies outside the scallops is not there
x,y=np.meshgrid((np.arange(W)+.5)/S,(np.arange(H)+.5)/S); edge=212+34*np.sqrt(np.clip(1-((x%128-64)/64)**2,0,1)); inside=ss(1.2,-.2,y-edge-1.5)
A*=inside; small=lambda a:cv2.resize(a,(512,256),interpolation=cv2.INTER_AREA); L=np.dstack([small(A),small(inside.astype(np.float32)),small(A)*0]); Image.fromarray((np.clip(L,0,1)*255+.5).astype(np.uint8),'RGB').save('lace.webp',quality=90,method=4); cv2.imwrite('lace.jpg',np.vstack([np.hstack([L[...,0]*255*.8+L[...,1]*30]*2)])); cv2.imwrite('s2.jpg',cv2.resize((np.sqrt(np.clip(A if False else np.dstack([np.sqrt(lin(col))])**2,0,1))[...,::-1]*255),(700,700)))
