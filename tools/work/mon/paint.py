# colours of the figures: what the generator made too clean or too rosy is put right here
import sys; sys.path.insert(0,'/home/claude/work/mon'); from make import *; import view
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def lum(c): return (c@np.array([.114,.587,.299]))[...,None]
def noise(p,f,seed=0,oct=3):
    # soft 3d noise by a small random lattice
    r=np.random.default_rng(seed); G=r.random((32,32,32)).astype(np.float32); o=0; a=1.; s=0
    for k in range(oct):
        q=p*f*2**k+k*7.3; i=np.floor(q).astype(int); t=(q-i); t=t*t*(3-2*t); v=0
        for dx in(0,1):
            for dy in(0,1):
                for dz in(0,1): v=v+G[(i[...,0]+dx)&31,(i[...,1]+dy)&31,(i[...,2]+dz)&31]*(t[...,0] if dx else 1-t[...,0])*(t[...,1] if dy else 1-t[...,1])*(t[...,2] if dz else 1-t[...,2])
        o=o+v*a; s+=a; a*=.5
    return o/s
def ball(p,c,r,soft=.5): d=np.linalg.norm((p-np.array(c))/np.array(r),axis=-1); return 1-ss(1-soft,1+soft*.3,d)
def look(m,parts,out,shots,lowres=False):
    r=low(m); V=[];N=[];U=[];F=[];n=0
    for vm,f,uv,part in r['parts']: V.append(r['V'][vm]); N.append(r['N'][vm]); U.append((uv+[part,0])*[.5,1]); F.append(f+n); n+=len(vm)
    V,N,U,F=map(np.concatenate,(V,N,U,F)); C=np.hstack([p['col']*np.clip(p['ao'],0,1)[...,None]**1. for p in parts]).clip(0,255).astype(np.uint8); X=np.hstack([p['nor'] for p in parts]); B=(np.stack([X[...,2],-X[...,1],X[...,0]],2)*127.5+127.5).clip(0,255).astype(np.uint8); L=view.Look(V,F,N,U,C,B); O=[]
    for eye,at,fov,w,h in shots: O.append(L.shot(eye,at,fov,w,h,ao=0))
    cv2.imwrite(out,np.hstack(O),[1,93])
def heads(m,g=None):
    import pickle; r=low(m); from glb import read; g=read(f'{D}glb/{m}_rig.glb') if g is None else g; h=g['world'][g['names'].index('Head')][:3,3]; k=g['world'][g['names'].index('RightHand')][:3,3]; c=np.array([h[0]+.02,h[1]+.055,h[2]]); f=lambda a,d: c+np.array([np.cos(np.radians(a)),.03,np.sin(np.radians(a))])*d
    return [((3.1,.75,.9),(0,.5,0),20,420,620),(f(0,.62),c,17,560,620),(f(48,.62),c,17,480,620),(k+np.array([.4,.3,.2]),k+np.array([.03,-.03,.03]),16,360,620)]
