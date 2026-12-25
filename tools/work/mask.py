# the name of the game as it was painted: letters with a slightly unsteady edge, chipped where water ran over them
import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
rng=np.random.default_rng(7)
def noise(h,w,cell,oct=5,gain=.55,seed=0):
    r=np.random.default_rng(seed); o=np.zeros((h,w),'f4'); a=1; t=0
    for k in range(oct):
        c=max(1,cell/2**k); g=r.random((int(h/c)+3,int(w/c)+3)).astype('f4'); g=cv2.resize(g,None,fx=c,fy=c,interpolation=cv2.INTER_CUBIC); y,x=r.integers(0,int(c)+1,2); o+=a*g[y:y+h,x:x+w]; t+=a; a*=gain
    return o/t
def letters(font,W=4096,H=2048,cap=.70,gap=0,sx=1.0,base=.86):
    f=ImageFont.truetype(font,1000); b=f.getbbox('B'); s=cap*H/(b[3]-b[1]); f=ImageFont.truetype(font,int(1000*s)); im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); wB=f.getbbox('B'); w4=f.getbbox('4'); wb=wB[2]-wB[0]; w_4=w4[2]-w4[0]; tot=wb+gap*H+w_4; x=(W-tot)/2; y=H*base-wB[3]; d.text((x-wB[0],y),'B',255,font=f); d.text((x+wb+gap*H-w4[0],y),'4',255,font=f); a=np.array(im)
    if sx!=1: M=np.float32([[sx,0,W/2*(1-sx)],[0,1,0]]); a=cv2.warpAffine(a,M,(W,H))
    return a
def paint(a,wear=1.0,stain=None):
    H,W=a.shape; X,Y=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4')); dx=(noise(H,W,300,4,.5,1)-.5)*16; dy=(noise(H,W,260,4,.5,2)-.5)*14; a=cv2.remap(a,X+dx,Y+dy,cv2.INTER_LINEAR).astype('f4')/255
    # how far inside the letter a point is: chips begin at the edge
    d=cv2.distanceTransform((a>.5).astype('u1'),cv2.DIST_L2,5)/H; edge=np.exp(-d/.010)
    n=noise(H,W,120,6,.62,3); f=noise(H,W,34,4,.6,4); big=noise(H,W,620,4,.5,5)
    run=np.zeros_like(a)
    if stain: # water came down here
        for cx,w,k in stain: run+=k*np.exp(-((X/W-cx)/w)**2)*(.55+.45*noise(H,W,200,3,.5,6))
    lim=.752-.028*edge*wear-.145*run-.05*(big-.5)
    chip=1/(1+np.exp((n*.62+f*.38-lim)*90)); a*=chip
    # thin places left by the roller
    roll=noise(H,W,90,3,.6,8); a*=1-.10*wear*np.clip((roll-.55)*4,0,1)
    return a
if __name__=='__main__':
    a=letters('fonts/over900.ttf',gap=.022,sx=.97,cap=.76,base=.88); p=paint(a,1.0,[(.735,.030,1.0),(.775,.02,.6)]); o=cv2.resize(p,(1024,512),interpolation=cv2.INTER_AREA); cv2.imwrite('shots/mask.png',(o*255).round().astype('u1')); cv2.imwrite('shots/mask_big.png',cv2.resize((p*255).astype('u1'),(2048,1024),interpolation=cv2.INTER_AREA))
