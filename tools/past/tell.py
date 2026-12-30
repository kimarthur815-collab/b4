# tell.py who… : his own words, the music box and the cellos, and the small sounds between -> out/who.wav, and when everything happens -> out/who.json
import sys,json,os,re,itertools; sys.path.insert(0,'/home/claude/cut'); from music import *; import fx; from story import S as STORY
OUT='/home/claude/cut/out/'; os.makedirs(OUT,exist_ok=True); PICK=json.load(open('/home/claude/cut/pick.json')) if os.path.exists('/home/claude/cut/pick.json') else {}
# how the tune goes for each of them | the pause before each line
O={'crawler':dict(m=dict(key=0,q=66,seed=11),gap=[2.7,1.0,1.1,2.4,1.4,2.0],tail=5.2),'woman':dict(m=dict(key=3,q=63,tune='B',seed=12,duet=1),gap=[2.8,1.0,1.2,1.3,1.4,1.5],tail=5.4),'cover':dict(g=.80,m=dict(key=-2,q=60,seed=13,skip=8,q2=64),gap=[2.7,1.1,2.9,1.1,3.7,2.0],tail=7.0),'boxer':dict(m=dict(key=-3,q=60,seed=14),gap=[2.7,1.2,3.6,1.6,1.2,2.0],tail=5.6),'guard':dict(m=dict(key=0,q=68,tune='C',seed=15,home=0),gap=[2.9,1.1,1.1,1.3,2.9,2.1],tail=6.0),'long':dict(m=dict(key=3,q=63,seed=16,duet=1,skip=8,q2=66),gap=[2.6,.9,1.3,1.0,1.1,5.0,2.6],tail=8.0)}
RMS=lambda x:np.sqrt((x**2).mean()+1e-12)
def voice(w,i):
    n=PICK.get(f'{w}{i}',f'{w}{i}_1'); x,r=sf.read(f'/home/claude/cut/say/{n}.wav',dtype='f4'); x=x if x.ndim==1 else x.mean(1); h=int(.01*r); e=np.array([RMS(x[k:k+h]) for k in range(0,len(x)-h,h)]); on=np.where(e>.030*e.max())[0]; a,b=max(0,on[0]*h-int(.04*r)),min(len(x),(on[-1]+1)*h+int(.16*r)); x=x[a:b]
    x=ss.resample_poly(x,SR,r).astype(np.float32); x=ss.sosfilt(ss.butter(2,75,'highpass',fs=SR,output='sos'),x).astype(np.float32); f=int(.010*SR); x[:f]*=np.linspace(0,1,f); f=int(.12*SR); x[-f:]*=np.linspace(1,0,f)**1.4
    # quiet words a little nearer, loud ones a little further away
    e=np.sqrt(ss.sosfiltfilt(ss.butter(1,7,'lowpass',fs=SR,output='sos'),x.astype(np.float64)**2).clip(1e-10)); t=np.percentile(e[e>.05*e.max()],70); g=np.clip((e/t)**-.34,.62,1.75); g=np.where(e<.05*e.max(),np.minimum(g,1.1),g); g=ss.sosfiltfilt(ss.butter(1,5,'lowpass',fs=SR,output='sos'),g); x=(x*g).astype(np.float32); a=e[e>.1*e.max()]; x*=10**(-19.0/20)/np.sqrt((x[e>.1*e.max()]**2).mean()); x=np.tanh(x*1.15)/1.15
    # the pieces between the pauses in it
    h=int(.02*SR); q=np.array([RMS(x[k:k+h]) for k in range(0,len(x)-h,h)]); q=q<.055*q.max(); P=[]; s=None
    for k,v in enumerate(list(q)+[True]):
        if not v and s is None: s=k
        if v and s is not None:
            if P and (s*h/SR-P[-1][1])<.20: P[-1][1]=k*h/SR
            else: P.append([s*h/SR,k*h/SR])
            s=None
    P=[p for p in P if p[1]-p[0]>.07]; return x,P