def mixc(a,b,k): return a+(np.asarray(b,np.float32)-a)*k[...,None]
def grey(c,s,tint=(1,1,1)): l=lum(c); return (l+(c-l)*s)*np.array(tint,np.float32)[::-1]
def hot(c): m=c.max(-1); return (m-c.min(-1))/np.maximum(m,8)
def crawler(P):
    for part,p in enumerate(P):
        c,q,ao=p['col'].copy(),p['pos'],p['ao']; n1=noise(q,38,1); n2=noise(q,120,2); cloth=(c[...,1]>c[...,2]*.98)&(q[...,1]>.36)&(q[...,1]<.52)&(np.abs(q[...,2])<.13) if part else np.zeros(c.shape[:2],bool)
        s=grey(c,.42,(.90,.93,.88)); s*=.80+.42*(n1[...,None]-.5); s=mixc(s,s*np.array([.92,.80,.78]),ss(.55,.75,n2)*.55)
        if part==0:
            for z in(.0245,-.0245): s*=1-.62*ball(q,(.058,.904,z),(.03,.014,.017),.7)[...,None]
            in_=ball(q,EYE_['crawler']['mouth'],(.034,.030,.017),.35); tooth=(lum(c)[...,0]>95)&(hot(c)<.45); s=mixc(s,s*np.array([.30,.26,.42]),in_*np.where(tooth,.55,1.)*ss(.95,.45,ao)); s=mixc(s,(26,58,82),in_*np.where(tooth,.32,0.))
            s=mixc(s,s*np.array([.62,.60,.85]),ball(q,EYE_['crawler']['mouth'],(.05,.036,.026),.5)*.5)
        far_=ss(.26,.40,np.abs(q[...,2]))*(q[...,1]>.5)+ss(.16,.02,q[...,1])*(q[...,1]<.3); s*=(1-.50*np.clip(far_,0,1)*(.6+.8*n2))[...,None]
        s=np.where(cloth[...,None],c*.55,s); r=np.where(cloth,.75,.36+.22*(n1-.5)); p['c2']=s; p['r2']=np.clip(r,.12,.95); p['skin']=np.where(cloth,0,1.)
def longman(P):
    for part,p in enumerate(P):
        c,q,ao=p['col'].copy(),p['pos'],p['ao']; n1=noise(q,30,3); n2=noise(q,95,4); y=q[...,1]
        if part==0: skin=np.ones(c.shape[:2]); 
        else: cream=(lum(c)[...,0]>120)&(hot(c)<.27); skin=((y<.375)|((np.abs(q[...,2])>.150)&(y<.560)&~(cream&(y>.50)))|((y>.838)&~((lum(c)[...,0]>135)&(hot(c)<.20)&(y<.872)))|((y>.785)&(hot(c)>.30))).astype(np.float32); skin=(cv2.GaussianBlur(skin,(0,0),1.2)>.5).astype(np.float32)
        s=grey(c,.50,(.95,.94,.90)); s*=(.86+.34*(n1[...,None]-.5)); s=mixc(s,s*np.array([.95,.78,.74]),ss(.56,.74,n2)*.5)
        if part==0:
            for ex in EYE_['long']['eyes']:
                e=np.array(ex); s*=1-.55*ball(q,e,(.03,.019,.018),.75)[...,None]; d=np.linalg.norm(q-e,axis=-1); s=mixc(s,(186,196,196),1-ss(.0062,.0078,d)); f=np.linalg.norm((q-e)[...,1:],axis=-1); fr=(np.abs(q[...,0]-e[0])<.012); s=mixc(s,(118,122,112),(1-ss(.0026,.0034,f))*fr); s=mixc(s,(6,6,6),(1-ss(.0010,.0016,f))*fr); p.setdefault('eye',np.zeros(c.shape[:2],np.float32)); p['eye']=np.maximum(p['eye'],1-ss(.0062,.0078,d))
            m_=ball(q,EYE_['long']['mouth'],(.03,.010,.014),.4); s=mixc(s,s*np.array([.25,.22,.35]),m_*ss(.95,.55,ao))
        else:
            tip=ss(.505,.43,y)*(np.abs(q[...,2])>.13); s*=(1-.42*tip*(y>.35))[...,None]; s*=(1-.5*ss(.12,.0,y))[...,None]
            sh=(y>.45)&(skin<.5); st=ss(.42,.72,noise(q,14,5)); t=grey(c,.8)*np.array([.50,.565,.585])*(1-.34*st[...,None])*(.80+.28*(n2[...,None]-.4)); t=mixc(t,t*np.array([.45,.58,.70]),ss(.60,.80,noise(q,9,6))*.8); s=np.where((skin<.5)[...,None],np.where(sh[...,None],t,c*.6),s)
        r=np.where(skin>.5,.46+.2*(n1-.5),.86); 
        if 'eye' in p: r=mixc(r[...,None],[.08],p['eye'])[...,0]
        p['c2']=s; p['r2']=np.clip(r,.06,.95); p['skin']=skin
