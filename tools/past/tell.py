# tell.py who… : his own words, the music box and the cellos, and the small sounds between -> out/who.wav, and when everything happens -> out/who.json
import sys,json,os,re; sys.path.insert(0,'/home/claude/cut'); from music import *; import fx; from story import S as STORY
OUT='/home/claude/cut/out/'; os.makedirs(OUT,exist_ok=True); PICK=json.load(open('/home/claude/cut/pick.json')) if os.path.exists('/home/claude/cut/pick.json') else {}
# how the tune goes for each of them | the pause before each line
O={'crawler':dict(m=dict(key=0,q=66,seed=11),gap=[2.7,1.0,1.1,1.9,1.4,2.0],tail=5.2),'woman':dict(m=dict(key=3,q=63,tune='B',seed=12,duet=1),gap=[2.8,1.0,1.1,1.3,1.4,1.5],tail=5.4),'cover':dict(g=.68,m=dict(key=-2,q=60,seed=13),gap=[2.8,1.2,1.2,1.2,1.5,2.0],tail=6.4),'boxer':dict(m=dict(key=-3,q=60,seed=14),gap=[2.7,1.2,1.2,1.3,1.1,2.0],tail=5.6),'guard':dict(m=dict(key=0,q=68,tune='C',seed=15,home=0),gap=[2.7,1.0,1.1,1.3,2.1,2.1],tail=5.4),'long':dict(m=dict(key=3,q=63,seed=16,duet=1,skip=8,q2=66),gap=[2.8,1.0,1.4,1.1,1.6,3.6],tail=8.8)}
RMS=lambda x:np.sqrt((x**2).mean()+1e-12)
def voice(w,i):
    n=PICK.get(f'{w}{i}',f'{w}{i}_1'); x,r=sf.read(f'/home/claude/cut/say/{n}.wav',dtype='f4'); x=x if x.ndim==1 else x.mean(1); h=int(.01*r); e=np.array([RMS(x[k:k+h]) for k in range(0,len(x)-h,h)]); on=np.where(e>.030*e.max())[0]; a,b=max(0,on[0]*h-int(.04*r)),min(len(x),(on[-1]+1)*h+int(.16*r)); x=x[a:b]
    x=ss.resample_poly(x,147,80).astype(np.float32); x=ss.sosfilt(ss.butter(2,75,'highpass',fs=SR,output='sos'),x).astype(np.float32); f=int(.010*SR); x[:f]*=np.linspace(0,1,f); f=int(.12*SR); x[-f:]*=np.linspace(1,0,f)**1.4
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
def when(L,end,q,start=1.25): # the cellos come in with one of his lines, as late as the tune can still be played to its end
    B=[]
    for k in (4,3,2):
        for d in (-.25,.4):
            for n in (4,5,6,7,8):
                t=L[k]+d; b=(t-start)/(4*n)
                if abs(np.log(60/b/q))<.20 and t+27.3*b<=end+.6: B.append((k,-abs(np.log(60/b/q)),t))
    return max(B)[2] if B else max(L[2]+.2,end-26.0)
