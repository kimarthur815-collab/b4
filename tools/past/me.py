# me.py : what is said on the telephone at the end, with all that is heard of it: he drives down out of the rain, it rings, everything stands still, and then it does not any more -> out/me.wav, out/me.json. the pictures to it are the game's own hall (m/then.js), they go by the same marks
# of what others have recorded only the cricket (587372), the switch (886834) and the room (724884) are in the one that is in the game: with nothing else in snd/fs it comes out the same
import sys,json,subprocess; sys.argv=[sys.argv[0]]; exec(open('/home/claude/cut/tell.py').read().split('\nfor w in sys.argv[1:]')[0])
w='me'; T_=[q[0] for q in STORY[w]]; n_=len(T_); V=[voice(w,i) for i in range(n_)]; D=[len(x)/SR for x,P in V]
# the pause before each line, and how long one has been looking at a place by then. nothing is hurried: whoever sees it for the first time has to find his way in each of them, and hears what is said on top of that
GAP=[.55,3.0,1.3,3.6,3.7,3.5,3.3,4.8,3.9,5.2,4.4,5.6]; LEAD={1:2.0,3:1.5,4:1.5,5:1.3,7:3.0,8:1.4,9:1.7,10:1.6,11:1.6}; L=[]; t=0
for g,d in zip(GAP,D): t+=g; L.append(t); t+=d
Z=[a+b for a,b in zip(L,D)]; seg=lambda i:[(L[i]+a,L[i]+b) for a,b in V[i][1]]
ring=max(L[1]+2.2,seg(1)[-1][0]-.35); stop=Z[2]+.18; go=Z[5]+1.1; cut=go+.62; hz=L[7]-LEAD[7]; off=L[8]+.35; end=Z[-1]+4.0; rain,wall,hid,seat,left,dad,them,home=[L[k]-LEAD[k] for k in (1,3,4,5,8,9,10,11)]; dark=them+.80*(home-them); at_=[ring,stop,go,cut,hz,off,rain,wall,hid,seat,left,dad,them,home]; # at the end of them: when each place is seen (then.js)
N=int((end+1.2)*SR); T=np.arange(N)/SR
F=np.zeros((N,2),np.float32); near=lambda x,t,g=1,p=0:put(F,x,max(0,t),g,p); ramp=lambda *p:np.interp(T,[a for a,_ in p],[b for _,b in p]).astype(np.float32)[:,None]; there=lambda i:os.path.exists(f'{fx.FS}{i}.mp3')
a0=rain # from here on it is that night
# ---------- an engine, if nobody has recorded one: as the game makes it, one push after the other, and the tyres
def motor(sec,rpm,roll,seed=4): # rpm, roll: over time, 0..1
    n=int(sec*SR); t=np.arange(n)/SR; g=np.random.default_rng(seed); r=np.interp(t,*zip(*rpm)); f=22+34*r; ph=np.cumsum(f)/SR; x=np.zeros(n)
    for k in range(1,20): x+=(1 if k%4==0 else .62 if k%2==0 else .20)/k**.55*(.7+.3*np.sin(k*5.1))*np.sin(6.28318*k*ph+g.random()*6.28)
    x=ss.sosfilt(ss.butter(3,520,fs=SR,output='sos'),x)*(.020+.030*r); q=ss.sosfilt(ss.butter(2,[70,420],'bandpass',fs=SR,output='sos'),g.standard_normal(n))*np.interp(t,*zip(*roll))*.16; return fx.two((x+q).astype(np.float32),0)
inside=lambda x:lp(x,1500) # as one hears it with the windows shut
# ---------- in the car, now: a bird or two, far away
if there(587372): near(real(587372,.2,min(8.,a0),.4,.6,-46),0)
# ---------- then. rain on the roof, which stops when he is under the ground; two blades of rubber; somebody shouts out of the radio; the engine
R=loop(real(683707,.3,9.2,.3,.3,-25) if there(683707) else fx.rain(9.),N); F+=inside(R)*ramp((a0-.05,0),(a0+.25,1.1),(a0+1.6,1),(a0+3.6,.16),(ring,.05),(stop,.04),(stop+.02,0))
sec=stop-a0+.02; E_=motor(sec,((0,.30),(1.5,.42),(3.5,.30),(5.5,.46),(sec,.50)),((0,.5),(2,.8),(sec,1.))); E_[:int(.25*SR)]*=np.linspace(0,1,int(.25*SR))[:,None]; f=int(.012*SR); E_[-f:]*=np.linspace(1,0,f)[:,None]; near(E_*1.25,a0)
def wipe(seed): # rubber over wet glass
    g=np.random.default_rng(seed); n=int(.80*SR); t=np.arange(n)/SR; e=np.sin(np.pi*np.clip(t/.80,0,1))**1.2; x=ss.sosfilt(ss.butter(2,[260,1300],'bandpass',fs=SR,output='sos'),g.standard_normal(n))*e*.045; k=int(.03*SR); th=np.zeros(n); th[:k]=np.hanning(k)*np.sin(6.28318*92*t[:k])*.05; return fx.two((x+th).astype(np.float32),0)
