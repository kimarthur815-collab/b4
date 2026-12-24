# the printed and stained cloth of the ring
import numpy as np,cv2,math
from PIL import Image,ImageDraw,ImageFont
rng=np.random.default_rng(5); K='/home/claude/box/fonts/bhs.ttf'; L='/home/claude/box/fonts/bhs_l.ttf'; O='/home/claude/work/fonts/over800.ttf'
def noise(n,cells,seed=0,oct=4,wrap=True):
    r=np.random.default_rng(seed); o=np.zeros((n,n),np.float32); a=1.
    for k in range(oct):
        c=cells*2**k; g=r.random((c,c),dtype=np.float32); g=np.pad(g,2,mode='wrap'); z=cv2.resize(g,None,fx=n/c,fy=n/c,interpolation=cv2.INTER_CUBIC); s=int(2*n/c); o+=a*z[s:s+n,s:s+n]; a*=.5
    o-=o.min(); return o/o.max()
def text(size,items):
    im=Image.new('L',(size[0]*2,size[1]*2),0); d=ImageDraw.Draw(im)
    for t,x,y,h,font,anc in items: d.text((x*2,y*2),t,font=ImageFont.truetype(font,int(h*2)),fill=255,anchor=anc)
    return np.asarray(im.resize(size,Image.LANCZOS)).astype(np.float32)/255
def mixed(size,parts,x,y,h,gap=.0,fit=.90):
    wide=sum(ImageDraw.Draw(Image.new('L',(8,8))).textlength(t,font=ImageFont.truetype(K if any('\uac00'<=c<='\ud7a3' for c in t) else L,int(h))) for t in parts); h=h*min(1,fit*size[0]/wide)
    # latin and korean in one line
    im=Image.new('L',(size[0]*2,size[1]*2),0); d=ImageDraw.Draw(im); w=0; W=[]
    for t in parts:
        f=ImageFont.truetype(K if any('\uac00'<=c<='\ud7a3' for c in t) else L,int(h*2)); W.append((t,f,d.textlength(t,font=f))); w+=W[-1][2]+gap*h*2
    c=x*2-w/2
    for t,f,l in W: d.text((c,y*2),t,font=f,fill=255,anchor='ls'); c+=l+gap*h*2
    return np.asarray(im.resize(size,Image.LANCZOS)).astype(np.float32)/255
S=2048; m=S/7.3
# ---- the canvas
base=np.array([.560,.585,.610],np.float32); C=np.ones((S,S,3),np.float32)*base; big=noise(S,5,1,5); mid=noise(S,22,2,4); fine=noise(S,180,3,2)
C*=(.86+.20*big+.10*(mid-.5)+.07*(fine-.5))[...,None]; C[...,2]*=1-.05*big
# circle and letters in dark blue paint, worn where feet have been
yy,xx=np.mgrid[0:S,0:S].astype(np.float32); r=np.hypot(xx-S/2,yy-S/2)/m; edge=lambda d:np.clip(d*m+.5,0,1)
ink=np.maximum(edge(1.30-r)*edge(r-1.235),edge(1.205-r)*edge(r-1.185)); ink=np.maximum(ink,text((S,S),[('B4',S/2,S/2+.035*m,1.28*m,O,'mm')]))
def curved(t,rad,h,top):
    w=int(2.9*rad*m*2); hh=int(h*m*2.2); parts=t.split(' '); strip=mixed((w,hh),[p+' ' for p in parts],w/2,hh*.80,h*m); a=np.arctan2(yy-S/2,xx-S/2)
    if top: u=(a+np.pi/2+np.pi)%(2*np.pi)-np.pi; X=(u*rad*m+w/2); Y=hh*.80-(r-rad)*m
    else: u=-((a-np.pi/2+np.pi)%(2*np.pi)-np.pi); X=(u*rad*m+w/2); Y=hh*.80+(r-rad-h*.74)*m
    o=cv2.remap(strip,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR,borderValue=0); return np.where(np.abs(u)<1.45,o,0)
