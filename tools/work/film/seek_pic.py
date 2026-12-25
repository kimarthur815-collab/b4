# what lies in the headlights: one yellow boot. and the sign over the door at the end of the corridor
import sys,cv2,numpy as np,glob,os; sys.path.insert(0,'/home/claude/work/mon'); import boxer1; from paint import *; import view
from PIL import Image,ImageDraw,ImageFont
OUT='/home/claude/film/out/'; W,H=1600,1200
def sign():
    os.makedirs(OUT+'seek_g3',exist_ok=True); f=ImageFont.truetype('/home/claude/box/fonts/bhs.ttf',15*8); im=Image.new('L',(63*8,18*8),255); d=ImageDraw.Draw(im); d.text((63*4,9*8-4),'주차장',font=f,fill=18,anchor='mm'); t=cv2.GaussianBlur(cv2.resize(np.asarray(im,np.float32)/255,(63,18),interpolation=cv2.INTER_AREA),(0,0),.55)
    for p in sorted(glob.glob(OUT+'flow_g3/*.png')):
        a=cv2.imread(p,-1).astype(np.float32); r=a[147:165,297:360]; w=np.percentile(r,92); m=np.zeros((18,63),np.float32); m[1:-1,1:-1]=1; m=cv2.GaussianBlur(m,(0,0),.7); r[:]=r*(1-m)+(w*(.06+.94*t))*m; cv2.imwrite(p.replace('flow_g3','seek_g3'),a.clip(0,65535).astype(np.uint16))
def boot():
    r=low('girl'); P=pickle.load(open(D+'bk/girl_bake.pkl','rb')); vm,F,uv,part=r['parts'][1]; V,N=r['V'][vm],r['N'][vm]; k=(V[F][:,:,1].max(1)<.158)&(V[F][:,:,2].min(1)>0); F=F[k]; u=np.unique(F); rm=np.full(len(V),-1); rm[u]=np.arange(len(u)); V,N,uv,F=V[u],N[u],uv[u],rm[F]; c=V.mean(0); V=V-c
    def rot(ax,d): a=np.radians(d); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
    R=rot([0,1,0],-38)@rot([1,0,0],84)@rot([0,0,1],6); V=V@R.T; N=N@R.T; V[:,1]-=V[:,1].min()+.0006; V[:,[0,2]]-=V[:,[0,2]].mean(0); print('boot',V.min(0).round(3),V.max(0).round(3),len(F)); col=P[1]['col'].astype(np.float32); nor=P[1]['nor']
    big=np.array([[-9,0,-9],[9,0,-9],[9,0,9],[-9,0,9.]]); VV=np.r_[V,big]; FF=np.r_[F,[[len(V),len(V)+2,len(V)+1],[len(V),len(V)+3,len(V)+2]]]; L=view.Look(VV,FF); nb=len(F)
    eye=np.array([.62,.115,.30]); at=np.array([-.02,.052,.0]); f=nz(at-eye); rt=nz(np.cross(f,[0,1.,0])); up=np.cross(rt,f); T=np.tan(np.radians(27)/2); X,Y=np.meshgrid((np.arange(W)+.5)/W*2-1,1-(np.arange(H)+.5)/H*2); d=nz(f[None]+(X.ravel()*T*W/H)[:,None]*rt+(Y.ravel()*T)[:,None]*up); o=np.repeat(eye[None],len(d),0); p,bu,bv,t=L.hit(o,d); img=np.zeros(W*H,np.float32)
    LAMP=[np.array([-3.1,.60,-1.35]),np.array([-2.72,.60,-.05])]; aim=np.array([.3,.0,.12]); rng=np.random.default_rng(3)
    def nz2(q,fr,s): return noise(np.c_[q[:,0],q[:,1],q[:,2]].reshape(-1,1,3),fr,s).reshape(-1)
    i=np.where((p>=0)&(t<14))[0]; Q=o[i]+d[i]*t[i,None]; isb=p[i]<nb; alb=np.zeros(len(i)); rough=np.zeros(len(i)); n=np.zeros((len(i),3)); n[:,1]=1; b=np.stack([1-bu[i]-bv[i],bu[i],bv[i]],1); tr=FF[p[i]]
    # the floor: old concrete, damp, a worn line across it
    fl=~isb; q=Q[fl]; a1=nz2(q,26,1); a2=nz2(q,140,2); a3=nz2(q,620,3); a4=nz2(q,5,4); wet=ss(.46,.60,a4*.7+a1*.3); alb_=.20*(.70+.45*a1+.30*(a2-.5)+.35*(a3-.5)); alb_=np.where(a3>.80,alb_*.45,alb_); 
    ln=np.abs((q[:,0]*.35+q[:,2])+.235); paint_=(1-ss(.048,.052,ln))*(1-.85*ss(.50,.66,a2*.5+a1*.5)); alb_=alb_*(1-paint_)+.58*(.8+.3*a2)*paint_; crack=np.exp(-(np.abs(nz2(q,3.2,9)-.5)/.0035)**2); alb_=alb_*(1-.7*crack); alb[fl]=alb_*(1-.35*wet); rough[fl]=.62-.42*wet; e=.0022; h=lambda q_: nz2(q_,140,2)*.5+nz2(q_,620,3)*.5; h0=h(q); hx=h(q+[e,0,0]); hz=h(q+[0,0,e]); g=np.stack([-(hx-h0),np.full(len(q),e*3.4),-(hz-h0)],1); g[:,[0,2]]*=(.0055*(1-.8*wet))[:,None]; g[:,1]=e*1.0; n[fl]=nz(g)
    if isb.any():
        uvp=np.einsum('nk,nkj->nj',b[isb],uv[tr[isb]]); cc=(view.samp(col.clip(0,255).astype(np.uint8),uvp)/255.)**2.2; alb[isb]=(cc@np.array([.08,.55,.37]))*1.05; rough[isb]=.36; nn=nz(np.einsum('nk,nkj->nj',b[isb],N[tr[isb]])); gg=nz(np.cross(VV[tr[isb][:,1]]-VV[tr[isb][:,0]],VV[tr[isb][:,2]]-VV[tr[isb][:,0]])); inside=np.sum(gg*-d[i][isb],1)<0; nn=np.where(inside[:,None],-nn,nn); a_=alb[isb]; a_[inside]*=.10; dirt=noise(Q[isb].reshape(-1,1,3),60,7).reshape(-1); a_*=(.62+.6*dirt); alb[isb]=a_; n[isb]=nn
    v=-d[i]; c=np.zeros(len(i)); S=10
    for lp in LAMP:
        ax=nz(aim-lp)
        for s in range(S):
            j=lp+np.array([0,rng.uniform(-.07,.07),rng.uniform(-.09,.09)]); l=j-Q; dd=np.linalg.norm(l,axis=1); l=l/dd[:,None]; nl=np.maximum(np.sum(n*l,1),0); z,_,_,tz=L.hit(Q+n*8e-4+l*8e-4,l); vis=(z<0)|(tz>dd); cone=ss(.930,.992,np.sum(-l*ax,1)); hh=nz(l+v); nh=np.maximum(np.sum(n*hh,1),0); al=np.maximum(rough**2,.02); D_=al**2/(np.pi*((nh**2)*(al**2-1)+1)**2); Fz=.045+.955*(1-np.maximum(np.sum(hh*v,1),0))**5; nv=np.maximum(np.sum(n*v,1),.05); sp=D_*Fz*.25/(nv*.5+.5*nl+.05); c+=vis*cone*nl*(alb/np.pi+np.minimum(sp,6))*(95/dd**2)/S
    amb=np.zeros(len(i)); 
    for s in range(12): e_=nz(rng.normal(size=(len(i),3))+n*1.05); z,_,_,tz=L.hit(Q+n*8e-4,e_); amb+=((z<0)|(tz>.4))/12
    c+=alb*amb*.16; img[i]=c; img=img.reshape(H,W); far=t.reshape(H,W); far[p.reshape(H,W)<0]=30; img*=np.exp(-np.clip(far-.8,0,30)*.22)
    # the lamps themselves, far out of focus, and the damp air before them
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); 
    for lp in LAMP:
        q=lp-eye; z=q@f; sx=(q@rt/z/(T*W/H)+1)*W/2; sy=(1-(q@up/z/T))*H/2; r_=np.hypot(xx-sx,yy-sy); disc=1-ss(70,92,r_); img+=disc*2.6+np.exp(-(r_/230)**1.2)*.55+np.exp(-(r_/700)**1.1)*.16; print('lamp at',sx.round(),sy.round())
    x=1-np.exp(-img*1.35); y=np.clip(x,0,1)**(1/2.2); cv2.imwrite('/tmp/boot.jpg',(y*255).astype(np.uint8)); np.save('/tmp/boot.npy',y.astype(np.float32)); return y
