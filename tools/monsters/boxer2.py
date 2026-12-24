# the fighter in the hood: black where a face should be, dark wine satin, old wraps, and on his back what he was and what they called him
import boxer1; from paint import *; import pickle,json; from PIL import Image,ImageDraw,ImageFont,ImageFilter
def back(w=900,h=560):
    # letters sewn on his back, and what somebody sprayed across them. red: how much of the letters is there, green: the spray
    a=Image.new('L',(w,h),0); d=ImageDraw.Draw(a); f=ImageFont.truetype('/home/claude/box/fonts/bhs.ttf',205); s='챔피언'; x=(w-sum(d.textlength(c,font=f) for c in s)-40)/2
    for i,c in enumerate(s):
        g=Image.new('L',(300,320),0); ImageDraw.Draw(g).text((150,160),c,font=f,fill=255,anchor='mm'); g=g.rotate((1-i)*7,resample=Image.BICUBIC); a.paste(Image.new('L',g.size,255),(int(x+i*(d.textlength(c,font=f)+20)-40),int(h*.25-160+abs(i-1)*22)),g)
    A=np.asarray(a,np.float32)/255; r=np.random.default_rng(5); n=cv2.resize(r.random((h//6,w//6)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); n2=cv2.resize(r.random((h//40,w//40)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); A=A*(ss(.18,.30,n*.45+n2*.55)); 
    b=np.zeros((h,w),np.float32); P=lambda *q:[(int(u*w),int(v*h)) for u,v in q]; T=[]
    # 가짜, by hand with a can
    T+= [P((.20,.30),(.335,.28),(.30,.45),(.215,.66)),P((.415,.20),(.425,.50),(.42,.80)),P((.42,.46),(.49,.45))]
    T+= [P((.555,.33),(.655,.31),(.61,.46),(.545,.62)),P((.61,.45),(.655,.60)),P((.665,.32),(.755,.30),(.715,.45),(.655,.62)),P((.715,.44),(.765,.60)),P((.83,.19),(.838,.50),(.832,.82)),P((.835,.47),(.905,.46))]
    for q in T:
        t=np.linspace(0,1,60); p=np.array(q,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; L/=L[-1]; c=np.stack([np.interp(t,L,p[:,k]) for k in(0,1)],1); c=c*[1.12,.80]+[-w*.06,h*.23]; c=cv2.GaussianBlur(c.astype(np.float32),(1,9),2.2); c+=r.normal(0,1.2,c.shape)
        for k in range(len(c)-1): cv2.line(b,tuple(int(v) for v in c[k]),tuple(int(v) for v in c[k+1]),1.,int(15+3*np.sin(k*.4)),cv2.LINE_AA)
        if r.random()<.75: k=r.integers(20,58); x0,y0=c[k]; l=r.uniform(40,130); cv2.line(b,(int(x0),int(y0)),(int(x0+2),int(y0+l)),1.,4,cv2.LINE_AA); cv2.circle(b,(int(x0+2),int(y0+l)),4,1.,-1,cv2.LINE_AA)
    s=cv2.GaussianBlur(b,(0,0),2.2); m=cv2.GaussianBlur(b,(0,0),13); dots=(r.random((h,w))<m*.30).astype(np.float32); s=np.clip(np.maximum(s*1.15,cv2.GaussianBlur(dots,(0,0),.8)*.8+m*.25),0,1); return np.dstack([A,s])
def boxer(P):
    bk=back(); cv2.imwrite('/tmp/back.jpg',(np.dstack([bk[...,1]*0,bk[...,1],bk[...,0]])*255).astype(np.uint8))
    for part,p in enumerate(P):
        c,q,ao,wn=p['col'].copy(),p['pos'],p['ao'],nz(p['wn']); y=q[...,1]; L=lum(c)[...,0]; n1=noise(q,26,21); n2=noise(q,90,22); n3=noise(q,9,23); red=(c[...,2]>c[...,0]*2.6)&(c[...,2]>c[...,1]*3.4)&(L>14); red=cv2.medianBlur(red.astype(np.uint8),5)>0
        hand=(np.abs(q[...,2])>.355)&(y>.55)&~red&(L>58); hand=cv2.morphologyEx(hand.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9)))>0; sock=(y<.23)&(y>.10)&(L>110)&~red; skin=~red&~hand&~sock&(L>70)&(y>.74); boot=(y<.17)&~sock&~red
        robe=np.array([15,10,60],np.float32)*(1.02+.34*(n1[...,None]-.5)+.20*(np.clip(L/42.,.35,1.7)[...,None]-1)); wornk=ss(.35,.80,noise(q,300,31,2))*ss(.80,1.,ao); robe=mixc(robe,robe*1.35+[5,5,8],wornk*.30); st=ss(.56,.80,n3); robe=mixc(robe,robe*np.array([.50,.46,.42]),st*.75); dust=ss(.42,.26,y)*ss(.35,.75,n1); robe=mixc(robe,(52,56,62),dust*.34)
        trim=np.array([21,19,20],np.float32)*(.85+.5*(n1[...,None]-.4)); trim=mixc(trim,trim*1.9,ss(.60,.82,n2)*.45); s=np.where(red[...,None],robe,trim); r=np.where(red,.63+.20*(n1-.5)-.10*wornk+.22*dust,.46+.2*(n2-.5))
        w_=grey(c,.10,(.92,.86,.74))*.70*(.86+.45*(n2[...,None]-.5)); w_=mixc(w_,w_*np.array([.42,.46,.58]),ss(.50,.74,n1)*.6); w_=mixc(w_,(20,22,52),ss(.60,.74,noise(q,60,27))*ss(.36,.42,np.abs(q[...,2]))*.5); s=np.where(hand[...,None],w_,s); r=np.where(hand,.88,r)
        s=np.where(sock[...,None],grey(c,.1,(.8,.78,.70))*.5*(.8+.5*(n2[...,None]-.5)),s); r=np.where(sock,.9,r); s=np.where(boot[...,None],grey(c,.4)*.62+dust[...,None]*0,s); r=np.where(boot,.52+.25*(n2-.5),r); s=np.where(skin[...,None],grey(c,.35,(.80,.80,.74))*.42,s); r=np.where(skin,.55,r)
        # inside the hood there is nothing
        h=q-np.array([.002,.905,0]); inward=np.sum(wn*nz(h),-1); face=(part==0)&(~red|(inward<.05)|((np.abs(q[...,2])<.032)&(y>.84)&(y<.93)&(q[...,0]>0)&(wn[...,0]>0)))&(y>.79); face=cv2.dilate(face.astype(np.uint8),np.ones((3,3)))>0; k=cv2.GaussianBlur(face.astype(np.float32),(0,0),1.6); k=np.maximum(k,skin*ss(.775,.835,y)); 
        if part==0: k=np.maximum(k,ss(.10,-.20,inward)*(y>.80))
        s=mixc(s,(.6,.6,.7),np.clip(k,0,1)); r=r*(1-k)+.96*k; p['ao']=ao*(1-.97*np.clip(k,0,1))
        if part==1:
            u=(q[...,2]+.150)/.300; v=(.806-y)/.190; on=(wn[...,0]<-.15)&(u>0)&(u<1)&(v>0)&(v<1)&(q[...,0]<0)&red; m=cv2.remap(bk.astype(np.float32),(u*(bk.shape[1]-1)).astype(np.float32),(v*(bk.shape[0]-1)).astype(np.float32),cv2.INTER_LINEAR)*on[...,None]
            g=np.array([48,92,118],np.float32)*(.62+.5*(n2[...,None]-.4)); s=mixc(s,g,m[...,0]*(1-.45*st)); s=mixc(s,(150,152,152),m[...,1]*.80); r=r*(1-m[...,1]*.8)+.85*m[...,1]*.8
        # the laces his gloves hang by
        for z0,z1 in((.030,.045),(.040,.053),(-.030,-.045),(-.040,-.053)):
            t=np.clip((y-.742)/.10,0,1); d=np.abs(q[...,2]-(z0+(z1-z0)*t+.0016*np.sin(y*260))); on=(wn[...,0]>.05)&(q[...,0]>.02)&(y>.742)&(y<.842); m=(1-ss(.0013,.0024,d))*on; s=mixc(s,(118,132,140),m*.9); r=r*(1-m)+.85*m
        p['c2']=s; p['r2']=np.clip(r,.10,.96); p['skin']=np.where(skin,1.,0.)*(1-k)
if __name__=='__main__':
    import paint; json.dump({'boxer':{}},open(D+'bk/marks.json','w')); P=pickle.load(open(D+'bk/boxer_bake.pkl','rb')); boxer(P); out=[]
    for part,p in enumerate(P):
        p['c2']=np.clip(p['c2'],0,255); lin=(p['c2']/255.)**2.2; g=np.sqrt(lin)*255; a=np.clip(p['ao'],0,1); rgba=np.dstack([g,a*255]).clip(1,255).round().astype(np.uint8); x=p['nor']; nr=np.dstack([p['r2']*255,x[...,1]*127.5+127.5,x[...,0]*127.5+127.5,np.clip(p['skin'],0,1)*254+1]).clip(1,255).round().astype(np.uint8); cv2.imwrite(f'{D}bk/boxer_{part}_c.png',rgba); cv2.imwrite(f'{D}bk/boxer_{part}_n.png',nr); out.append(dict(col=p['c2']*1.9,nor=p['nor'],ao=p['ao']))
    look('boxer',out,'/tmp/bx.jpg',[((2.9,.75,.9),(0,.5,0),21,420,620),((1.0,.98,.25),(0,.86,0),17,460,620),((-2.9,.8,-.5),(0,.5,0),21,420,620),((.45,.85,.95),(.0,.66,.40),12,360,620)])
