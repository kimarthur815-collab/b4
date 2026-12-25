# from the seven pictures to what the scene needs: one body for each way of standing, a face for every mood, eyes that close, a mouth that talks
import cv2,numpy as np,pickle
from key import key
from clean import clean
from scipy.interpolate import PchipInterpolator as Curve
lum=lambda c:c[...,0]*.30+c[...,1]*.59+c[...,2]*.11
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def poly(shape,pts,soft=0):
    m=np.zeros(shape[:2],np.float32); cv2.fillPoly(m,[np.int32(np.array(pts)*16)],1,cv2.LINE_AA,4); return G(m,soft) if soft else m
def ramp(X,Y): X,Y=np.array(X),np.array(Y); return lambda L:np.stack([np.interp(L,X,Y[:,c]) for c in range(3)],-1).astype(np.float32)
# living skin in the light of a wet evening; white cloth and black hair in the same light
skin=ramp([0,.08,.20,.35,.50,.667,.829,.885,.94,1],[[0,0,0],[.098,.072,.082],[.262,.192,.203],[.458,.342,.350],[.622,.492,.492],[.760,.636,.625],[.908,.812,.794],[.945,.863,.845],[.975,.927,.912],[1,.984,.973]])
cloth=ramp([0,.06,.16,.40,.62,.80,.93,1],[[0,0,0],[.060,.054,.070],[.156,.146,.174],[.388,.376,.422],[.606,.596,.640],[.792,.784,.810],[.930,.924,.934],[1,1,1]])
SK=Curve([0,.028,.060,.12,.20,.27,.315,.37,.45,.60,1],[0,.042,.105,.275,.535,.70,.785,.843,.900,.965,1]); CL=Curve([0,.028,.060,.12,.20,.28,.335,.40,.50,1],[0,.055,.115,.245,.465,.685,.80,.880,.945,1])
FACE_T=[(545,170),(600,165),(640,215),(700,280),(716,330),(714,400),(700,455),(668,515),(650,530),(600,522),(545,500),(500,470),(478,425),(472,380),(486,330),(530,240)]; NECK_T=[(552,500),(655,525),(692,500),(701,600),(703,661),(678,730),(647,802),(636,798),(599,730),(562,661),(552,620)]
# shadows and scratches below the eyes: they belong to the dead one
UNDER=dict(wide=[[(505,421),(520,420),(541,411),(558,400),(561,372),(574,374),(573,398),(552,421),(532,437),(515,444),(507,432)],[(638,357),(660,356),(680,348),(688,344),(688,356),(678,367),(660,371),(640,368)]],
 hurt=[[(512,436),(527,432),(547,422),(562,408),(574,402),(574,419),(556,438),(536,454),(522,458),(513,447)],[(632,377),(655,374),(678,366),(690,360),(690,372),(680,385),(660,391),(636,386)]],
 shut=[[(513,432),(531,426),(551,414),(566,407),(576,415),(560,433),(542,452),(528,461),(515,447)],[(650,375),(672,370),(688,364),(690,378),(684,387),(670,389),(652,383)]],
 odd=[[(505,418),(530,412),(552,400),(572,384),(580,400),(560,424),(536,440),(514,440)],[(630,354),(655,350),(682,340),(704,326),(706,350),(686,366),(658,372),(634,366)]])
