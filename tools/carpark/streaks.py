# what water has left on the walls: layers 1 3 4 5 7 of 'gr'. they used to be broad dark columns with straight sides, which looked like boxes wherever a beam or a door cut them off. now it is many thin runs of different length, darker along their rims, as water leaves them. goes to the telephone (ASTC) and to the computer (WebP)
import sys,json,base64,io,numpy as np,cv2; from PIL import Image
R=sys.argv[1] if len(sys.argv)>1 else '/home/claude/b4/m/'; b64=lambda b:base64.b64encode(b).decode(); N=1024; W_,H_=4.05,3.45 # metres of wall that one picture covers
P=json.load(open(R+'x/t1.json')); im=lambda k:np.array(Image.open(io.BytesIO(base64.b64decode(P[k]))).convert('RGB')).astype(np.float32)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def noise(r,cx,cy,oct=4,fall=.55): # cx, cy: lumps across and down
    o=np.zeros((N,N),np.float32); a=1.; t=0.
    for _ in range(oct): g=r.random((int(cy)+3,int(cx)+3)).astype(np.float32); o+=a*cv2.resize(g,(N,N),interpolation=cv2.INTER_CUBIC); t+=a; a*=fall; cx*=2.1; cy*=2.1
    o/=t; lo,hi=np.percentile(o[::4,::4],[2,98]); return np.clip((o-lo)/(hi-lo),0,1)
Y,X=np.mgrid[0:N,0:N].astype(np.float32); X=(X+.5)/N*W_; Y=(Y+.5)/N*H_
def runs(seed,groups):
    r=np.random.default_rng(seed); D=np.zeros((N,N),np.float32); T=np.zeros((N,N),np.float32)
    for u0,wid,top,ln,n in groups: # middle, how far to both sides, where it begins, how long at most, how many
        for i in range(n):
            q=r.normal(0,.42); x0=u0+q*wid; L=ln*np.exp(-(q*1.15)**2)*(.22+.78*r.random()**1.4); w=.007+.030*r.random()**2; a=.20+.46*r.random(); ph=r.random(3)*6.28
            y=np.clip((Y-top)/L,0,1.4); cx=x0+.010*np.sin(Y*2.1+ph[0])+.005*np.sin(Y*7.3+ph[1])+.0025*np.sin(Y*23+ph[2]); ww=w*(1.15-.55*np.clip(y,0,1)); d=np.abs(X-cx)/ww
            body=np.exp(-d*d*.8)*.62; rim=np.exp(-((d-1.25)/.30)**2)*.55; fade=(1-ss(.35,1.,y))*(Y>=top); tail=np.exp(-((y-.93)/.07)**2)*np.exp(-d*d)*.35 # the last drop dries where it stops
            D=1-(1-D)*(1-np.clip(a*(body*fade+rim*fade*.8+tail*(Y>=top)),0,.9))
        # where it comes out: a damp, spotted edge, soon gone
        e=np.exp(-((X-u0)/(wid*.95))**2)*np.exp(-np.maximum(Y-top,0)/.10)*(Y>=top); T=np.maximum(T,e); D=1-(1-D)*(1-.16*np.exp(-((X-u0)/(wid*.80))**4)*(1-ss(.2,.95,(Y-top)/ln))*(Y>=top))
    v=noise(r,150,5,3,.6); s=noise(r,26,22,4,.62); D*=.45+.85*v; D*=.60+.65*noise(r,9,5,3); mould=ss(.60,.86,s)*T; D=np.clip(D,0,.95); k=ss(.12,.75,D)[...,None]
    pale,dark=np.array([.79,.665,.47],np.float32),np.array([.40,.305,.205],np.float32); c=pale*(1-k)+dark*k; F=1-D[...,None]*(1-c)*1.12; return np.clip(F*(1-.55*mould[...,None]*np.array([.9,.95,1.])),.12,1)
# where the old columns stood, and how far they reached: there the plain wall comes from a picture without any
LAY={1:(11,[(1.27,.30,0,2.35,15)]),3:(13,[(2.12,.24,0,1.80,11),(2.62,.10,0,.9,4)]),4:(14,[(2.28,.27,0,2.25,13)]),5:(15,[(1.42,.30,0,2.05,14),(2.15,.36,0,2.25,17)]),7:(17,[(3.00,.27,0,2.0,13),(2.55,.10,0,.8,4)])}; CLEAN={1:0,3:2,4:6,5:0,7:2}
OLD={1:(.17,.43),3:(.40,.63),4:(.385,.68),5:(.165,.74),7:(.58,.86)}
def draw(k):
    a=im(f'gr/{k}'); c=im(f'gr/{CLEAN[k]}')[:,::-1]; u=(np.arange(512)+.5)/512; v=u[:,None]; x0,x1=OLD[k]
    # as bright as the wall on both sides of it, row by row
    side=lambda q,p:cv2.GaussianBlur(q[:,max(0,int((p-.022)*512)):int((p+.022)*512)].mean((1,2),keepdims=True)[:,:,0],(0,0),18)[...,None]; l,h=side(a,x0-.055)/side(c,x0-.055),side(a,x1+.055)/side(c,x1+.055); t=np.clip((u-x0+.05)/(x1-x0+.10),0,1)[None,:,None]; c=c*(l*(1-t)+h*t); m=(ss(x0-.065,x0+.005,u)*(1-ss(x1-.005,x1+.065,u)))[None]*(1-ss(.70,.80,v)); g=a*(1-m[...,None])+c*m[...,None]
    s,G=LAY[k]; F=runs(s,G); F=cv2.resize(F.astype(np.float32),(512,512),interpolation=cv2.INTER_AREA); return np.clip(g*np.sqrt(F)+.5,0,255).astype(np.uint8)
O={k:draw(k) for k in LAY}; cv2.imwrite('/tmp/streaks.png',np.hstack([np.clip((O[k].astype(np.float32)/180)**2*200,0,255).astype(np.uint8)[...,::-1] for k in O]))
if 'draw' in sys.argv: sys.exit()
import astc_encoder as ae; J=json.load(open(R+'x/1.json')); ctx=ae.ASTCContext(ae.ASTCConfig(ae.ASTCProfile.LDR,8,8,1,98.)); sw=ae.ASTCSwizzle.from_str('RGBA')
for k,g in O.items():
    f=io.BytesIO(); Image.fromarray(g).save(f,'WEBP',quality=92,method=6); P[f'gr/{k}']=b64(f.getvalue()); L=[np.dstack([g,np.full(g.shape[:2],255,np.uint8)])]; out=b''
    while max(L[-1].shape[:2])>1: q=L[-1]; L.append(cv2.resize(q,(max(1,q.shape[1]//2),max(1,q.shape[0]//2)),interpolation=cv2.INTER_AREA))
    for m in L: hh,ww=m.shape[:2]; out+=ctx.compress(ae.ASTCImage(ae.ASTCType.U8,ww,hh,1,np.ascontiguousarray(m).tobytes()),sw)
    assert len(out)==len(base64.b64decode(J[f'gr/{k}'])); J[f'gr/{k}']=b64(out)
for q,j in (('x/t1.json',P),('x/1.json',J)): json.dump(j,open(R+q,'w'),separators=(',',':')); print(q,len(open(R+q).read()))