def woman(P):
    for part,p in enumerate(P):
        c,q,ao=p['col'].copy(),p['pos'],p['ao']; n1=noise(q,30,7); n2=noise(q,110,8); y=q[...,1]; L=lum(c)[...,0]
        if part==0:
            hair=(L<62)&~((np.abs(q[...,2])<.021)&(q[...,0]>.050)&(y<.925)&(y>.838)); s=grey(c,.38,(.90,.93,.93))*.88; s*=(.94+.24*(n1[...,None]-.5)); s=mixc(s,s*np.array([.88,.70,.66]),ss(.60,.72,n2)*.35)
            eye=np.zeros(c.shape[:2],np.float32)
            for ex in EYE_['woman']['eyes']:
                e=np.array(ex); s*=1-.72*ball(q,e+[0,.0005,0],(.03,.0135,.0135),.8)[...,None]; d=np.linalg.norm((q-e)/np.array([1.4,.80,1.12]),axis=-1); k=1-ss(.0070,.0084,d); eye=np.maximum(eye,k); s=mixc(s,(4,4,5),k)
                for z0,wd,ln,sd in((0,.0021,.050,1),(.0045,.0012,.030,2),(-.0040,.0013,.037,3)):
                    wob=(noise(np.stack([y*0,y*1.,y*0+sd],-1),60,20+sd,2)-.5)*.007; dz=np.abs(q[...,2]-e[2]-z0*np.sign(e[2])-wob); t=(e[1]-y)/ln; k2=(1-ss(wd*.5,wd,dz))*ss(-.05,.06,t)*(1-ss(.55,1.,t+(n2-.5)*.4))*(q[...,0]>.045); s=mixc(s,(9,8,10),k2*.90)
            m_=ball(q,EYE_['woman']['mouth'],(.034,.0145,.0165),.35); tooth=(L>85)&(ao<.93)&(hot(c)<.5); s=mixc(s,s*np.array([.10,.09,.13]),m_*ss(.97,.55,ao)*np.where(tooth,.35,1.)); s=mixc(s,s*np.array([.42,.60,.66]),m_*tooth*.8); s=mixc(s,s*np.array([.55,.50,.55]),ball(q,EYE_['woman']['mouth'],(.05,.021,.023),.5)*.55)
            s=np.where(hair[...,None],grey(c,.35)*.60,s); r=np.where(hair,.46,.42); r=r*(1-eye)+.05*eye; skin=np.where(hair,0,1.)
        else:
            hair=(L<70)&(y>.33); red=(hot(c)>.33)&(c[...,2]>c[...,0]*1.32)&(((np.abs(q[...,2])>.27)&(y>.5))|(y<.06)|((y>.76)&(np.abs(q[...,2])<.05))); s=grey(c,.45,(.86,.90,.90))*.80; hem=ss(.30,.0,y+(n1-.5)*.16); s=mixc(s,s*np.array([.30,.36,.40]),hem*.88); st=ss(.55,.78,noise(q,11,9)); s=mixc(s,s*np.array([.50,.58,.62]),st*.62); s*=(.90+.25*(n2[...,None]-.5)); k=grey(c,.14,(.86,.91,.93))*.84; k*=(1-.75*ss(.355,.405,np.abs(q[...,2])))[...,None]; s=np.where(red[...,None],k,s); s=np.where(hair[...,None],grey(c,.35)*.60,s); r=np.where(hair,.46,np.where(red,.45,.88-.45*hem)); skin=np.where(red,1.,0.)
        p['c2']=s; p['r2']=np.clip(r,.05,.95); p['skin']=skin
