# recordings -> short, even, small sounds for the game; and those that are worked out: the rattle of a throat, a whistled old song
import numpy as np,subprocess,json,base64,os
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly
from spec import load
SR=32000; O={}; rng=np.random.default_rng(5)
def L(i): return load(i,SR)
def flt(x,lo=None,hi=None,o=2):
    if lo: x=sosfiltfilt(butter(o,lo,'high',fs=SR,output='sos'),x)
    if hi: x=sosfiltfilt(butter(o,hi,'low',fs=SR,output='sos'),x)
    return x
def pitch(x,r): n=int(len(x)/r); return np.interp(np.arange(n)*r,np.arange(len(x)),x)
def fade(x,a=.005,b=.05): x=x.copy(); n=int(a*SR); m=int(b*SR); x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m)**1.5; return x
def even(x,rms=.16,pk=.89):
    r=np.sqrt((x[np.abs(x)>np.abs(x).max()*.05]**2).mean())+1e-9; x=x*rms/r; k=np.abs(x).max(); return np.tanh(x/pk*1.0)*pk if k>pk else x
def seg(i,a,b): x=L(i); return x[int(a*SR):int(b*SR)]
def onsets(x,n,gap=.15,win=.35,pre=.01):
    e=np.abs(flt(x,300)); k=int(.004*SR); e=np.convolve(e,np.ones(k)/k,'same'); out=[]; e=e.copy()
    for _ in range(n): p=int(e.argmax()); out.append(p); e[max(0,p-int(gap*SR)):p+int(gap*SR)]=0
    return [x[max(0,p-int(pre*SR)):p+int(win*SR)] for p in out]
def loopy(x,c=.5): # the end runs over into the beginning
    n=int(c*SR); y=x[n:].copy(); t=np.linspace(0,1,n); y[-n:]=y[-n:]*np.cos(t*np.pi/2)+x[:n]*np.sin(t*np.pi/2); return y
def put(k,x,kb=56): x=np.clip(x,-1,1).astype(np.float32); p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a',f'{kb}k','-f','mp3','-'],input=x.tobytes(),capture_output=True); assert p.returncode==0,p.stderr; O[k]=base64.b64encode(p.stdout).decode(); print(k,round(len(x)/SR,2),'s',len(p.stdout),'rms',round(float(np.sqrt((x**2).mean())),3),'peak',round(float(np.abs(x).max()),2)); return x
# the tall one: joints
for k,x in enumerate(onsets(L('326930'),4,.4,.16)): put(f'kn{k}',even(fade(flt(x,120),.001,.08),.2),48)
b=L('160828'); put('bone0',even(fade(flt(pitch(b[int(.35*SR):int(1.75*SR)],.86),90),.004,.25),.15)); put('bone1',even(fade(flt(pitch(b[int(6.95*SR):int(8.35*SR)],.82),90),.004,.25),.15))
g=L('261336'); g=flt(pitch(g,.80),45); put('moan',even(fade(g,.05,.3),.2))
# under the sheet: breath through cloth
x=flt(L('426229'),90,1700); x=pitch(x,.84); put('breath',even(loopy(x[int(.1*SR):int(10.4*SR)],.6),.13),48)
c=L('389805'); c=flt(pitch(c,.55),70,3600); put('cloth',even(fade(c[:int(1.9*SR)],.02,.6),.15))
d=L('221650'); put('drag',even(fade(flt(pitch(d[int(3.45*SR):int(4.65*SR)],.8),70,4200),.08,.3),.13),48); put('drag2',even(fade(flt(pitch(d[int(5.65*SR):int(6.85*SR)],.76),70,4200),.08,.3),.13),48)
s=L('110141')[:int(1.5*SR)]; put('muffle',even(fade(flt(pitch(s,.72),60,1500),.02,.3),.24))
# the crawling one: the rattle of a throat, wet hands, a shriek
def rattle(T):
    n=int(T*SR); x=np.zeros(n); t=.05; f0=rng.uniform(20,26)
    while t<T-.08:
        q=t/T; rate=f0*(1+.35*np.sin(q*9.3)+.2*np.sin(q*31)); a=(.55+.45*np.sin(q*7.1+1)**2)*rng.uniform(.6,1); m=int(.07*SR); u=np.arange(m)/SR; w=rng.uniform(.93,1.07); s_=sum(A*np.exp(-u*D)*np.sin(2*np.pi*F*w*u+rng.uniform(0,.6)) for F,A,D in((430,1,95),(980,.62,140),(1720,.34,190),(2650,.22,260))); s_+=rng.normal(size=m)*np.exp(-u*420)*.5; i=int(t*SR); x[i:i+m]+=s_[:max(0,min(m,n-i))]*a; t+=1/rate*rng.uniform(.82,1.2)
        if rng.random()<.018: t+=rng.uniform(.15,.5)
    br=flt(rng.normal(size=n),300,2600)*.05*(1+np.sin(np.arange(n)/SR*2*np.pi*.45)); return flt(x+br,110,7000)