# where the crawler and the boxer really speak. they draw a breath before they go on, and that would be taken for a word; these were read off a picture of the sound
SAID={'boxer':[[[.04,1.55],[2.24,3.50],[4.22,5.24]],[[.09,1.53],[2.15,3.96]],[[.09,1.94],[2.52,3.87]],[[.08,1.34],[1.98,3.16]],[[.08,.68],[1.19,2.13],[2.58,3.64]],[[.08,.66],[1.08,2.36],[2.88,4.09],[4.64,6.06]]],'crawler':[[[.02,.80],[1.72,2.72],[3.38,4.00],[4.40,4.90]],[[.88,2.60],[3.00,4.38]],[[.04,.48],[1.37,2.66]],[[.04,1.20],[2.33,2.74],[3.32,3.74],[4.38,4.84]],[[.04,1.30],[2.28,3.38]],[[.04,.52],[1.12,1.88]]]}
def words(P,s): # when he says each word: the pieces between the pauses, and the syllables spread over them. a pause comes where there is a comma or a full stop, if that can be
    W=s.split(' '); n=[len(re.sub('[^가-힣]','',w)) for w in W]; best=(1e9,)
    for q in itertools.combinations(range(1,len(W)),len(P)-1): c=(0,)+q+(len(W),); best=min(best,(np.std([np.log(sum(n[u:v])/(b-a)) for (a,b),u,v in zip(P,c,c[1:])])+.6*sum(W[k-1][-1] not in '.,…' for k in q),c))
    if len(best)<2: return None
    return [round(a+(b-a)*sum(n[u:k])/sum(n[u:v]),2) for (a,b),u,v in zip(P,best[1],best[1][1:]) for k in range(u,v)]
def when(L,end,q,start=1.25): # the cellos come in with one of his lines, as late as the tune can still be played to its end
    B=[]
    for k in (4,3,2):
        for d in (-.25,.4):
            for n in (4,5,6,7,8):
                t=L[k]+d; b=(t-start)/(4*n)
                if abs(np.log(60/b/q))<.20 and t+27.3*b<=end+.6: B.append((k,-abs(np.log(60/b/q)),t))
    return max(B)[2] if B else max(L[2]+.2,end-26.0)
from fx import real,game,garage,loop
HZ=.74 # how often the lamps of a car that has stopped go on
def ticks(N,a,b,db=-16,hi=None,seed=5): # what one hears of it: on, and off again
    o=np.zeros((N,2),np.float32); on=real(490543,.02,.17,.002,.05,db,peak_=True,hi=hi); of=real(490543,.365,.50,.002,.05,db-3,peak_=True,hi=hi); k=0
    while a+k*HZ<b: v=min(1,(b-a-k*HZ)/2.2)*(1 if k<3 else .62); put(o,on,a+k*HZ,v,.25); put(o,of,a+k*HZ+HZ*.5,v,.25); k+=1
    return o
def drips(N,a,b,db=-30,seed=3): # water that comes through the ceiling, here and there
    g=np.random.default_rng(seed); o=np.zeros((N,2),np.float32); t=a+g.uniform(.2,1.2); D=[(249806,.18,.55),(249806,.55,1.15),(249806,2.11,2.5),(249806,2.5,3.4),(696438,1.33,2.3),(696438,4.37,5.2)]
    while t<b: q=D[g.integers(len(D))]; put(o,real(*q,.002,.15,db+g.uniform(-7,0),st=g.uniform(-3,2),peak_=True),t,1,g.uniform(-.7,.7)); t+=g.uniform(.8,2.7)
    return o
def crash(N,cut,far=0.,hi=None): # a car comes, too fast; it sees them, too late. nothing is heard of what happens then: a dull blow, and it is quiet
    o=np.zeros((N,2),np.float32); a=cut-4.6-far; n=int((cut-a)*SR); t=np.arange(n)/SR; near_=np.interp(t,[0,(n/SR)*.55,n/SR-1.1,n/SR],[.02,.22,.95,1.])[:,None].astype(np.float32)
    x=loop(real(675274,5.0,9.4,.05,.05,-17),n); y=loop(real(369054,0,4.2,.05,.05,-20,st=5),n); put(o,(x+y*.8)*near_**1.3,a); put(o,real(675288,9.6,11.15,.4,.2,-22),cut-2.75)
    put(o,real(182474,1.27,1.52,.004,.03,-10),cut-2.05,1,-.1); put(o,real(182474,1.64,2.55,.004,.05,-8.5),cut-1.62,1,-.1) # it sounds its horn
    sk=real(675288,11.25,12.45,.03,.004,-11.5); put(o,sk,cut-1.20); sk=real(104026,.25,1.10,.05,.004,-19,hi=5200); put(o,sk,cut-.85)
    k=int(cut*SR); o[k:]=0; put(o,real(426021,1.395,2.0,.001,.40,-7.5,hi=300,peak_=True),cut-.004,1.0); put(o,real(712918,.2,.75,.001,.45,-19,hi=170),cut)
    return lp(o,hi) if hi else o
