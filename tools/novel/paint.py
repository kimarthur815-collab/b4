# the picture blender gives becomes a painted one: mist, the lens, brush strokes, drawn lines, glow, and the colours of a rainy evening
import numpy as np,cv2,sys
from numba import njit,prange
from see import exr
@njit(parallel=True,fastmath=True,cache=True)
def brush(I,ang,ani,r,q=8.0):
    """a brush that follows what it paints (kuwahara, eight sectors, stretched along the edge)"""
    h,w,_=I.shape; O=np.empty_like(I)
    for y in prange(h):
        for x in range(w):
            a=ang[y,x]; an=ani[y,x]; ra=r*(1+.9*an); rb=r*(1-.45*an); c=np.cos(a); s=np.sin(a); R=int(np.ceil(ra)); W=np.zeros(8); m=np.zeros((8,3)); v=np.zeros((8,3))
            for j in range(-R,R+1):
                yy=min(h-1,max(0,y+j))
                for i in range(-R,R+1):
                    u=(i*c+j*s)/ra; t=(-i*s+j*c)/rb; d=u*u+t*t
                    if d>1: continue
                    k=int((np.arctan2(t,u)+np.pi)/(np.pi/4)+.5)&7; g=np.exp(-2.2*d); xx=min(w-1,max(0,x+i))
                    for n in range(3): p=I[yy,xx,n]; m[k,n]+=p*g; v[k,n]+=p*p*g
                    W[k]+=g
            sw=0.0; o0=o1=o2=0.0
            for k in range(8):
                if W[k]<=0: continue
                e=0.0
                for n in range(3): mm=m[k,n]/W[k]; e+=abs(v[k,n]/W[k]-mm*mm)
                g=1/(1+(255*np.sqrt(e))**(q*.5)); sw+=g; o0+=g*m[k,0]/W[k]; o1+=g*m[k,1]/W[k]; o2+=g*m[k,2]/W[k]
            if sw<1e-12: O[y,x]=I[y,x]
            else: O[y,x,0]=o0/sw; O[y,x,1]=o1/sw; O[y,x,2]=o2/sw
    return O
def flow(I,s):
    g=cv2.GaussianBlur(I.mean(2),(0,0),1); gx=cv2.Sobel(g,cv2.CV_32F,1,0); gy=cv2.Sobel(g,cv2.CV_32F,0,1); E,F,G=[cv2.GaussianBlur(v,(0,0),s) for v in(gx*gx,gx*gy,gy*gy)]; d=np.sqrt((E-G)**2+4*F*F); l1=(E+G+d)/2; l2=(E+G-d)/2; return np.arctan2(l1-E+1e-9,F+1e-9).astype(np.float32)+0*np.pi, np.clip((l1-l2)/(l1+l2+1e-6),0,1).astype(np.float32)
def srgb(b): return np.where(b<.0031308,b*12.92,1.055*np.power(np.maximum(b,1e-6),1/2.4)-.055)
def paint(rgb,zf,out,focus=7.5,lens=1.0):
    A=exr(rgb); Z=exr(zf); h,w=A.shape[:2]; f=w/1920; z=Z[:,:,0].copy(); z[cv2.dilate((z<=.02).astype(np.uint8),np.ones((5,5),np.uint8))>0]=300; # where the sky begins there is nothing in between
    nx,nz=Z[:,:,1],Z[:,:,2]
    # wet air: the further away, the more of the sky's colour, and every lamp has a halo
    k=1-np.exp(-np.maximum(z-4,0)/62); fog=np.array([.135,.150,.215],np.float32); A=A*(1-k[:,:,None]*.80)+fog*k[:,:,None]*.80
    br=np.clip(A-.9,0,6); halo=sum(g*cv2.GaussianBlur(br,(0,0),s*f) for s,g in((6,.20),(22,.17),(70,.16),(170,.10))); A=A+halo*np.array([1.0,.90,.82],np.float32)
    A=np.clip(A*1.75,0,None); A=A/(1+A*.42); I=np.clip(srgb(A),0,1).astype(np.float32)
    # painted twice: broad, then fine where there is something to see
    a,an=flow(I,3.2*f); B=brush(I,a,an,7.5*f+1); a,an=flow(B,2.4*f); C=brush(B,a,an,4.2*f+1); d=cv2.GaussianBlur(np.abs(I-cv2.GaussianBlur(I,(0,0),2.2*f)).mean(2),(0,0),3*f); m=np.clip(d*16,0,1)[:,:,None]*.45; I=C*(1-m)+(C*.35+I*.65)*m
    # thin lines where one thing ends before another, as in a drawn background
    lz=np.log(np.clip(z,1,200)); e=np.abs(cv2.Laplacian(lz,cv2.CV_32F,ksize=3)); n=np.abs(cv2.Sobel(nx,cv2.CV_32F,1,0))+np.abs(cv2.Sobel(nx,cv2.CV_32F,0,1))+np.abs(cv2.Sobel(nz,cv2.CV_32F,1,0))+np.abs(cv2.Sobel(nz,cv2.CV_32F,0,1)); L=np.clip((e-.05)*5,0,1)+np.clip((n-1.2)*.35,0,.8); L=cv2.GaussianBlur(np.clip(L,0,1).astype(np.float32),(0,0),.9*f)*np.clip(1.25-z/46,0,1); I=I*(1-L[:,:,None]*.42*np.array([1.0,.96,.86],np.float32))
    # she is in front of it: behind her it is a little soft
    if lens: 
        s=np.clip(np.abs(1/focus-1/np.maximum(z,1))*34*lens,0,5)*f; N=[I]+[cv2.GaussianBlur(I,(0,0),q*f) for q in(1.1,2.2,3.6,5)]; q=np.array([0,1.1,2.2,3.6,5])*f; J=np.zeros_like(I); 
        for i in range(5): wgt=np.clip(1-np.abs(s-q[i])/((q[1]-q[0]) if i<2 else (q[min(i,4)]-q[i-1])),0,1)[:,:,None]; J+=N[i]*wgt; N[i]=wgt
        W=sum(N); I=J/np.maximum(W,1e-3)
    # colour: blue in the shade, a little rose in the middle, warm where it is light; paper
    Y=I.mean(2,keepdims=True); T=np.clip(Y*1.6,0,1); sh=np.array([.90,.985,1.17],np.float32); hi=np.array([1.06,1.0,.92],np.float32); I=I*(sh*(1-T)+hi*T); I=Y+(I-Y)*1.20; I=np.clip(I,0,1); I=I*.955+.030*np.array([.72,.86,1.18],np.float32)
    r=np.random.default_rng(2).normal(0,1,(h//2+1,w//2+1)).astype(np.float32); r=cv2.resize(cv2.GaussianBlur(r,(0,0),.7),(w,h)); I=I*(1+r[:,:,None]*.022); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); v=((xx/w-.5)**2*1.1+(yy/h-.45)**2*1.3); I=I*(1-v[:,:,None]*.55); o=(np.clip(I,0,1)*255).astype(np.uint8)[:,:,::-1]; cv2.imwrite(out,o,[1,94]); return o
if __name__=='__main__': paint(*sys.argv[1:4])