def tell(w):
    o=O[w]; V=[voice(w,i) for i in range(6)]; L=[]; t=0
    for i,(x,P) in enumerate(V): t+=o['gap'][i]; L.append(t); t+=len(x)/SR
    last=t; end=last+o['tail']; turn=when(L,end,o['m']['q']); N=int((end+1.2)*SR); seg=lambda i:[(L[i]+a,L[i]+b) for a,b in V[i][1]]; at=[]; F=np.zeros((N,2),np.float32); near=lambda *a:put(F,*a)
    gate=np.ones(N,np.float32); duckS=np.ones(N,np.float32); T=np.arange(N)/SR
    if w=='long': s=seg(4); cut=s[-1][0]-.02 if len(s)>1 else L[4]+2; at=[s[min(1,len(s)-1)][0],cut]; turn=cut+2.2
    M,S,info=cue(end,turn,o['m'])
    # ---------- what one hears besides
    if w=='crawler':
        s=seg(3); at=[b+.10 for a,b in (s[-3:] if len(s)>=3 else s)]; n=int(3.4*SR); g=np.random.default_rng(3); r=ss.sosfilt(ss.butter(3,[28,140],'bandpass',fs=SR,output='sos'),g.standard_normal(n))*np.interp(np.arange(n)/SR,[0,.25,1.3,3.4],[0,1,.6,0]); near(fx.two((r*.55).astype(np.float32)),L[2]+1.0,1)
        for k,z in enumerate(at): near(hall(fx.knock(k+1,1),2.4,.55,5),z,.44*(1-.18*k)); near(hall(fx.knock(k+4,.7),2.4,.55,5),z+.36,.34*(1-.18*k)) if k<2 else None
    if w in('woman','long'):
        R=fx.rain(end+1); s=seg(2); r=np.ones(N,np.float32)
        if w=='woman': k=s[-1][0] if len(s)>1 else L[2]+3; at=[max(L[2]+1.0,k-2.0),k+.9]; r=np.interp(T,[0,.01,at[0],at[0]+1.6,at[1],at[1]+2.0,end-3,end],[0,1,1,.06,.06,1,1,.25]).astype(np.float32)
        else: r=np.interp(T,[0,.01,L[2]-1.6,L[2]+.4],[0,1,1,0]).astype(np.float32)
        F+=fit(R,N)*(r*.42)[:,None]
    if w=='boxer':
        near(hall(fx.bell(),2.6,.35,6),L[1]-.55,.46); d=max(.24,(L[3]-L[2]-1.4)/10); at=[L[2]+.4,d]; K=lambda v,s:fx.two(fx.modal([(610,.03,1),(1190,.018,.6),(2300,.008,.4)],.2,s)*v)
        for k in range(10): near(hall(K(.10,k+1),1.8,.5,7),at[0]+k*d,.62)
        z=L[5]+2.6; e_=max(.3,(end-L[5]-5)/10)
        for k in range(9): near(hall(K(.10,k+1),2.4,.8,7),z+k*e_,.34)
    if w=='guard':
        near(hall(fx.bell(),2.6,.35,6),L[3]-.45,.50); k=L[3]+1.0; at=[k]
        while k<L[4]-.9: near(hall(fx.phone(.85),1.6,.35,8),k,.36); k+=1.5
    if w=='cover': at=[L[2]-.6]; a=np.interp(T,[0,L[1]-.4,L[2]-1.2,L[2]+.6],[1,1,1,0]).astype(np.float32)[:,None]; M=fit(M,N); z=fx.small(M); z*=RMS(M[:int(L[2]*SR)])/RMS(z[:int(L[2]*SR)])*.80; M=z*np.sqrt(a)+M*np.sqrt(1-a); F+=fit(fx.air(end+1),N)*(a*.26+.030)
    if w=='long': k=int(cut*SR); f=int(.012*SR); gate[k:k+f]=np.linspace(1,0,f); gate[k+f:]=0; b=int(info['spring']*SR); gate[b:]=1; n=int(2.6*SR); g=np.random.default_rng(4); r=np.stack([ss.sosfilt(ss.butter(2,[160,1500],'bandpass',fs=SR,output='sos'),g.standard_normal(n)) for _ in (0,1)],1)*(np.linspace(0,1,n)**3.2)[:,None]; r=r[-min(n,int((cut-at[0]+.5)*SR)):]; near((r*.30).astype(np.float32),cut-len(r)/SR,1)
    M=fit(M,N)*gate[:,None]; S=fit(S,N)
    # ---------- the music steps back while he speaks
    A=np.zeros((N,2),np.float32); sp=np.zeros(N)
    for i,(x,P) in enumerate(V): put(A,fx.two(x),L[i],1); k=int(L[i]*SR); sp[k:k+len(x)]=1
    d=ss.sosfiltfilt(ss.butter(1,1.1,'lowpass',fs=SR,output='sos'),sp); d=(1-.30*np.clip(d,0,1)).astype(np.float32)[:,None]; Y=mix(M*d,S*d,.20,.42,.092,.60)*o.get('g',1); A=hall(A,1.5,.075,9,.018,3600); F=F*(1-.12*(1-d)); n=N; Z=fit(Y,n)+fit(A,n)+fit(F,n); f=int(1.4*SR); Z[-f:]*=np.linspace(1,0,f)[:,None]; Z=Z[:int(end*SR)]; f=int(.8*SR); Z[-f:]*=(np.linspace(1,0,f)**1.5)[:,None]; m=np.abs(Z).max(); Z=np.where(np.abs(Z)>.70,np.sign(Z)*(.70+.25*np.tanh((np.abs(Z)-.70)/.25)),Z).astype(np.float32)
    db=lambda x:round(20*np.log10(RMS(x)),1); print(w,'len',round(end,2),'lines',[round(v,1) for v in L],'turn',round(turn,1),info,'peak',round(float(m),2),'marks',[round(v,2) for v in at]); v=sp[:len(Z)]>0; print('   voice',db(A[:len(Z)][v]),'music under it',db(fit(Y,len(Z))[v]),'music alone',db(fit(Y,len(Z))[~v]),'rest',db(F[:len(Z)]))
    sf.write(OUT+w+'.wav',Z,SR); json.dump(dict(len=round(end,2),say=[[round(L[i],2),round(L[i]+len(V[i][0])/SR,2),STORY[w][i][0]] for i in range(6)],at=[round(float(v),2) for v in at]),open(OUT+w+'.json','w'),ensure_ascii=False)
for w in sys.argv[1:]: tell(w)