ink=np.maximum(ink,curved('지하 4층 특설 링',1.42,.27,True)); ink=np.maximum(ink,curved('한풀이 챔피언 결정전',1.42,.24,False))
wear=np.clip((noise(S,34,4,5)-.60)*5.5,0,1)*.75+np.clip((noise(S,9,5,3)-.55)*2,0,1)*.28; ink=ink*(1-np.clip(wear,0,.93)); C=C*(1-ink[...,None])+np.array([.030,.040,.085],np.float32)*ink[...,None]
# seams of the three lengths it is sewn from
for x in (S*.335,S*.668): d=np.abs(xx-x-2*np.sin(yy/210)); C*=(1-.34*np.exp(-(d/1.7)**2)-.10*np.exp(-((d-7)/2.)**2)*((yy%14)<8))[...,None]; C*=(1-.07*np.exp(-(d/26)**2))[...,None]
# feet that were dragged across it
D=np.zeros((S,S),np.float32)
for k in range(4200):
    q=rng.random(); R=min(abs(rng.normal(0,1.30)),3.0); a=rng.random()*6.283; x,y=S/2+R*m*math.cos(a),S/2+R*m*math.sin(a); g=rng.random()*6.283; p=[]
    if q<.30: # a shoe that turned on its ball
        rr=rng.uniform(.045,.13)*m; b=rng.uniform(.5,1.9)
        for i in range(12): t=i/11; p.append((x+rr*math.cos(g+b*t),y+rr*math.sin(g+b*t)))
    else:
        l=rng.uniform(.02,.17)*m; b=rng.normal(0,.25)
        for i in range(9): t=i/8; p.append((x+l*t*math.cos(g+b*t),y+l*t*math.sin(g+b*t)))
    w=int(rng.uniform(3,19)); x0,y0,x1,y1=[int(v) for v in (min(c[0] for c in p)-20,min(c[1] for c in p)-20,max(c[0] for c in p)+20,max(c[1] for c in p)+20)]; x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,S),min(y1,S)
    if x1-x0<4 or y1-y0<4: continue
    t=np.zeros((y1-y0,x1-x0),np.float32); cv2.polylines(t,[np.array([(c[0]-x0,c[1]-y0) for c in p],np.float32).round().astype(np.int32)],False,1.,w,cv2.LINE_AA); t=cv2.GaussianBlur(t,(0,0),rng.uniform(1.6,5.5)); D[y0:y1,x0:x1]=1-(1-D[y0:y1,x0:x1])*(1-t*rng.uniform(.015,.10))
D*=.25+1.1*np.clip(noise(S,130,11,3)*1.6-.3,0,1); C*=(1-D[...,None]*np.array([.80,.82,.86]))
# what does not wash out any more
B=np.zeros((S,S),np.float32)
def drop(x,y,rad,k):
    x0,y0=int(x-rad*3),int(y-rad*3); n=int(rad*6)+1
    if x0<0 or y0<0 or x0+n>S or y0+n>S: return
    Y,X=np.mgrid[0:n,0:n].astype(np.float32); a=np.arctan2(Y-n/2,X-n/2); q=np.hypot(X-n/2,Y-n/2)/rad; s=1+.045*np.sin(a*3+k*9)+.025*np.sin(a*7+k*31); f=np.clip((s-q)*rad*.8+.5,0,1)*(.55+.45*np.clip(q/s,0,1)**3); B[y0:y0+n,x0:x0+n]=np.maximum(B[y0:y0+n,x0:x0+n],f*k)
for cx,cy,sp,n in ((-1.9,1.75,.42,70),(1.1,.55,.50,60),(.2,-1.9,.35,36),(2.1,-2.2,.5,40)):
    for k in range(n): d=abs(rng.normal(0,sp)); a=rng.random()*6.283; drop(S/2+(cx+d*math.cos(a))*m,S/2+(cy+d*math.sin(a))*m,rng.pareto(2.2)*1.6+1.2 if rng.random()<.93 else rng.uniform(8,17),rng.uniform(.35,.95))