put('rattle',even(loopy(rattle(7.2),.4),.13),56)
s=L('433735'); put('shriek',even(fade(flt(pitch(s[int(8.1*SR):int(10.9*SR)],1.04),180),.02,.5),.22),64); put('shriek2',even(fade(flt(pitch(s[int(12.6*SR):int(15.3*SR)],.96),180),.02,.4),.22),64)
for k,i in enumerate(('166963','166970','166985')): y=L(i); y=y[:int(.62*SR)] if k<2 else y[int(.5*SR):int(1.05*SR)]; put(f'slap{k}',even(fade(flt(y,80),.002,.15),.15),48)
# the guard: keys, a roar out of a hole, an old song whistled slowly
y=L('412036'); K=onsets(y,3,.7,.75,.05); 
for k,v in enumerate(K): put(f'keys{k}',even(fade(flt(v,900),.02,.25),.09),48)
r=L('185069'); put('roar',even(fade(flt(pitch(r[int(7.1*SR):int(9.7*SR)],.92),45),.02,.4),.24)); put('growl',even(fade(flt(pitch(r[int(11.2*SR):int(14.1*SR)],.85),45),.05,.5),.2))
def whistle():
    N={5:659.26,6:739.99,1:880.,2:987.77,3:1108.73}; M=[(5,1.5),(6,.5),(5,.5),(6,.5),(1,1.5),(2,.5),(1,.5),(2,.5),(3,1),(2,.5),(3,.5),(1,.5),(6,.5),(5,1.5),(6,.5),(5,.5),(6,.5),(1,1.5),(2,.5),(1,.5),(2,.5),(3,1),(2,.5),(1,.5),(6,.5),(5,.5),(1,1.5),(2,.5),(1,1),(1,2.6),(0,1.8)]; B=.92; T=sum(d for _,d in M)*B; n=int(T*SR); f=np.zeros(n); a=np.zeros(n); t=0; last=N[5]
    for note,d in M:
        i,j=int(t*SR),min(n,int((t+d*B)*SR)); m=j-i; u=np.arange(m)/SR
        if note: F=N[note]*2**(-.012+rng.normal()*.006); g=np.clip(u/.075,0,1); g=g*g*(3-2*g); vib=2**(np.sin(2*np.pi*5.1*u)*np.clip((u-.25)/.5,0,1)*.0105); f[i:j]=(last+(F-last)*g)*vib; e=np.minimum(1,u/.05)*np.minimum(1,(m/SR-u)/.07); a[i:j]=(.62+.38*np.exp(-u*1.1))*np.clip(e,.12,1); last=F
        else: f[i:j]=last; a[i:j]=0
        t+=d*B
    k=int(.03*SR); a=np.convolve(a,np.ones(k)/k,'same'); ph=2*np.pi*np.cumsum(f)/SR; x=np.sin(ph)+.045*np.sin(2*ph+.4)+.012*np.sin(3*ph); nz=flt(rng.normal(size=n),500,4200); nz2=np.sin(ph+np.cumsum(rng.normal(size=n))*.05); return (x*.9+nz2*.12+nz*.05)*a
put('song',even(whistle(),.11),48)
# the woman: sobbing, the breath she takes, the scream
w=L('364481'); w=flt(pitch(w,.86),130,6500); w=np.concatenate([fade(w,.02,.2),np.zeros(int(1.1*SR)),fade(flt(pitch(L('364481'),.80),130,6000),.02,.2)*.8,np.zeros(int(1.6*SR))]); put('sob',even(w,.12),56)
put('gasp',even(fade(flt(pitch(L('65620'),1.12),160),.03,.15),.2)); put('scream',even(fade(flt(L('104031'),200)[:int(3.4*SR)],.01,.8),.25),64); put('scream2',even(fade(flt(L('110140'),160),.005,.12),.3),64); put('hiss',even(fade(flt(pitch(L('389708')[int(1.05*SR):int(3.*SR)],.9),120),.02,.3),.24),64); put('scream3',even(fade(flt(pitch(L('104032'),.82),90)[:int(2.6*SR)],.01,.5),.25),64)
json.dump(O,open('voices.json','w')); print('all',sum(len(v) for v in O.values()))
