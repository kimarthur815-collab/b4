# the brush has eaten the letters: they are written again, each on its own wall. and the way down gets as dark as it should be
import sys; sys.path.insert(0,'.')
from pen import *
import cv2
W,H=1920,1080; C=np.array([1.9,-2.6,1.62]); T=np.array([-.55,14,2.62]); F=26/36*W; f=(T-C)/np.linalg.norm(T-C); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f)
def pr(x,y,z): d=np.array([x,y,z],float)-C; return (W/2+F*(d@r)/(d@f),H/2-F*(d@u)/(d@f))
def quad(x0,y0,z0,x1,y1,z1): return [pr(x0,y0,z1),pr(x1,y1,z1),pr(x1,y1,z0),pr(x0,y0,z0)]
def face(style='Black'): return skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc'%style,1)
def write(p,q,t,col,size=.72,wide=1.0,style='Black',a=1,blur=0,glow=None,space=0.0,left=.5):
    """t on the wall whose corners are q"""
    w=1000; h=w*np.linalg.norm(np.subtract(q[3],q[0]))/max(1,np.linalg.norm(np.subtract(q[1],q[0]))); m=skia.Matrix(); m.setPolyToPoly([skia.Point(0,0),skia.Point(w,0),skia.Point(w,h),skia.Point(0,h)],[skia.Point(*map(float,v)) for v in q]); ft=skia.Font(face(style),h*size); ft.setScaleX(wide); adv=[ft.measureText(c)+h*size*space for c in t]; x=(w-sum(adv))*left; p.c.save(); p.c.concat(m); k=np.linalg.norm(np.subtract(q[1],q[0]))/w
    for g in((glow,1) if glow else (1,)):
        X=x
        for c,d in zip(t,adv): p.c.drawString(c,X,h*.5+h*size*.36,ft,p.paint(col,a*(.55 if g==glow and glow else 1),(glow/k if g==glow and glow else blur/k))); X+=d
    p.c.restore()
def letters(bg,out):
    b=cv2.imread(bg)[:,:,::-1]; p=Pen(W,H,1.0)
    # the dark in there: nothing of the back wall is left
    for q,g in((quad(-8.9,10.26,4.85,-5.0,10.26,5.45),0),(quad(-8.75,10.13,3.12,-5.1,10.13,3.74),1)):  # what the brush left of the old letters
        m=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(m,np.int32(q),255); k=cv2.erode(m,np.ones((5,5),np.uint8)); v=np.median(b[k>0],axis=0); t=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),4)[:,:,None]; n=cv2.GaussianBlur(np.random.default_rng(g).normal(0,1,(H,W)).astype(np.float32),(0,0),7)[:,:,None]*9; b=b*(1-t)+np.clip(v+n,0,255)*t
    al=np.zeros((H,W),np.float32)
    for y,x0,x1,z1,v,bl in((10.45,-9.2,-4.55,2.62,.38,5),(11.3,-9.4,-4.4,2.66,.62,7),(12.2,-9.5,-4.3,2.68,.86,9),(13.0,-9.55,-4.25,2.70,.985,10)):  # every metre further in is darker
        m=np.zeros((H,W),np.float32); cv2.fillConvexPoly(m,np.int32(quad(x0,y,.02,x1,y,z1)),1); al=np.maximum(al,cv2.GaussianBlur(m,(0,0),bl)*v)
    m=np.zeros((H,W),np.float32); cv2.fillConvexPoly(m,np.int32(quad(-9.22,10.4,.0,-4.5,10.4,2.33)),1); al=(al*cv2.GaussianBlur(m,(0,0),2.5))[:,:,None]; g=np.zeros((H,W),np.float32); cv2.fillConvexPoly(g,np.int32(quad(-9.5,13.0,1.12,-9.5,14.1,1.86)),1); keep=np.maximum(cv2.GaussianBlur(g,(0,0),6),cv2.GaussianBlur(g,(0,0),30)*.9)[:,:,None]; al*=1-np.clip(keep*1.5,0,.93); b=b*(1-al)+np.array([4,6,11],np.float32)*al
    b=np.clip(b,0,255)
    # a little more depth: darker shade, clearer lights
    c=b/255; c=np.clip(c*1.10-.030,0,1); s=c*c*(3-2*c); c=c*.62+s*.38; Y=c.mean(2,keepdims=True); c=np.clip(Y+(c-Y)*1.10,0,1); c*=np.array([.965,.985,1.05],np.float32); b=np.clip(c,0,1)*255
    S=lambda x0,x1,y,z0,z1:quad(x0,y,z0,x1,y,z1)
    write(p,S(-8.7,-5.1,10.24,4.72,5.62),'복싱 경기장','#ffdf9e',.80,1.0,glow=9,space=.05); write(p,S(-8.80,-8.02,10.12,3.06,3.78),'P','#f4f8ff',.98,1.0,glow=5); write(p,S(-7.98,-5.05,10.12,3.06,3.78),'지하주차장','#f4f8ff',.70,1.0,glow=5,space=.04); q=S(-7.95,-5.85,10.0,2.20,2.56); p.fill(np.array(q)+[2,4],'#04060b',.6,4); p.fill(q,'#c99a3c',1,.8); p.fill(S(-7.95,-5.85,10.0,2.50,2.56),'#f2cf7c',.55,1.2); write(p,q,'높이 제한 2.3m','#17130d',.70,1.0,'Black',.95,.5)
    for y,w,t,bl in((12.0,5.4,'김밥 · 분식',.5),(17.8,5.6,'세탁소',.7),(23.6,5.4,'약국',.9),(29.6,6.0,'노래방',1.1),(36,6,'부동산',1.2),(43,7,'치킨',1.3)): write(p,quad(9.82,y+w*.38,2.84,9.82,y-w*.38,3.40),t,'#fffaf0',.86,1.0,'Black',.95,bl,glow=4,space=.06)
    a=p.array().astype(np.float32); k=a[:,:,3:4]/255; b=b*(1-k)+a[:,:,:3]*k; cv2.imwrite(out,np.clip(b,0,255).astype(np.uint8)[:,:,::-1],[1,95]); return b
if __name__=='__main__':
    letters('out/bg.jpg','out/bg2.jpg')
    # how she stands before it
    from PIL import Image; import json
    J=json.load(open('out/layers/her.json')); B=Image.open('out/bg2.jpg').convert('RGBA'); s=1.27*1080/1720; X=1920*.535-1400*s/2; Y=-.035*1080
    for n in('under','b_calm','e_open','m_shut','over'): i=Image.open(f'out/layers/{n}.webp'); x,y,w,h=J['p'][n]; i=i.resize((round(w*s),round(h*s)),Image.LANCZOS); B.alpha_composite(i,(round(X+x*s),max(0,round(Y+y*s))),(0,max(0,-round(Y+y*s))))
    B.convert('RGB').save('out/comp.jpg',quality=92)
