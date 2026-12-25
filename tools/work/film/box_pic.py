# the pictures of the boxer's three pieces, cut to the count: four to seven, four to seven, four to ten
import beat_pic as B, card, cv2, numpy as np, sys, os, glob
B.W='/'; P='home/claude/work/box_film/box1.jpg'; N='tmp/paper0.png'
if not os.path.exists('/'+N) or os.path.getmtime('/'+N)<os.path.getmtime('/home/claude/film/box_paper.py'): import box_paper; cv2.imwrite('/'+N,np.clip(np.load('/tmp/paper.npy'),0,255).astype(np.uint8))
def cut(name,src,n,z,at,**k):
    """z: how close (from, to); at: the middle of the part one sees"""
    c=[]
    for a in at: v=1/z[0]; c.append(float(np.clip((a-v/2)/max(1e-6,1-v),0,1)))
    B.still(name,src,n,z[0],z[1],c[0],c[1],**k)
NUM=dict(n4='넷',n5='다섯',n6='여섯',n7='일곱',n8='여덟',n9='아홉',n10='열')
if __name__=='__main__':
    for i,(k,v) in enumerate(NUM.items()): card.card(k,[v],size=190 if k=='n10' else 128,seed=30+i,line=False)
    for i,(k,v) in enumerate(dict(x_a=['상대가 링을','뛰쳐나갔다'],x_b=['다음 날 아침'],x_c=['아무도','안 믿었다']).items()): card.card(k,v,seed=50+i)
    w=sys.argv[1:] or ['1','2','3']
    if '1' in w:
        L=dict(lamp=(.34,.09),dust=.10); cut('x1_wide',P,22,(1.02,1.08),(.5,.5),seed=11,**L); cut('x1_ref',P,12,(1.95,2.02),(.66,.50),seed=12,**L); cut('x1_stool',P,12,(3.3,3.15),(.94,.66),seed=13,**L); cut('x1_head',P,12,(2.2,2.5),(.305,.27),seed=14,**L)
    if '2' in w:
        L=dict(lamp=(.08,.15),dust=.06); cut('x2_wide',N,22,(1.02,1.12),(.45,.45),seed=15,**L); cut('x2_head',N,16,(1.62,1.72),(.47,.36),seed=16,**L); cut('x2_face',N,16,(2.6,2.75),(.35,.50),seed=17,**L); cut('x2_name',N,16,(3.0,3.15),(.19,.80),seed=18,gain=1.25,**L)
    if '3' in w:
        R='home/claude/film/out/k3_wide.png'; F='home/claude/film/out/k3_face%d.png'; L=dict(lamp=(.51,.15),dust=.07,gain=1.35); C=(.505,.46)
        for n_,k_,z in(('x3_wide',26,(1.0,1.09)),('x3_a',10,(1.35,1.40)),('x3_b',8,(1.85,1.92)),('x3_c',7,(2.45,2.52))): cut(n_,R,k_,z,(.505,.40 if z[0]>1.2 else .45),seed=20+k_,**L)
        cut('x3_d',F%0,6,(1.03,1.05),(.5,.5),seed=41,gain=.80); cut('x3_e',F%0,5,(1.55,1.62),(.45,.42),seed=42,gain=.80); B.black('x3_black',12)
        rng=np.random.default_rng(7); d='/home/claude/film/out/x3_face'; os.makedirs(d,exist_ok=True); [os.remove(f) for f in glob.glob(d+'/*')]; I=[cv2.imread('/'+F%i,-1).astype(np.float32)/65535 for i in range(6)]; I=[a if a.ndim==2 else a[...,0] for a in I]; Q=[0]*8+[1,2,3,4,4]+[5]*17
        for i,q in enumerate(Q):
            a=I[q]; h,w_=a.shape; e=max(0,i-12); z=1.06+(.05*i/8 if i<8 else .05)+.60*(1-np.exp(-e*.20)); jx,jy=rng.normal(0,1,2)*(0.5+(5.5*np.exp(-e*.5) if i>8 else 0)); vw,vh=w_/z,h/z; cx=.455*w_ if i>8 else .47*w_; cy=.33*h if i>8 else .42*h; k_=min(1,max(0,(i-8)/4)); cx=.47*w_*(1-k_)+.455*w_*k_; cy=.44*h*(1-k_)+.27*h*k_; x0=np.clip(cx-vw/2,0,w_-vw)+jx; y0=np.clip(cy-vh/2,0,h-vh)+jy; M=np.float32([[vw/640,0,x0],[0,vh/480,y0]]); o=cv2.warpAffine(cv2.GaussianBlur(a,(0,0),.6),M,(640,480),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT); cv2.imwrite(f'{d}/{i:03d}.png',(np.clip(o**1.08*.84*(1+rng.normal(0,.03)),0,1)*65535).astype(np.uint16))