half=np.pi/3.4; k=0; t0=a0-((20+a0)*3.4%np.pi)/3.4
while t0+k*half<stop-.3:
    if t0+k*half>a0: near(wipe(k)*(1. if k%2 else .75),t0+k*half)
    k+=1
q=np.concatenate([game('deal',k,db=-20) for k in ('r2','r5')]); q=fx.small(q[:int((stop-a0-.6)*SR)]); near(q*np.interp(np.arange(len(q))/SR,[0,.8,ring-a0-.6,ring-a0,len(q)/SR],[0,.9,.8,.45,.45])[:,None].astype(np.float32)*.60,a0+.6,1,.25)
# the telephone: wooden bars, as in the game
def tune():
    n=int(1.9*SR); o=np.zeros(n); t=np.arange(n)/SR
    for d,f in ((0,659.3),(.18,784),(.36,932.3),(.54,784),(.9,659.3),(1.08,622.3),(1.26,784)):
        q=np.maximum(t-d,0); u_=(t>=d); o+=u_*(np.sin(6.28318*f*q)*np.exp(-q/.13)*.42+np.sin(6.28318*f*3.93*q)*np.exp(-q/.035)*.11)*np.minimum(1,q/.002)
    return fx.two((o*.17).astype(np.float32),.35)
M_=tune(); b=int(.02*SR); buzz=np.zeros((int(1.5*SR),2),np.float32); tt=np.arange(len(buzz))/SR; buzz[:]=(np.sign(np.sin(6.28318*155*tt))*.006*((tt%.32)<.2))[:,None]; buzz=lp(buzz,900); k=0
while ring+2.0*k<stop-.05:
    x=np.zeros((int(2.0*SR),2),np.float32); put(x,M_,0); put(x,buzz,0); a=ring+2.0*k; m=int((stop-a)*SR)
    if m<len(x): x=x[:max(1,m)]; f=min(len(x),int(.01*SR)); x[-f:]*=np.linspace(1,0,f)[:,None]
    near(x,a); k+=1
# he who was with her counts, she laughs: heard through the glass before, and then as if one stood beside them
x,r=sf.read('/home/claude/cut/say/long3_v.wav',dtype='f4'); P=voice('long',3)[1]; y,_=voice('long',3); c0=[p for p in P if p[0]>P[-1][0]-3.2]; y=y[int(max(0,c0[0][0]-.03)*SR):]; y=fx.two(y*.55,.35)
near(garage(y,.42,2.2),wall-.27,.62); [near(garage(game('child',k,db=v),.42,2.2),t,1,p) for k,t,v,p in (('gig1',wall-.4,-27,-.2),('gig4',Z[3]-1.35,-25,.1),('gig3',Z[3]-.2,-27,-.1),('gig2',Z[3]+.95,-29,.05))]
# everything stands still: what rang goes on ringing in the big room, and a very low note under it
def low(sec,seed=8):
    n=int(sec*SR); t=np.arange(n)/SR; g=np.random.default_rng(seed); x=.5*np.sin(6.28318*41.2*t)+.35*np.sin(6.28318*61.9*t+.6*np.sin(6.28*.13*t))+.22*np.sin(6.28318*82.6*t+1); w=ss.sosfilt(ss.butter(2,[90,340],'bandpass',fs=SR,output='sos'),g.standard_normal(n))*.5; e=np.minimum(1,t/1.4)*np.minimum(1,(sec-t)/.03); return np.stack([(x+w*np.sin(6.28*.07*t+p)**2)*e*.030 for p in (0,1.3)],1).astype(np.float32)
