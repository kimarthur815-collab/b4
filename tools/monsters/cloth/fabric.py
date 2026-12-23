# creased car cover: slopes in x and y, how deep it lies (dirt gathers there); 0.8 m x 0.8 m, repeats
import numpy as np,cv2,base64,json
N=512; rn=np.random.default_rng(11); y,x=np.mgrid[0:N,0:N].astype(np.float32)/N
wrap=lambda d: d-np.round(d)
def noise(f,seed):
    r=np.random.default_rng(seed); a=r.uniform(0,2*np.pi,(f,f)); g=np.stack([np.cos(a),np.sin(a)],-1); u,v=x*f,y*f; i,j=np.floor(u).astype(int),np.floor(v).astype(int); p,q=u-i,v-j; s=lambda t: t*t*t*(t*(t*6-15)+10); D=lambda di,dj: (g[(j+dj)%f,(i+di)%f]*np.stack([p-di,q-dj],-1)).sum(-1); a0=D(0,0)*(1-s(p))+D(1,0)*s(p); a1=D(0,1)*(1-s(p))+D(1,1)*s(p); return (a0*(1-s(q))+a1*s(q))*1.5
h=np.zeros((N,N),np.float32)
# the ground is pulled about a little, so that no crease is a ruler line
wx=.035*noise(4,1)+.012*noise(11,2); wy=.035*noise(4,3)+.012*noise(11,4); X=x+wx; Y=y+wy
# sharp creases of a cover that was stuffed into its bag, over and over
for k in range(300):
    c=rn.random(2); a=rn.random()*np.pi; L=.05+.24*rn.random()**1.6; w=.004+.012*rn.random()**2; A=(.35+.65*rn.random())*(w**.62)*.17*(1 if rn.random()<.62 else -1)
    dx,dy=wrap(X-c[0]),wrap(Y-c[1]); u=dx*np.cos(a)+dy*np.sin(a); v=-dx*np.sin(a)+dy*np.cos(a); e=np.clip(1-(np.abs(u)/L)**2,0,1); h+=A*e*np.exp(-np.abs(v)/w)
# soft ridges between them
for f,A,s in ((5,.0055,21),(9,.0034,22),(17,.0016,23)):
    n=noise(f,s); h+=A*(1-np.abs(np.clip(n*1.6,-1,1)))**2.2
h=cv2.GaussianBlur(np.tile(h,(3,3)),(0,0),.75)[N:2*N,N:2*N]
gx=(np.roll(h,-1,1)-np.roll(h,1,1))*N/2; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*N/2; print('slopes',np.abs(gx).mean().round(3),np.percentile(np.abs(gx),99).round(2))
H=np.tile(h,(3,3)); deep=(h-cv2.GaussianBlur(H,(0,0),9)[N:2*N,N:2*N]); deep=deep/np.abs(deep).std()
l=np.sqrt(gx*gx+gy*gy+1); nx,ny=-gx/l,-gy/l; img=np.stack([(nx*.5+.5)*255,(ny*.5+.5)*255,np.clip(.58+.17*deep,0,1)*255],-1).round().clip(0,255).astype('u1')
ok,b=cv2.imencode('.webp',img[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,88]); print('bytes',len(b)); s=base64.b64encode(b.tobytes()).decode()
J=json.load(open('../cloth.json')); J['fab']=s; json.dump(J,open('/home/claude/work/maze/site/d/cloth.json','w'),separators=(',',':')); json.dump(J,open('../cloth.json','w'),separators=(',',':'))
li=np.array([.45,.5,.74]); nn=np.dstack([nx,ny,1/l]); sh=(nn@li).clip(0,1); cv2.imwrite('fab.jpg',np.hstack([np.tile((sh*230).astype('u1'),(2,2)),np.tile(img[...,2],(2,2))]))