def reel_(y):
    os.makedirs(OUT+'seek_boot',exist_ok=True); [os.remove(f) for f in glob.glob(OUT+'seek_boot/*')]; os.makedirs(OUT+'seek_dark',exist_ok=True); [os.remove(f) for f in glob.glob(OUT+'seek_dark/*')]; rng=np.random.default_rng(2)
    for k in range(34): cv2.imwrite(f'{OUT}seek_dark/{k:03d}.png',np.full((480,640),900,np.uint16))
    n=58
    for k in range(n):
        s=1.0+.075*(k/n)**1.1; w,h=W/s,H/s; x0=(W-w)*.46+rng.normal(0,.6); y0=(H-h)*.56+rng.normal(0,.6); M=np.float32([[w/640,0,x0],[0,h/480,y0]]); a=cv2.warpAffine(cv2.GaussianBlur(y,(0,0),1.1),M,(640,480),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP); fl=1+.035*np.sin(k*1.7)+rng.normal(0,.012)
        if k<3: fl*=(.35,1.15,.8)[k]
        if k>=n-6: fl*=(.55,1.05,.30,.12,.04,.0)[k-(n-6)]
        cv2.imwrite(f'{OUT}seek_boot/{k:03d}.png',(np.clip(a*fl,0,1)*65535).astype(np.uint16))
if __name__=='__main__':
    # the boot was drawn by ChatGPT; what stood here before was modelled by hand and looked like it
    a=cv2.imread('/home/claude/work/seek/boot.jpg',0); h,w=a.shape; a=a[int(h*.0):int(h*.965),0:int(w*.965)]; sign(); reel_(cv2.GaussianBlur(cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),.8).astype(np.float32)/255*1.12)