# light in the eyes: (x, y, size, strength); and the lower half of the iris a little clearer: (x,y,rx,ry,angle,strength)
SPARK=dict(wide=[(537,377,2.7,1),(526,397,1.5,.55),(669,317,2.5,1),(659,337,1.4,.5)],hurt=[(539,403,1.9,.9),(676,346,1.8,.85)],shy=[(549,391,1.9,.9),(686,331,1.7,.8)])
IRIS=dict(wide=[(530,397,17,11,-20,.36),(663,336,15,10,-22,.36)],hurt=[(530,413,17,6,-20,.30),(668,356,16,6,-20,.30)],shy=[(540,402,13,6,-20,.26),(682,343,11,6,-20,.24)])
def leaning(n):
    """one of those who lean: living colours"""
    F,al,_=key(n); F=clean(F,al); H,W=al.shape; L=lum(F); sk=np.maximum(poly(F.shape,FACE_T,5),poly(F.shape,NECK_T,5)); lit=((L>.255)&(sk>.6)).astype(np.float32); cast=np.median(F[210:300,565:600].reshape(-1,3),0); cast=cast/lum(cast); even=G(L*lit,13)/np.maximum(G(lit,13),1e-3); res=F-L[...,None]*cast
    for p in UNDER.get(n,()): m=poly(F.shape,p,3.4)*ss(.115,.185,L)*.95; L=L+(np.maximum(even,L)-L)*m; res*=(1-m)[...,None]
    # the neck was hatched with a pen: calmer
    nk=poly(F.shape,[(560,505),(650,530),(676,520),(676,640),(640,660),(585,640),(562,580)],8)*ss(.09,.13,L); L=L+(cv2.bilateralFilter(L.astype(np.float32),9,.055,5)-L)*nk
    a=skin(SK(L))*np.array([.995,.972,.966]); b=cloth(CL(L)); o=b*(1-sk[...,None])+a*sk[...,None]+res*(2.0-1.5*poly(F.shape,NECK_T,8)*(1-poly(F.shape,FACE_T,5)))[...,None]*(ss(.05,.12,L)*sk)[...,None]
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    for x,y,rx,ry,an,v in IRIS.get(n,()): c,s=np.cos(np.radians(an)),np.sin(np.radians(an)); u=((xx-x)*c+(yy-y)*s)/rx; w=(-(xx-x)*s+(yy-y)*c)/ry; m=np.clip(1.25-np.sqrt(u*u+w*w),0,1)**1.2*v*(1-ss(.17,.24,L)); o=o+(np.array([.60,.66,.74])-o)*m[...,None]*ss(.02,.09,L)[...,None]
    for x,y,r,v in SPARK.get(n,()): d=np.hypot(xx-x,yy-y); m=np.clip(r+.7-d,0,1)*v+np.exp(-(d/(r*2.6))**2)*.22*v; o=o+(1-o)*np.clip(m,0,1)[...,None]
    o=np.clip(o,0,1).astype(np.float32)
    if n=='wide': k=np.uint8(poly(F.shape,[(642,455),(648,454.5),(649,459),(646,462.5),(641.5,462)])>.4)*255; h=cv2.inpaint(np.uint8(o*255+.5),k,3,cv2.INPAINT_TELEA); w=G(k.astype(np.float32)/255,.7)[...,None]; o=o*(1-w)+h/255*w  # a bubble in the corner of her mouth
    return o.astype(np.float32),al.astype(np.float32),sk
FACE_F=[(470,150),(590,150),(640,215),(648,330),(632,400),(612,450),(480,452),(430,400),(412,330),(420,230)]; NECK_F=[(484,430),(606,430),(611,480),(618,505),(642,545),(622,602),(590,662),(553,718),(530,672),(497,612),(474,548),(480,500)]
def upright():
    """the first one, who stands straight"""
    F,al,_=key('calm'); F=clean(F,al,.55,.012); L=lum(F); sk=np.maximum(poly(F.shape,FACE_F,4),poly(F.shape,NECK_F,4)); a=Curve([0,.06,.20,.45,.60,.705,.80,.90,1],[0,.050,.215,.555,.745,.862,.925,.97,1])(L); b=Curve([0,.06,.10,.20,.35,.50,.62,.75,.90,1],[0,.054,.105,.225,.465,.700,.832,.915,.975,1])(L); own=F/np.maximum(L,.02)[...,None]; base=np.array([1.075,.965,.96]); res=(own-base)*L[...,None]*(1-.55*poly(F.shape,NECK_F,8))[...,None]
    # rain has made the shirt thin; here it is simply white cloth
    return np.clip(cloth(b)*(1-sk[...,None])+(skin(a)+res*1.25*ss(.10,.25,L)[...,None])*sk[...,None],0,1).astype(np.float32),al.astype(np.float32),sk
# ---------- every leaning face laid exactly over that of the shy one
HOLE=[[(486,345),(596,330),(600,440),(500,470),(484,430)],[(624,290),(716,270),(716,380),(630,395)],[(585,440),(680,430),(684,500),(590,510)]]
def fit(n,to='shy'):
    A,B=[np.clip(lum(key(k)[0])/.33,0,1).astype(np.float32) for k in(to,n)]; m=poly(A.shape,[(470,150),(735,150),(745,470),(660,545),(560,535),(462,480)]); 
    for h in HOLE: m*=1-poly(A.shape,h)
    M=np.eye(2,3,dtype=np.float32); A,B=G(A,1.6),G(B,1.6); c,M=cv2.findTransformECC(A,B,M,cv2.MOTION_EUCLIDEAN,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,300,1e-6),(m*255).astype(np.uint8),5); print(n,'fits',round(float(c),4),np.round(M,3).tolist()); return M