near(low(go-stop),stop); near(garage(real(886834,.0,1.4,.001,.8,-22,peak_=True,hi=900),.8,2.4),stop) if there(886834) else None
# his little radio, down there
r_=fx.air(seat-hid+.25); f=int(.4*SR); r_[:f]*=np.linspace(0,1,f)[:,None]; r_[-f:]*=np.linspace(1,0,f)[:,None]; near(r_*.8,hid-.1,1,-.4)
# ---------- and it goes on. a moment, and it is quiet
if all(map(there,(675274,369054,675288,182474,426021,712918))): H_=hit(N,cut,.42,.34)
else: # out of the tall man's story, where one hears the same from the other side
    J=json.load(open('/home/claude/b4/m/d/past/cues.json'))['long']; c=J['at'][1]; X=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i','/home/claude/b4/m/d/past/long.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2); X=X[int((c-.64)*SR):int((c+1.25)*SR)].copy(); H_=np.zeros((N,2),np.float32); put(H_,X,cut-.64,.95)
g0=int(go*SR); H_[:g0]=0; f=int(.02*SR); H_[g0:g0+f]*=np.linspace(0,1,f)[:,None]; F+=H_; E_=motor(cut-go,((0,.55),(cut-go,.7)),((0,1.),(cut-go,1.2))); f=int(.004*SR); E_[-f:]*=np.linspace(1,0,f)[:,None]; near(E_*1.4,go)
# ---------- the lamps go on and off, water drips. the handle, once. then he goes: backwards, round the corner
rel=(lambda a,b:garage(ticks(N,a,b,-18),.30,1.8)[:N]) if there(490543) else None
def tick(v,f0): n=int(.05*SR); t=np.arange(n)/SR; return fx.two((np.sin(6.28318*f0*t)*np.exp(-t/.004)+.5*np.sin(6.28318*f0*2.6*t)*np.exp(-t/.0018)).astype(np.float32)*v,.1)
if rel: F+=rel(hz,off+.55)
else:
    k=0
    while hz+k*HZ<off+.5: near(garage(tick(.10,1480),.30,1.8),hz+k*HZ); near(garage(tick(.07,1190),.30,1.8),hz+k*HZ+HZ*.5); k+=1
def plip(seed): # a drop into a puddle: it rises as it closes
    g=np.random.default_rng(seed); n=int(.16*SR); t=np.arange(n)/SR; f=g.uniform(620,1150); x=np.sin(6.28318*(f*t+f*g.uniform(1.6,3.2)*t*t))*np.exp(-t/g.uniform(.018,.034))*np.minimum(1,t/.0012); k=int(.004*SR); x[:k]+=g.standard_normal(k)*.25*np.exp(-np.arange(k)/60); return fx.two((x*.030*g.uniform(.45,1.)).astype(np.float32),g.uniform(-.7,.7))
if there(249806) and there(696438): F+=garage(drips(N,hz,them+.3,-30),.4,2.)[:N]
else:
    g=np.random.default_rng(3); t=hz+.7; k=0
    while t<them+.3: near(garage(plip(k),.55,2.),t); t+=g.uniform(.7,2.4); k+=1
near(game('sounds','latch',db=-25,peak_=True),L[7]+2.25,1,-.5); near(real('/tmp/gs_sounds_latch.bin',0,.12,.002,.05,-31,peak_=True),L[7]+2.95,1,-.5)
near(game('voices','breath',db=-37)[:int(2.4*SR)]*np.linspace(1,0,int(2.4*SR))[:,None].astype(np.float32) if len(game('voices','breath',db=-37))>int(2.4*SR) else game('voices','breath',db=-37),hz+.35)
g_=motor(5.2,((0,.16),(.35,.34),(1.6,.95),(2.6,1.0),(5.2,.8)),((0,.1),(1.2,.7),(2.6,1.),(5.2,.8))); t=np.arange(len(g_))/SR; g_*=(np.interp(t,[0,.12,1.0,2.4,4.2,5.2],[0,1,.85,.34,.07,0]))[:,None].astype(np.float32); g_=garage(lp(g_,2600),.55,2.4); near(g_*2.1,off+.02,1,.1)
# ---------- her father: he comes running, and then he does not run any more
[near(garage(game('sounds',f's{i%6}',db=-31+1.35*i,peak_=True),.45,2.0),dad-1.70+i*.235,1,.5-i*.05) for i in range(8)]; near(garage(game('sounds','s1',db=-23,peak_=True,st=-3),.45,2.),dad+.25); near(garage(game('sounds','thud',db=-27,peak_=True,st=-2,hi=600),.5,2.),dad+.33); near(game('hall','lamp',db=-30),dad); near(low(home-dad+.2,9)*.9,dad-.15)
near(game('hall','lamp',db=-28),dark)
# ---------- it gets light. far away somebody is coming
if there(587372): near(real(587372,.2,8.,.8,1.5,-43),home+.15)
def siren(sec): # two streets away
    n=int(sec*SR); t=np.arange(n)/SR; f=690+230*np.sin(6.28318*.36*t-1.2); ph=np.cumsum(f)/SR; x=np.sin(6.28318*ph)+.35*np.sin(6.28318*2*ph)+.16*np.sin(6.28318*3*ph); x=x*np.minimum(1,t/2.6)*np.minimum(1,(sec-t)/1.2)*(1+.18*np.sin(6.28318*.9*t+2)); return lp(fx.two((x*.0062).astype(np.float32),.45),1500)