def guard(P):
    for part,p in enumerate(P):
        c,q,ao=p['col'].copy(),p['pos'],p['ao']; n1=noise(q,30,11); n2=noise(q,100,12); y=q[...,1]; L=lum(c)[...,0]
        if part==0:
            cloth=(y>.905)|((L<55)&(y>.89)); face=grey(c,.55,(.97,.95,.90))*(.86+.3*(n1[...,None]-.5)); face=mixc(face,face*np.array([.62,.55,.60]),ss(.58,.74,n2)*.45); hat=grey(c,.55,(.95,.97,1.0))*.80; hat=mixc(hat,hat*.5+np.array([14,18,20]),ss(.52,.75,n1)*.5); s=np.where(cloth[...,None],hat,face); h=EYE_['guard']['hole']; d=np.sqrt(((q[...,1]-h[1])/.0215)**2+((q[...,2]-h[2])/.0215)**2); ins=(1-ss(.86,1.02,d))*(q[...,0]<.034); s=mixc(s,s*np.array([.10,.09,.12]),ins*.96); rim=ss(1.35,1.02,d)*ss(.86,1.0,d)*(q[...,0]>.0); s=mixc(s,s*np.array([.52,.46,.60]),rim*.75); r=np.where(cloth,.62,.58); r=r*(1-np.maximum(rim,ins)*.72); skin=np.where(cloth,0,1.)
        else:
            hand=(np.abs(q[...,2])>.345)&(L>40); hand=cv2.morphologyEx(hand.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7)))>0; hand|=(hot(c)<.2)&(L>95)&(y>.76)&(np.abs(q[...,2])<.05); s=grey(c,.60,(.97,.97,1.))*.92; k=grey(c,.38,(.92,.94,.90))*.86; k*=(1-.22*ss(.375,.43,np.abs(q[...,2])))[...,None]; s=np.where(hand[...,None],k,s); r=np.where(hand,.5,.68); skin=np.where(hand,1.,0.)
        p['c2']=s; p['r2']=np.clip(r,.08,.95); p['skin']=skin
EYE_={}
def marks_():
    f=D+'bk/marks.json'; import json
    if not os.path.exists(f):
        sys.path.insert(0,'/tmp'); from pick import pts
        a=pts('crawler',[(180,330),(345,330),(265,540),(205,490),(325,490),(265,487)]); b=pts('long',[(212,415),(325,412),(275,547)]); w=pts('woman',[(212,300),(335,300),(275,445),(222,462),(322,462)]); json.dump(dict(crawler=dict(eyes=a[:2],mouth=[.052,(a[3][1]+a[4][1])/2-.004,(a[3][2]+a[4][2])/2],corners=a[3:5]),long=dict(eyes=b[:2],mouth=b[2]),woman=dict(eyes=w[:2],mouth=[.058,w[3][1]-.001,(w[3][2]+w[4][2])/2],corners=w[3:5]),guard=dict(hole=[.0,.8665,-.0034])),open(f,'w'))
    EYE_.update(json.load(open(f))); return EYE_
def finish(m):
    marks_(); P=pickle.load(open(f'{D}bk/{m}_bake.pkl','rb')); {'crawler':crawler,'long':longman,'woman':woman,'guard':guard}[m](P); out=[]
    for part,p in enumerate(P):
        p['c2']=np.clip(p['c2'],0,255)
        lin=(p['c2']/255.)**2.2; g=np.sqrt(lin)*255; a=np.clip(p['ao'],0,1); rgba=np.dstack([g,a*255]).clip(1,255).round().astype(np.uint8); x=p['nor']; nr=np.dstack([p['r2']*255,x[...,1]*127.5+127.5,x[...,0]*127.5+127.5,np.clip(p['skin'],0,1)*254+1]).clip(1,255).round().astype(np.uint8); cv2.imwrite(f'{D}bk/{m}_{part}_c.png',rgba); cv2.imwrite(f'{D}bk/{m}_{part}_n.png',nr); out.append(dict(col=p['c2'],nor=p['nor'],ao=p['ao']))
    return out
