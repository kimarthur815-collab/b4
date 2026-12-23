# three more surfaces: old yellow wallpaper, damp carpet, office ceiling tiles
import cv2,numpy as np
lin=lambda i:(i.astype('f4')/255)**2.2; S=2048; rg=np.random.default_rng(8)
def even(x,k=.55): # take out broad patches so that the repeat does not show
    l=x@np.array([.1,.6,.3],'f4'); lo=cv2.resize(cv2.resize(np.tile(l,(3,3)),(48,48),interpolation=cv2.INTER_AREA),(6144,6144),interpolation=cv2.INTER_CUBIC)[2048:4096,2048:4096]; return x/(lo[...,None]/lo.mean())**k
def save(k,x,n): x=x/x.mean((0,1)); cv2.imwrite(f't/c{k}.png',(np.sqrt(np.clip(x/2.6,0,1))*255).round().astype('u1')); cv2.imwrite(f't/n{k}.png',n); print(k,'max',np.percentile(x,99.9).round(2))
def small(f): return cv2.resize(cv2.imread(f),(1024,1024),interpolation=cv2.INTER_AREA)
yy,xx=np.mgrid[0:S,0:S].astype('f4')/S
# wallpaper, 1.35 m square: scan for age, printed pattern on top
w=even(lin(cv2.imread('tx/decrepit_wallpaper_Diffuse_2k.jpg')),.7); l=(w@np.array([.1,.6,.3],'f4')); l/=l.mean(); c=w/w.mean((0,1))/l[...,None]; x=(l**.80)[...,None]*(1+(c-1)*.35)
u=(xx*20)%1; v=(yy*20+(np.floor(xx*20)%2)*.5)%1; st=np.exp(-((u-.06)/.030)**2)+np.exp(-((u-.16)/.018)**2)*.7; ch=np.exp(-(((v-.5)-np.abs(u-.58)*.55)/.035)**2)*(np.abs(u-.58)<.20)+np.exp(-(((v-.64)-np.abs(u-.58)*.55)/.026)**2)*(np.abs(u-.58)<.13)*.8; pat=cv2.GaussianBlur((st*.55+ch).astype('f4'),(0,0),1.6); fade=cv2.resize(rg.random((9,9)).astype('f4'),(S,S),interpolation=cv2.INTER_CUBIC); fade[-200:]=fade[-200:]*np.linspace(1,0,200)[:,None]+fade[:200]*np.linspace(0,1,200)[:,None]; x*=(1-pat*(.10+.12*fade))[...,None]*np.array([.92,1.,1.03],'f4')**pat[...,None]
seam=np.exp(-((xx-.5)/.0009)**2)*.35; x*=(1-seam)[...,None]; n=small('tx/decrepit_wallpaper_nor_gl_2k.jpg'); n[...,1:]=((n[...,1:].astype('f4')-128)*.6+128); n[...,0]=190; save(7,x,n)
# carpet, 2.025 m
c=lin(cv2.imread('tx/dirty_carpet_Diffuse_2k.jpg'))*(.25+.75*cv2.imread('tx/dirty_carpet_AO_2k.jpg',0).astype('f4')/255)[...,None]; l=c@np.array([.1,.6,.3],'f4'); row=cv2.GaussianBlur(np.tile(l.mean(1,keepdims=True),(3,1)),(1,0),sigmaX=0,sigmaY=6)[S:2*S]; l=l/row; l=cv2.min(l/l.mean(),2.2)**.72; f1=cv2.GaussianBlur(rg.normal(0,1,(S,S)).astype('f4'),(0,0),1.2,borderType=cv2.BORDER_REFLECT); x=np.repeat((l*(1+f1*.12))[...,None],3,2); n=small('tx/dirty_carpet_nor_gl_2k.jpg'); n[...,0]=245; save(8,x,n)
# ceiling tiles, 1.35 m = 2 x 2
b=even(lin(cv2.imread('../pk/tx/painted_plaster_wall_Diffuse_2k.jpg'))).mean(-1); b/=b.mean(); h=np.ones((S,S),'f4'); pits=np.zeros((S,S),'u1')
for _ in range(9000): p=rg.integers(0,S,2); cv2.circle(pits,(int(p[0]),int(p[1])),int(rg.integers(1,4)),255,-1)
for _ in range(2600): p=rg.integers(0,S,2); a=rg.uniform(-.5,.5)+(rg.random()<.3)*1.5; L=rg.uniform(6,26); cv2.line(pits,(int(p[0]),int(p[1])),(int(p[0]+L*np.cos(a)),int(p[1]+L*np.sin(a))),255,int(rg.integers(1,4)))
pits=cv2.GaussianBlur(pits.astype('f4')/255,(0,0),1.); d=np.minimum(np.minimum(xx%.5,.5-xx%.5),np.minimum(yy%.5,.5-yy%.5))*1.35; bar=np.clip((.0125-d)/.0012,0,1); gap=np.exp(-((d-.0145)/.0016)**2); tone=1+cv2.resize(rg.normal(0,.05,(2,2)).astype('f4'),(S,S),interpolation=cv2.INTER_NEAREST); x=(1+(b-1)*.45)*tone*(1-pits*.62); x=x*(1-bar)+1.12*bar*(1+(b-1)*.3); x*=1-gap*.62; h=(1-pits*.8)*(1-bar)*.6+bar*1.4-gap*.5; h=cv2.GaussianBlur(h.astype('f4'),(0,0),1.4); gx=(np.roll(h,-1,1)-np.roll(h,1,1))*2.2; gy=(np.roll(h,1,0)-np.roll(h,-1,0))*2.2; N=np.dstack([np.ones_like(h),gy*-1,gx*-1]); N/=np.linalg.norm(N,axis=-1,keepdims=True); n=cv2.resize(((N*.5+.5)*255).astype('u1'),(1024,1024),interpolation=cv2.INTER_AREA); n[...,0]=235; save(9,np.repeat(x[...,None],3,2).astype('f4'),n)
cv2.imwrite('z1.jpg',np.hstack([cv2.resize(((lin(cv2.imread(f't/c{k}.png'))*1.0)**.45*np.array(t)).clip(0,255).astype('u1'),(700,700),interpolation=cv2.INTER_AREA) for k,t in((7,(105,195,215)),(8,(120,170,190)),(9,(215,225,225)))]))
