# a pen and a brush: curves through points, ink that swells and thins, colour that stays inside its shape
import skia, numpy as np, math, random
S=2.0
def rgb(h,a=1.0):
    h=h.lstrip('#'); return skia.Color(int(h[0:2],16),int(h[2:4],16),int(h[4:6],16),int(round(a*255)))
def mix(a,b,k):
    a=a.lstrip('#'); b=b.lstrip('#'); return '#'+''.join('%02x'%round(int(a[i:i+2],16)*(1-k)+int(b[i:i+2],16)*k) for i in (0,2,4))
def cr(P,n=22,closed=False):
    """a smooth line through points (centripetal, so it never loops)"""
    P=np.asarray(P,float)
    if len(P)==2: return np.linspace(P[0],P[1],n)
    if closed: Q=np.vstack([P[-1],P,P[0],P[1]])
    else: Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]])
    out=[]
    for i in range(1,len(Q)-2):
        p0,p1,p2,p3=Q[i-1:i+3]; t=[0]
        for a,b in ((p0,p1),(p1,p2),(p2,p3)): t.append(t[-1]+max(1e-4,np.linalg.norm(b-a))**.5)
        u=np.linspace(t[1],t[2],n,endpoint=False)[:,None]
        a1=(t[1]-u)/(t[1]-t[0])*p0+(u-t[0])/(t[1]-t[0])*p1; a2=(t[2]-u)/(t[2]-t[1])*p1+(u-t[1])/(t[2]-t[1])*p2; a3=(t[3]-u)/(t[3]-t[2])*p2+(u-t[2])/(t[3]-t[2])*p3
        b1=(t[2]-u)/(t[2]-t[0])*a1+(u-t[0])/(t[2]-t[0])*a2; b2=(t[3]-u)/(t[3]-t[1])*a2+(u-t[1])/(t[3]-t[1])*a3
        out.append((t[2]-u)/(t[2]-t[1])*b1+(u-t[1])/(t[2]-t[1])*b2)
    if not closed: out.append(P[-1:])
    return np.vstack(out)
def join(*L): return np.vstack([np.asarray(l,float) for l in L])
def poly(pts,close=True):
    p=skia.Path(); pts=np.asarray(pts,float); p.moveTo(*map(float,pts[0]))
    for q in pts[1:]: p.lineTo(float(q[0]),float(q[1]))
    if close: p.close()
    return p
def flip(P,cx=700.0):
    P=np.array(P,float); P[...,0]=2*cx-P[...,0]; return P
def along(P,n):
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,d[-1],n); return np.c_[np.interp(t,d,P[:,0]),np.interp(t,d,P[:,1])]
def part(P,a,b,n=40):
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(a*d[-1],b*d[-1],n); return np.c_[np.interp(t,d,P[:,0]),np.interp(t,d,P[:,1])]
def width(W,n):
    return np.interp(np.linspace(0,1,n),np.linspace(0,1,len(W)),W)
def stroke_poly(P,W,n=None):
    """a line with a body: W are its widths from one end to the other"""
    n=n or max(12,min(260,int(np.sum(np.linalg.norm(np.diff(np.asarray(P,float),axis=0),axis=1))/3))); P=along(P,n); w=width(W,n)/2; T=np.gradient(P,axis=0); L=np.linalg.norm(T,axis=1,keepdims=True); L[L==0]=1; T/=L; N=np.c_[-T[:,1],T[:,0]]
    return np.vstack([P+N*w[:,None],(P-N*w[:,None])[::-1]])
class Pen:
    def __init__(s,w,h,scale=S):
        s.w,s.h,s.k=w,h,scale; s.surf=skia.Surface(int(w*scale),int(h*scale)); s.c=s.surf.getCanvas(); s.c.clear(0); s.c.scale(scale,scale)
    def paint(s,col,a=1,blur=0,mode=None,shader=None):
        p=skia.Paint(AntiAlias=True)
        if shader is not None: p.setShader(shader); p.setAlphaf(a)
        else: p.setColor(rgb(col,a))
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur,True))
        if mode: p.setBlendMode(getattr(skia.BlendMode,'k'+mode))
        return p
    def fill(s,pts,col,a=1,blur=0,mode=None,shader=None):
        s.c.drawPath(pts if isinstance(pts,skia.Path) else poly(pts),s.paint(col,a,blur,mode,shader)); return s
    def ink(s,pts,W,col,a=1,blur=0,mode=None):
        p=poly(stroke_poly(pts,W)); p.setFillType(skia.PathFillType.kWinding); s.c.drawPath(p,s.paint(col,a,blur,mode)); return s
    def oval(s,x,y,rx,ry,col,a=1,blur=0,mode=None,shader=None,rot=0):
        s.c.save(); s.c.rotate(rot,x,y); s.c.drawOval(skia.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry),s.paint(col,a,blur,mode,shader)); s.c.restore(); return s
    def inside(s,pts,f,aa=True):
        s.c.save(); s.c.clipPath(pts if isinstance(pts,skia.Path) else poly(pts),skia.ClipOp.kIntersect,aa); f(); s.c.restore(); return s
    def layer(s,f,mode='SrcOver',a=1):
        p=skia.Paint(); p.setAlphaf(a); p.setBlendMode(getattr(skia.BlendMode,'k'+mode)); s.c.saveLayer(None,p); f(); s.c.restore(); return s
    def array(s): return s.surf.toarray(colorType=skia.kRGBA_8888_ColorType)
    def save(s,f): s.surf.makeImageSnapshot().save(f,skia.kPNG)
def down(y0,y1,cols):
    """colours from top to bottom: [(place 0..1, colour, strength)]"""
    return skia.GradientShader.MakeLinear([(0,y0),(0,y1)],[rgb(c,a) for _,c,a in cols],[t for t,_,_ in cols])
def across(p,q,cols): return skia.GradientShader.MakeLinear([p,q],[rgb(c,a) for _,c,a in cols],[t for t,_,_ in cols])
def round_(p,r,cols): return skia.GradientShader.MakeRadial(p,r,[rgb(c,a) for _,c,a in cols],[t for t,_,_ in cols])