def hit(N,cut,g,wet,far=0.,hi=None): # the same in that big room. it is quiet sooner than the room would have it
    y=fit(garage(crash(N,cut,far,hi),wet,2.4),N); t=np.arange(N)/SR-cut; return y*(g*np.where(t<.05,1,np.exp(-np.maximum(t-.05,0)*3.4)))[:,None].astype(np.float32)
def tell(w):
    o=O[w]; n_=len(STORY[w]); V=[(x,SAID[w][i] if w in SAID else P) for i in range(n_) for x,P in [voice(w,i)]]; L=[]; t=0
    for i,(x,P) in enumerate(V): t+=o['gap'][i]; L.append(t); t+=len(x)/SR
    last=t; end=last+o['tail']; N=int((end+1.2)*SR); D=[len(x)/SR for x,P in V]; Z_=[a+b for a,b in zip(L,D)]; seg=lambda i:[(L[i]+a,L[i]+b) for a,b in V[i][1]]; at=[]; F=np.zeros((N,2),np.float32); T=np.arange(N)/SR; near=lambda *a:put(F,*a); cut=None; ramp=lambda *p:np.interp(T,[a for a,_ in p],[b for _,b in p]).astype(np.float32)[:,None]
    if w=='long': cut=Z_[4]+2.7
    if w=='cover': cut=Z_[3]+1.75
    turn=cut+2.0 if cut else when(L,end,o['m']['q']); M,S,info=cue(end,turn,o['m'])
    # ---------- what one hears besides
    if w=='crawler':
        near(loop(real(221922,4,18,.5,.5,-31),int((Z_[0]+1.6)*SR))*ramp((0,0),(.8,1),(Z_[0]+.2,1),(Z_[0]+1.6,0))[:int((Z_[0]+1.6)*SR)],0) # they are building
        g=np.random.default_rng(4); [near(garage(real(271170,a,a+.32,.002,.12,-27,st=-3,peak_=True),.35,1.2),t+g.normal(0,.03),1,.5) for t,a in ((1.2,2.53),(1.75,2.90),(2.3,3.28),(4.9,3.62),(5.45,4.02),(6.0,4.35))]
        q_=V[2][1]; z=L[2]+q_[0][1]+min(.53,.48*(q_[1][0]-q_[0][1])); hit=z; near(real(712918,.0,2.9,.10,1.0,-15,st=-6,hi=2600),z,1); near(real(712918,.3,2.6,.02,1.1,-19,st=-10,hi=900),z+.25,1); near(real(675741,.18,1.8,.01,.5,-20,st=-3),z+.75,1,-.5); near(real(675741,2.7,3.9,.01,.4,-22,st=-4),z+1.6,1,.5); near(garage(real(675741,6.5,7.7,.01,.4,-29,st=-1),.5,1.8),z+2.7,1,.2); near(game('hall','lamp',db=-26),z+.35)
        s=seg(3); at=[b+.10 for a,b in (s[-3:] if len(s)>=3 else s)]; K=lambda v,q,st:garage(real(687242,*q,.001,.30,-19+v,st=st,peak_=True,lo=140),.42,2.4)
        near(K(-1,(6.80,7.55),-2),L[3]-1.25); near(K(-2,(6.80,7.55),-2.3),L[3]-.85)
        for k,z in enumerate(at): near(K(-2.2*k,(6.80,7.55),-2),z); near(K(-2-2.4*k,(6.80,7.55),-2.4),z+.38) if k<2 else None
        go=L[4]+words(V[4][1],STORY[w][4][0])[4]+.6; at+=[hit,go,L[0]+words(V[0][1],STORY[w][0][0])[5]-.45] # and for the pictures: when it comes down, when the first of them goes, when he looks into his lunch box
        [near(garage(game('sounds',f's{i%3}',db=-31-1.3*i,peak_=True,hi=700),.8,2.0),go+i*.52,1,-.4+i*.16) for i in range(7)] # they go away, up there
        near(real(587372,.2,8,1.5,2.,-41),L[5]-.8)
    if w in ('woman','long'):
        R=loop(real(683707,.3,9.2,.3,.3,-29.5),N)+loop(real(497151,.2,10.2,.3,.3,-37),N,.8); s=seg(2)
        if w=='woman':
            k=s[-1][0] if len(s)>1 else L[2]+3; at=[max(L[2]+1.0,k-2.0),k+.9]; F+=R*ramp((0,0),(.6,1),(at[0],1),(at[0]+1.6,.05),(at[1],.05),(at[1]+2.0,1),(end-3,1),(end,.2))
            near(real(218083,3.40,3.9,.001,.2,-24,peak_=True),Z_[1]+.18,1,-.2) # she hangs up
            near(garage(real(524695,1.25,3.8,.05,.3,-25,hi=5200),.2,1.),L[2]+.35,1,.6); near(garage(real(524695,5.6,7.8,.05,.3,-30,hi=3200),.3,1.2),L[2]+2.6,1,-.6)
            [near(real(468936,3.13,3.4,.001,.1,-33,peak_=True),L[2]+x,1,p) for x,p in ((.2,.5),(1.3,-.3),(2.5,.2),(3.6,-.5))]
            [near(real(861369,a,a+.42,.02,.12,-33),L[3]-.4+i*.46,1,-.8+i*.2) for i,a in enumerate((.08,.85,1.42,2.2,2.75,3.28,3.8,4.35,.85,1.42))]
        else: F+=R*ramp((0,0),(.6,1),(L[2]-1.9,1),(L[2]+.1,0))
    if w=='boxer':
        P=[.55,.90,1.68,2.12,2.52,3.06]; r=[.35,.70,1.95,2.28,2.95,4.25,4.60,5.85,6.18,6.52]; [near(garage(real(540131,P[i%6],P[i%6]+.40,.002,.15,-17.5-2*(i%3==1),peak_=True,hi=4200),.16,1.1),t) for i,t in enumerate(r) if t<Z_[0]+.3]
        B=int((L[3]-L[1]+1.6)*SR); crowd=loop(game('hall','crowd',db=-31),B); q=np.arange(B)/SR; z=seg(1)[-1][0]-L[1]+.8; near(crowd*np.interp(q,[0,.8,z,z+1.2,B/SR-1.4,B/SR],[0,1,1.1,.45,.40,0])[:,None].astype(np.float32),L[1]-.8); near(game('hall','bell1',db=-19,peak_=True),L[1]-.55); near(game('hall','roar_',db=-30),L[1]-.4); near(game('hall','gasp_',db=-26),seg(1)[-1][0]+.35)
        [near(garage(game('sounds',f's{i%6}',db=-24-1.5*i,peak_=True),.3,1.4),seg(1)[-1][0]+.45+i*.24,1,.1+i*.14) for i in range(6)] # he runs
        # the others are counted out, he has nobody to be counted against: ten, and it is over
        x=game('deal','r7',db=-25); near(garage(lp(hp(x[:int(3.4*SR)],260),3000),.7,2.2),Z_[1]+.45,1); d=.31; at=[Z_[1]+.55,d]; K=lambda v:game('sounds','c0',db=v,peak_=True)
        for k in range(10): near(garage(K(-27),.4,1.6),at[0]+k*d,1)
        for k,z in enumerate((L[3]-.75,L[3]-.15,L[3]+1.4,L[3]+2.1)): near(real(232130,.55,1.7,.002,.5,-23-2.5*k,peak_=True),z,1,(-.4,.5,.1,-.2)[k]); near(real(337231,.05,.45,.002,.1,-26-2*k,peak_=True),z-.05)
        near(real(52291,1.55,2.4,.05,.2,-27),L[3]+.35); near(real(52291,3.2,4.0,.05,.2,-29),Z_[3]-.3)
        near(garage(real(886834,.0,2.2,.001,.8,-23,peak_=True),.3,1.6),L[4]+2.1)
        z=L[5]+2.6; e_=max(.3,(end-L[5]-5)/10)
        for k in range(9): near(garage(K(-30),.8,2.2),z+k*e_)
    if w=='guard':
        [near(garage(real(346663,a,b,.05,.25,v,hi=5200),.45,1.6),t,1,.15) for a,b,t,v in ((1.42,2.15,.9,-27),(2.42,3.75,1.75,-26),(5.95,7.6,Z_[0]-.35,-31))]
        near(real(519640,12.2,16.0,.2,.6,-34),.0); g=lambda k,t,v=-26,p=0:near(game('child',k,db=v),t,1,p)
        for i in range(5): near(real(861369,(.85,1.42,2.75,3.9,4.35)[i],(1.25,1.95,3.2,4.3,4.75)[i],.01,.1,-24-i),L[1]+.25+i*.873,1,-.2+.1*i)
        g('gig1',L[1]-.55); g('gig3',Z_[1]-.55,-27,.3); near(loop(game('hall','crowd',db=-37,hi=420),int((L[4]-L[2]+1)*SR))*np.interp(np.arange(int((L[4]-L[2]+1)*SR))/SR,[0,1.2,L[3]-L[2]+2,L[4]-L[2]+1],[0,1,1,0])[:,None].astype(np.float32),L[2]-1)
        near(garage(game('hall','bell1',db=-17,peak_=True),.25,1.4),L[3]-.35); s=seg(3); k=L[3]+1.35; at=[k]; pick=max([a for a,b in s if a>L[3]+2.6] or [L[3]+4]) if len(s)>1 else L[3]+4
        while k<pick-.9 or k==at[0]: near(garage(real(332073,.02,1.75,.003,.7,-20),.22,1.4),k); k+=1.75
        near(real(218083,1.05,1.6,.002,.1,-27,peak_=True),pick-.55); [near(garage(game('sounds',f's{i%6}',db=-23-1.7*i,peak_=True),.4,1.6),Z_[3]+.15+i*.235,1,-.2+i*.1) for i in range(8)]
        hz=L[4]-1.35; at+=[hz]; F+=garage(ticks(N,hz,L[5]-.2,-18),.35,1.8)[:N]; near(real(469363,6.4,16.,.6,4.5,-33,hi=2300),hz-.3,1,.5); F+=garage(drips(N,hz,end-1.2,-31),.4,2.)[:N]
        for i in range(9): near(garage(game('sounds',f's{i%6}',db=-27,peak_=True,st=-2),.45,2.),L[5]-.5+i*.80,1,-.5+i*.12)
        near(garage(game('child','gig2',db=-37),1.3,2.6),Z_[5]+1.5,1,.6)
    if w=='cover':
        near(garage(real(399368,.0,.95,.001,.2,-11,peak_=True),.10,.8),L[0]+2.3); near(loop(game('hall','crowd',db=-41,hi=800),int((L[1]+.8)*SR)),0)
        near(real(389805 if False else 52291,1.55,2.6,.1,.3,-31,hi=2400),L[1]+.55); q=game('deal','r1',db=-21); cap=fx.small(q[:int(2.75*SR)]); f=int(.35*SR); cap[-f:]*=np.linspace(1,0,f)[:,None]; near(cap,Z_[1]+.15); A_=fx.air(end+1); F+=fit(A_,N)*ramp((0,0),(L[1]-.4,0),(L[1]+.6,.34),(L[2]-.4,.30),(cut-.05,.20),(cut,.30),(L[4]+1,.16),(end-4,.10),(end,.05))
        n=int(4.6*SR); y=real(648210,1.2,7.8,.3,.8,-25,st=4.5,lo=250); pn=np.linspace(-.8,.8,len(y)); y=y*np.stack([np.cos((pn+1)*np.pi/4),np.sin((pn+1)*np.pi/4)],1).astype(np.float32)*1.3; near(garage(y,.35,1.6),L[2]-.45); [near(garage(game('child',f'boot{i%3}',db=-22,peak_=True),.3,1.4),L[2]-.3+i*.43,1,-.8+i*.16) for i in range(11)]
        F+=hit(N,cut,.42,.40,1.3,1700); at=[L[2]-.45,cut,cut+1.25]; F+=garage(ticks(N,cut+1.25,L[5]-.5,-18,2600),.35,1.8)[:N]; F+=garage(drips(N,cut+1.5,end-2,-32),.4,2.)[:N]
        [near(garage(game('child',f'boot{i%3}',db=-25,peak_=True,hi=2600),.5,1.8),Z_[5]+.9+t,1,p) for i,(t,p) in enumerate(((0,.8),(.62,.5),(1.24,.2),(1.9,.0)))]
    if w=='long':
        near(garage(real(218184,.35,2.3,.1,.3,-32,lo=200),.55,2.2),L[2]-1.15,1,-.4); near(garage(real(218184,6.0,7.3,.1,.3,-31,lo=200),.55,2.2),Z_[2]-.9,1,-.4)
        G=np.zeros((N,2),np.float32); [put(G,game('child',k,db=v),t,1,-.35) for k,t,v in (('gig4',L[3]-.65,-28),('gig1',seg(3)[-1][0]-.9 if len(V[3][1])>1 else L[3]+3,-28),('gig2',Z_[3]+.05,-27),('gig0',Z_[4]-.5,-27),('gig3',cut-1.55,-25))]; k=int(cut*SR); f=int(.004*SR); G[k-f:k]*=np.linspace(1,0,f)[:,None]; G[k:]=0; F+=garage(G,.30,2.)[:N]
        [put(F,garage(game('child',f'boot{i%3}',db=-27,peak_=True),.3,1.4),Z_[3]-.2+i*.27+(i>3)*.9,1,-.3) for i in range(8)]
        F+=hit(N,cut,.36,.32,.9); hz=cut+1.45; at=[Z_[4]-.35,cut,hz]; F+=garage(ticks(N,hz,L[6]-.4),.35,1.8)[:N]; F+=garage(drips(N,cut+1.8,end-1,-30),.4,2.)[:N]; near(real(469363,1.,15.,2.5,5.,-33,hi=1900),L[5]+.6,1,.4)
    M=fit(M,N)
    if w=='cover': a=ramp((0,1),(L[1]-.4,1),(L[1]-.1,1),(L[2]-1.2,1),(L[2]+.6,0)); z=fx.small(M); z*=RMS(M[:int(L[2]*SR)])/RMS(z[:int(L[2]*SR)])*.62; b_=ramp((0,0),(L[1]-.6,0),(L[1]+.4,1),(L[2]-1.2,1),(L[2]+.6,0)); M=z*np.sqrt(b_)+M*np.sqrt(1-b_)
    gate=np.ones(N,np.float32)
    if cut: k=int(cut*SR); f=int(.012*SR); gate[k:k+f]=np.linspace(1,0,f); gate[k+f:]=0; b=int(info['spring']*SR); gate[b:]=1; c=int((cut-3.2)*SR); gate[c:k]*=np.linspace(1,.25,k-c)
    M=M*gate[:,None]; S=fit(S,N); 
    if cut: S=S*ramp((0,1),(cut-3.2,1),(cut-.1,.0),(cut+.8,0),(turn-.2,1)) 
    # ---------- the music steps back while he speaks
    A=np.zeros((N,2),np.float32); sp=np.zeros(N)
    for i,(x,P) in enumerate(V): put(A,fx.two(x),L[i],1); k=int(L[i]*SR); sp[k:k+len(x)]=1
    d=ss.sosfiltfilt(ss.butter(1,1.1,'lowpass',fs=SR,output='sos'),sp); d=(1-.30*np.clip(d,0,1)).astype(np.float32)[:,None]; Y=mix(M*d,S*d,.20,.42,.092,.60)*o.get('g',1); A=hall(A,1.5,.075,9,.018,3600); F=F*(1-.75*(1-d)); n=N; Z=fit(Y,n)+fit(A,n)+fit(F,n); f=int(1.4*SR); Z[-f:]*=np.linspace(1,0,f)[:,None]; Z=Z[:int(end*SR)]; f=int(.8*SR); Z[-f:]*=(np.linspace(1,0,f)**1.5)[:,None]; m=np.abs(Z).max(); Z=np.where(np.abs(Z)>.70,np.sign(Z)*(.70+.25*np.tanh((np.abs(Z)-.70)/.25)),Z).astype(np.float32)
    db=lambda x:round(20*np.log10(RMS(x)),1); print(w,'len',round(end,2),'lines',[round(v,1) for v in L],'turn',round(turn,1),info,'peak',round(float(m),2),'marks',[round(v,2) for v in at]); v=sp[:len(Z)]>0; print('   voice',db(A[:len(Z)][v]),'music under it',db(fit(Y,len(Z))[v]),'music alone',db(fit(Y,len(Z))[~v]),'rest under it',db(F[:len(Z)][v]),'rest alone',db(F[:len(Z)][~v]))
    sf.write(OUT+w+'.wav',Z,SR); np.save('/tmp/F_'+w+'.npy',F[:len(Z)]); json.dump(dict(len=round(end,2),say=[[round(L[i],2),round(Z_[i],2),STORY[w][i][0],words(V[i][1],STORY[w][i][0])] for i in range(n_)],at=[round(float(v),2) for v in at]),open(OUT+w+'.json','w'),ensure_ascii=False)
for w in sys.argv[1:]: tell(w)