sm=np.zeros((S,S),np.float32)
for k in range(26): x,y=S/2+(-1.75+rng.normal(0,.16))*m,S/2+(1.62+rng.normal(0,.13))*m; cv2.line(sm,(int(x),int(y)),(int(x+rng.uniform(.15,.62)*m),int(y-rng.uniform(.02,.30)*m)),1.,int(rng.uniform(1,6)),cv2.LINE_AA)
sm=cv2.GaussianBlur(sm,(0,0),2.2)*np.clip(noise(S,60,8,3)*1.5-.35,0,1); B=np.maximum(cv2.GaussianBlur(B,(0,0),.7),sm*.62); C=C*(1-B[...,None]*np.array([.62,.90,.93]))
C*=(1-.18*np.clip((np.maximum(np.abs(xx-S/2),np.abs(yy-S/2))/m-3.05)/.5,0,1)*(.5+mid))[...,None]
rough=np.clip(.80-.25*ink-.20*B+.10*(fine-.5),0,1); np.save('t0.npy',np.dstack([np.sqrt(np.clip(C,0,1)),rough]).astype(np.float32))
# ---- printed cloth
T=np.zeros((S,S,3),np.float32); H=512
def cloth(y0,y1,x0,x1,col,layers,seed,dirt=.5):
    h,w=y1-y0,x1-x0; n=noise(S,7,seed,5)[:h,:w]; f=noise(S,90,seed+1,3)[:h,:w]; c=np.ones((h,w,3),np.float32)*np.array(col,np.float32)*(.80+.30*n)[...,None]
    for a,k in layers: a=a*(1-np.clip((f-.70)*4,0,.8)); c=c*(1-a[...,None])+np.array(k,np.float32)*a[...,None]
    weave=.965+.035*np.sin(np.arange(w)*2.1)[None]*np.sin(np.arange(h)*2.1)[:,None]; g=np.linspace(0,1,h)[:,None]; c*=(weave*(1-dirt*.55*g**3*(.4+n))*(1-dirt*.25*f*n))[...,None]; c=c*(1-dirt*.12)+dirt*.12*np.array([.16,.14,.11])*c.mean(); T[y0:y1,x0:x1]=c
W=(2048,H); a=mixed(W,['지하 ','4','층 특설 링'],1024,H*.685,214,.02,.58); s=text(W,[('B4',222,H*.505,262,O,'mm'),('B4',1826,H*.505,262,O,'mm')]); st=np.zeros((H,2048),np.float32); st[34:48]=1; st[H-62:H-48]=1
cloth(0,H,0,2048,(.120,.0085,.0095),[(st,(.58,.44,.16)),(a,(.66,.64,.58)),(s,(.66,.64,.58))],21,.9)
def ad(row,half,bg,fg,main,sub,fg2=None,bar=None,seed=0):
    h=384; w=1024; y0=512+row*h; x0=half*w; L_=[]
    if bar: b=np.zeros((h,w),np.float32); b[int(h*.70):]=1; L_.append((b,bar))
    L_.append((mixed((w,h),main,w/2,h*.545,142),fg)); L_.append((mixed((w,h),sub,w/2,h*.885,60),fg2 or fg)); cloth(y0,y0+h,x0,x0+w,bg,L_,seed+row*2+half,.8)
WH,YE,RE,BL,BK,GR=(.62,.61,.57),(.66,.46,.05),(.42,.018,.014),(.020,.055,.30),(.025,.025,.027),(.03,.17,.075)
ad(0,0,YE,RE,['야간 경비원 급구'],['지하 ','4','층 근무 / 나가신 분 없음'],BK,seed=30); ad(0,1,WH,BL,['젖은 미용실'],['안 말려 드립니다'],WH,BL,seed=31)
ad(1,0,GR,WH,['덮개 세탁소'],['흰 천만 받습니다'],YE,seed=33); ad(1,1,WH,RE,['큰 옷 전문 긴옷나라'],['팔 길이 재지 않습니다'],WH,RE,seed=35)
ad(2,0,BL,WH,['무릎 정형외과'],['기어 오셔도 됩니다'],YE,seed=37); ad(2,1,YE,BK,['한 상담 ','24','시'],['전화는 저희가 겁니다'],RE,seed=39)
ad(3,0,WH,GR,['관침대 백화점'],['한번 누우면 못 일어나는 편안함'],WH,GR,seed=41); ad(3,1,RE,WH,['B4',' 월 정기 주차'],['출차는 안 됩니다'],YE,seed=43)
al=np.ones((S,S),np.float32)*.82; np.save('t1.npy',np.dstack([np.sqrt(np.clip(T,0,1)),al]).astype(np.float32))
for k in (0,1): im=(np.load(f't{k}.npy')[...,:3]*255).round().astype(np.uint8); cv2.imwrite(f'see{k}.jpg',cv2.resize(im[...,::-1],(1100,1100),interpolation=cv2.INTER_AREA),[1,90])