PATCH=[(548,146),(600,136),(652,168),(716,250),(742,330),(738,420),(714,482),(680,534),(640,562),(590,554),(530,522),(470,480),(448,420),(452,340),(476,290),(505,206)]
def warp(a,M,size,inv=True): return cv2.warpAffine(a,M,size,flags=cv2.INTER_CUBIC|(cv2.WARP_INVERSE_MAP if inv else 0),borderMode=cv2.BORDER_REPLICATE)
# ---------- the light of the street on her: warm on the edges that turn to the lamps, grey sky on the others, darker towards the ground
def finish(o,al,u=1.0,warm=1.0):
    H,W=al.shape; sh=lambda x,y:cv2.warpAffine(al,np.float32([[1,0,-x*u],[0,1,y*u]]),(W,H)); n=cv2.resize(np.random.default_rng(4).random((H//24+2,W//40+2)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    e=G(np.clip(al-sh(5,4),0,1),1.0*u)*al*(.55+.6*n); g=np.clip(al-G(sh(20,12),8*u),0,1)*.30*al; c=G(np.clip(al-sh(-4,2.4),0,1),.9*u)*al*.40; y=np.arange(H)[:,None,None]/u; d=1-.30*ss(880,1440,y); o=o*d*np.array([.988,.964,.985]); L=lum(o)[...,None]
    side=ss(.30,.72,np.arange(W)/W)[None,:]; o=1-(1-o)*(1-np.clip(e*.70*(.25+.75*side)+g*side,0,1)[...,None]*np.array([1.0,.76,.52])*warm); o=1-(1-o)*(1-c[...,None]*np.array([.50,.62,.90])*(.35+.65*warm)); return np.clip(o,0,1).astype(np.float32)
def level(P,B,m,s=12):
    """a piece of one face takes on the light and the blush of the other"""
    lit=((lum(P)>.62)&(lum(B)>.62)).astype(np.float32)[...,None]; f=lambda a:G(a*lit,s)/np.maximum(G(lit[...,0],s)[...,None],2e-2); k=np.clip(f(B)/np.maximum(f(P),.05),.7,1.35); w=np.clip(G(lit[...,0],s)*4,0,1)[...,None]; return np.clip(P*(k*w+1-w),0,1)
WIDER=[(576,478),(590,440),(640,418),(682,416),(694,446),(682,488),(646,512),(600,514),(578,500)]; MOUTH=[(596,470),(608,446),(640,434),(668,440),(676,462),(664,486),(636,502),(606,502),(594,488)]; LIDS=[[(488,372),(512,356),(560,352),(588,372),(588,404),(566,430),(530,446),(500,440),(486,414)],[(626,346),(646,318),(690,304),(716,310),(716,352),(696,376),(660,386),(630,376)]]
LIDS_W=[[(484,360),(510,336),(562,334),(594,358),(592,404),(566,430),(530,446),(500,440),(482,414)],[(618,332),(640,296),(690,280),(722,292),(722,350),(698,376),(660,386),(624,374)]] # eyes torn open need more lid
# the eyes of the upright one: where the upper lashes are, and where they come to lie when she closes them
SHUT_F=[dict(side=lambda x:ss(431,442,x),u=[(422,305),(426,303),(434,296),(444,292),(455,289),(466,288),(475,290),(483,295),(490,301),(498,308.5)],c=[(422,305.5),(426,308),(434,313.5),(444,317.5),(455,318.5),(466,316),(475,312.5),(483,309.5),(490,307.5),(498,308.5)],tips=[(435.5,440,11),(444.6,446,9),(449,453.6,21),(454.4,456.8,13),(458.6,463.2,25),(472,475.4,17)]),
 dict(side=lambda x:1-ss(602,613,x),u=[(550,291),(553,288),(558,280),(564,272.5),(572,266),(580,263),(590,262),(600,264),(608,267),(614,270),(621,271)],c=[(550,291),(553,290),(558,291),(564,292),(572,292.2),(580,291.6),(590,290),(600,287),(608,283),(614,278),(621,271.5)],tips=[(563.8,566.2,15),(570.6,571.8,9),(576.4,580.2,24),(581,582.8,13),(586.8,591.2,22),(595,597.6,15),(602,606.5,13)])]
def fine(shape,pts):
    m=np.zeros((shape[0]*4,shape[1]*4),np.uint8); cv2.fillPoly(m,[np.int32(np.array(pts)*64)],255,cv2.LINE_AA,4); return cv2.resize(m,(shape[1],shape[0]),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def close(o,far=1.0):
    """the upper lid comes down over the eye, with its lashes; the tips of the hair above hang in front of it"""
    H,W=o.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); m=np.zeros((H,W),np.float32); q=o.copy(); cheek=np.median(o[325:345,470:500].reshape(-1,3),0)
    for e in SHUT_F:
        x=np.arange(W).astype(np.float32); x0,x1=e['u'][0][0],e['u'][-1][0]; f=lambda P:np.interp(x,np.arange(x0,x1+1),Curve(*zip(*P))(np.arange(x0,x1+1))).astype(np.float32); u=f(e['u']); c=u+(f(e['c'])-u)*far; d=(c-u)[None,:]; on=((x>=x0)&(x<=x1))[None,:]; t0=(u-8.5)[None,:]; top=np.maximum(c-3.5,u-8)[None,:]
        z=o[int(u.min())-14:int(u.min())-2,x0+14:x1-14].reshape(-1,3); z=z[lum(z)>.55]; dim=np.median(z,0); k=ss(0,1,(yy-t0)/np.maximum(top-t0,1))[...,None]; k=.30*k; A=dim*(1-k)+cheek*k
        for a0,b0,l in e['tips']: # the tips of the hair above
            mid=(a0+b0)/2; ys=u[int(mid)]-10.5; n=np.linspace(0,1,15); hy=ys+l*(.7+.3*far)*n; cx=mid-(mid-(x0+x1)/2)*.12*n+np.sin(n*np.pi)*.6; ha=(b0-a0)/2*np.sqrt(np.clip(1-n**1.5,0,1)); hm=fine(o.shape,list(zip(cx-ha,hy))+list(zip(cx+ha,hy))[::-1])[...,None]; A=A*(1-hm)+np.array([.082,.066,.074])*hm
        B=cv2.remap(o,xx,(yy-d).astype(np.float32),cv2.INTER_CUBIC); b=ss(-1,1.2,yy-top)[...,None]; w=ss(0,4,d)*on; a=(ss(0,3,yy-t0)*(1-ss(-.6,1.0,yy-(c[None,:]+2.4)))*w*np.maximum(b[...,0],e['side'](x)[None,:]))[...,None]; q=q*(1-a)+(A*(1-b)+B*b)*a; m=np.maximum(m,a[...,0])
    return np.clip(q,0,1).astype(np.float32),m
MOUTH_F=[(500,386),(510,370),(538,364),(566,366),(574,378),(566,394),(540,404),(512,402)]
def sim(p0,p1,q0,q1):
    a,b=np.subtract(p1,p0).astype(float),np.subtract(q1,q0).astype(float); z=complex(*b)/complex(*a); M=np.array([[z.real,-z.imag,0],[z.imag,z.real,0]]); M[:,2]=np.array(q0)-M[:,:2]@np.array(p0); return M.astype(np.float32)
def straight(A):
    """the upright one closes her eyes and talks as well: with the lids and the lips of the other pictures, turned to her"""
    o,al,_=upright(); H,W=al.shape; e,m=close(o); lf=poly((H,W),[(416,262),(500,262),(504,330),(416,332)],2)+poly((H,W),[(545,240),(624,240),(626,302),(545,304)],2); lf=np.minimum(lf,1)[...,None]; mf=poly((H,W),MOUTH_F,3.4)[...,None]; put=lambda P,m:o*(1-m)+level(np.clip(P,0,1),o,m,9)*m
    t=np.radians(-9.7+20.8); k=.86; mo=lambda n,c:warp(A[n],np.float32([[k*np.cos(t),-k*np.sin(t),0],[k*np.sin(t),k*np.cos(t),0]])+np.float32([[0,0,537-k*(np.cos(t)*c[0]-np.sin(t)*c[1])],[0,0,382-k*(np.sin(t)*c[0]+np.cos(t)*c[1])]]),(W,H),False)
    return o,al,dict(half_lid=(close(o,.5)[0],lf),lid=(e,lf),half=(put(mo('hurt',(628,476)),mf),mf),open=(put(mo('wide',(631,472)),mf),mf))
def dead(n):
    """as the pictures came: dark, with nothing in the eyes. only a little more light, like in the picture behind the second wrong answer"""
    F,al,_=key(n); F=clean(F,al); o=np.power(np.clip(F*1.36,0,1),.95); L=lum(o)[...,None]; return np.clip(L+(o-L)*.80*np.array([1.0,1.0,1.04]),0,1).astype(np.float32)
def cold(o,al,u=1.0):
    """no lamp is lit any more: a little of the sky on her edges, and the ground is dark"""
    H,W=al.shape; sh=lambda x,y:cv2.warpAffine(al,np.float32([[1,0,x*u],[0,1,y*u]]),(W,H)); c=G(np.clip(al-sh(4,2.6),0,1),1.0*u)*al+.55*G(np.clip(al-sh(-3.4,2.6),0,1),1.0*u)*al; y=np.arange(H)[:,None,None]/u; o=o*(1-.42*ss(760,1440,y))*np.array([.95,.985,1.06]); return np.clip(1-(1-o)*(1-np.clip(c*.42,0,1)[...,None]*np.array([.52,.66,.92])),0,1).astype(np.float32)
def main():
    T={n:leaning(n) for n in('shy','happy','wide','hurt','shut','odd')}; W,H=1086,1448; al=T['shy'][1]; E={'shy':T['shy'][0]}
    for n in('happy','wide','hurt','shut','odd'): E[n]=np.clip(warp(T[n][0],fit(n),(W,H)),0,1)
    pm=poly((H,W),PATCH,6)[...,None]; mm=poly((H,W),MOUTH,4.5)[...,None]; lm=np.maximum(*[poly((H,W),p,5) for p in LIDS])[...,None]; lw=np.maximum(*[poly((H,W),p,5) for p in LIDS_W])[...,None]; full=lambda n:E['shy']*(1-pm)+E[n]*pm
    A={n:full(n) for n in E}; mix=lambda a,b,m:a*(1-m)+level(b,a,m)*m
    # a quiet smile: her shy eyes, less red in the cheeks, the lips closed
    s=A['shy']; k=lum(s)[...,None]; ck=poly((H,W),[(500,430),(560,400),(640,380),(712,350),(712,430),(650,470),(560,490),(505,470)],14)[...,None]*ss(.55,.75,k); own=np.array([1.085,.985,.968]); q=s*(1-ck*.55)+np.clip(k*own,0,1)*ck*.55; A['smile']=mix(q,A['odd'],mm)
    return A,al,pm,mm,lm,lw,mix
def night():
    """the same three for one wrong answer: she smiles, she is hurt, she stares"""
    W,H=1086,1448; pm=poly((H,W),PATCH,6)[...,None]; B=dead('shy'); return {n:B*(1-pm)+np.clip(warp(dead(n),fit(n),(W,H)),0,1)*pm for n in('odd','hurt','wide')}
if __name__=='__main__':
    A,al,pm,mm,lm,lw,mix=main(); u,ua,P=straight(A); N=night(); pickle.dump((A,al,pm,mm,lm,lw,u,ua,P,N),open('all.pkl','wb')); B=np.array([86,84,116])/255; V=[]
    show=lambda o,a,b:V.append(cv2.resize((o*a[...,None]+B*(1-a[...,None]))[b[1]:b[1]+b[3],b[0]:b[0]+b[2]].astype(np.float32),(620,775),interpolation=cv2.INTER_CUBIC)); q=(405,170,248,310)
    show(u,ua,q); [show(P[k][0],ua,q) for k in('lid','half','open')]; show(mix(A['wide'],A['shut'],lw),al,(440,170,300,375)); show(A['wide'],al,(440,170,300,375)); show(A['happy'],al,(440,170,300,375)); show(A['shy'],al,(440,170,300,375))
    cv2.imwrite('look.jpg',np.clip(np.vstack([np.hstack(V[:4]),np.hstack(V[4:8])])*255,0,255)[:,:,::-1].astype(np.uint8),[1,92])
