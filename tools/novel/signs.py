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
def panes(b):
    """the brush made something like numbers of the lit windows far away: every one of them is a plain small window again"""
    I=b/255; L=I@np.array([.30,.59,.11]); L=L.astype(np.float32); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32([(988,166),(1100,166),(1104,300),(1200,300),(1200,644),(1062,644),(1034,560),(1016,520),(988,420)]),np.int32([(1226,54),(1354,54),(1354,122),(1470,122),(1470,205),(1424,300),(1391,330),(1391,640),(1226,640)])],1)
    base=cv2.medianBlur((L*255).astype(np.uint8),45).astype(np.float32)/255; warm=(I[:,:,0]>I[:,:,1]*1.5)&(I[:,:,0]>.5); d=np.clip(L-base,0,1)*m*(~warm); hot=cv2.dilate((d>.055).astype(np.uint8),np.ones((9,9),np.uint8))*m*(~cv2.dilate(warm.astype(np.uint8),np.ones((15,15),np.uint8)).astype(bool))
    c,q=cv2.connectedComponents(hot.astype(np.uint8)); rim=np.zeros((H,W),np.uint8); cv2.polylines(rim,[np.int32([(988,420),(1016,520),(1034,560),(1062,644)]),np.int32([(1470,205),(1424,300),(1391,330),(1391,640)])],False,1,3); hot=hot*(~np.isin(q,np.setdiff1d(np.unique(q[rim>0]),[0]))) # what lies half behind something else stays
    # the wall without them
    k=1-hot.astype(np.float32); B=I.astype(np.float32); n=sum(cv2.GaussianBlur(B*k[:,:,None]*m[:,:,None],(0,0),q)*g for q,g in((6,1),(16,.05),(40,.002))); w=sum(cv2.GaussianBlur(k*m,(0,0),q)*g for q,g in((6,1),(16,.05),(40,.002))); wall=n/np.maximum(w,1e-5)[:,:,None]; t=cv2.GaussianBlur(hot.astype(np.float32),(0,0),1.4)[:,:,None]*m[:,:,None]; B=B*(1-t)+(wall*(1+cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(H,W)).astype(np.float32),(0,0),.8)[:,:,None]*.03))*t
    # and the windows
    g=cv2.GaussianBlur(d.astype(np.float32),(0,0),3.6); top=(g==cv2.dilate(g,np.ones((13,13),np.uint8)))&(g>.030)&(hot>0); A=np.zeros((H,W,3),np.uint8); a=np.zeros((H,W),np.uint8); N=0
    for y,x in zip(*np.nonzero(top)):
        c=I[y-5:y+6,x-4:x+5].reshape(-1,3); c=c[np.argsort(c.sum(1))[-30:]].mean(0); c=np.clip(c*1.02,0,1); q=np.int32(np.array([(x-4.3,y-5.8),(x+4.3,y-5.8),(x+4.3,y+5.8),(x-4.3,y+5.8)])*16); cv2.fillPoly(A,[q],(c*255).tolist(),cv2.LINE_AA,4); cv2.fillPoly(a,[q],255,cv2.LINE_AA,4); N+=1
    A,a=A.astype(np.float32)/255,a.astype(np.float32)/255; soft=lambda s:(cv2.GaussianBlur(A,(0,0),s),cv2.GaussianBlur(a,(0,0),s)[:,:,None]); C,c=soft(1.9); B=B*(1-c)+C; G,_=soft(7); B=1-(1-B)*(1-G*.42); print('windows',N); return np.clip(B,0,1)*255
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
    c=b/255; c=np.clip(c*1.10-.030,0,1); s=c*c*(3-2*c); c=c*.62+s*.38; Y=c.mean(2,keepdims=True); c=np.clip(Y+(c-Y)*1.10,0,1); c*=np.array([.965,.985,1.05],np.float32); b=panes(np.clip(c,0,1)*255)
    S=lambda x0,x1,y,z0,z1:quad(x0,y,z0,x1,y,z1)
    write(p,S(-8.7,-5.1,10.24,4.72,5.62),'복싱 경기장','#ffdf9e',.80,1.0,glow=9,space=.05); write(p,S(-8.80,-8.02,10.12,3.06,3.78),'P','#f4f8ff',.98,1.0,glow=5); write(p,S(-7.98,-5.05,10.12,3.06,3.78),'지하주차장','#f4f8ff',.70,1.0,glow=5,space=.04); q=S(-7.95,-5.85,10.0,2.20,2.56); p.fill(np.array(q)+[2,4],'#04060b',.6,4); p.fill(q,'#c99a3c',1,.8); p.fill(S(-7.95,-5.85,10.0,2.50,2.56),'#f2cf7c',.55,1.2); write(p,q,'높이 제한 2.3m','#17130d',.70,1.0,'Black',.95,.5)
    for y,w,t,bl in((12.0,5.4,'김밥 · 분식',.5),(17.8,5.6,'세탁소',.7),(23.6,5.4,'약국',.9),(29.6,6.0,'노래방',1.1),(36,6,'부동산',1.2),(43,7,'치킨',1.3)): write(p,quad(9.82,y+w*.38,2.84,9.82,y-w*.38,3.40),t,'#fffaf0',.86,1.0,'Black',.95,bl,glow=4,space=.06)
    a=p.array().astype(np.float32); k=a[:,:,3:4]/255; b=b*(1-k)+a[:,:,:3]*k; cv2.imwrite(out,np.clip(b,0,255).astype(np.uint8)[:,:,::-1],[1,95]); return b
if __name__=='__main__':
    letters('out/bg.jpg','out/bg2.jpg')