if not there(469363): near(garage(siren(end-Z[11]+.3),.9,2.6),Z[11]-.5)
if there(469363): near(real(469363,1.,15.,2.5,2.,-38,hi=1500)[:int((end-Z[11]+.4)*SR)],Z[11]-.4,1,.5)
# ---------- the box, until it happens; the cellos when somebody comes for her
turn=dad-.45; q_=62; O_=dict(key=0,q=q_,seed=17,duet=1,skip=8,q2=q_); M1,_,_=cue(end-.4,a0+.4+16*60/q_,dict(O_,start=a0+.4)); M,S,info=cue(end-.4,turn,dict(O_,start=turn-32*60/q_,skip=0,q2=64)); # they begin at the beginning of what they sing, and are where it hurts most when all of them stand there
M1,M,S=fit(M1,N),fit(M,N),fit(S,N); k=int(stop*SR); f=int(.05*SR); gate=np.zeros(N,np.float32); gate[int(a0*SR):k]=1; gate[k:k+f]=np.linspace(1,0,f); M=M1*gate[:,None]+M*ramp((0,0),(turn-.3,0),(turn-.05,1)); S=S*ramp((0,0),(turn-.6,0),(turn-.1,1))
A=np.zeros((N,2),np.float32); sp=np.zeros(N)
for i,(x,P) in enumerate(V): put(A,fx.two(x),L[i],1); k=int(L[i]*SR); sp[k:k+len(x)]=1
d=ss.sosfiltfilt(ss.butter(1,1.1,'lowpass',fs=SR,output='sos'),sp); d=(1-.30*np.clip(d,0,1)).astype(np.float32)[:,None]; Y=mix(M*d*.55,S*d*.92,.20,.42,.092,.60); A=hall(A,1.5,.060,9,.014,3600); F=F*(1-.55*(1-d)/.30*.45); Z_=fit(Y,N)+fit(A,N)+fit(F,N); f=int(1.4*SR); Z_[-f:]*=np.linspace(1,0,f)[:,None]; Z_=Z_[:int(end*SR)]; f=int(1.0*SR); Z_[-f:]*=(np.linspace(1,0,f)**1.5)[:,None]; m=np.abs(Z_).max(); Z_=np.where(np.abs(Z_)>.70,np.sign(Z_)*(.70+.25*np.tanh((np.abs(Z_)-.70)/.25)),Z_).astype(np.float32)
db=lambda x:round(20*np.log10(RMS(x)),1); v=sp[:len(Z_)]>0; print('len',round(end,2),'lines',[round(q,1) for q in L],'marks',[round(q,2) for q in at_],'turn',round(turn,1),info,'peak',round(float(m),2)); print('voice',db(A[:len(Z_)][v]),'music under it',db(fit(Y,len(Z_))[v]),'rest under it',db(F[:len(Z_)][v]),'rest alone',db(F[:len(Z_)][~v]))
sf.write(OUT+w+'.wav',Z_,SR); np.save('/tmp/F_me.npy',F[:len(Z_)]); json.dump(dict(len=round(end,2),say=[[round(L[i],2),round(Z[i],2),T_[i],words(V[i][1],T_[i])] for i in range(n_)],at=[round(float(q),2) for q in at_],stay=1.2),open(OUT+w+'.json','w'),ensure_ascii=False)
