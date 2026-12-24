# the hall: those who watch, blows, the bell. everything from recordings in the public domain -> m/d/hall.json
import numpy as np,subprocess,json,base64,sys
from scipy.signal import butter,sosfiltfilt,fftconvolve
from spec import load
SR=32000; rng=np.random.default_rng(11); D='/home/claude/b4-no-exit/m/d/'; E='/home/claude/karolpiczak/esc-50/audio/'; K='/home/claude/boyquotes/kenney-impact-sounds-for-godot/addons/kenney impact sounds/'; O={}
V={}
for f in ('voices','scare'):
    for k,b in json.load(open(D+f+'.json')).items(): open('/tmp/v.mp3','wb').write(base64.b64decode(b)); V[k]=load('/tmp/v.mp3',SR)
def flt(x,lo=None,hi=None,o=2):
    if lo: x=sosfiltfilt(butter(o,lo,'high',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfiltfilt(butter(o,hi,'low',fs=SR,output='sos'),x,axis=0)
    return x
def pitch(x,r): n=int(len(x)/r); return np.interp(np.arange(n)*r,np.arange(len(x)),x)
def fade(x,a=.005,b=.05):
    x=x.copy(); n=max(1,int(a*SR)); m=max(1,int(b*SR)); s=(slice(None),None) if x.ndim>1 else slice(None); x[:n]*=np.linspace(0,1,n)[s]; x[-m:]*=(np.linspace(1,0,m)**1.5)[s]; return x
def hall(x,sec=1.9,wet=.5,seed=1,damp=2.2): # the echo of a big room full of bodies, both ears a little different
    r=np.random.default_rng(seed); n=int(sec*SR); t=np.arange(n)/SR; out=[]
    for c in range(2):
        h=r.normal(size=n)*np.exp(-6.9*t/sec)*np.minimum(1,t/.02); h=flt(h,120,5200*1.0); h2=flt(h,None,1400); k=np.exp(-t*damp)[...]; h=h*k+h2*(1-k); h/=np.sqrt((h**2).sum()); s=x[:,c] if x.ndim>1 else x; w=fftconvolve(s,h)[:len(s)+n]; d=np.zeros(len(w)); d[:len(s)]=s; out.append(d*(1-wet)+w*wet*1.4)
    return np.stack(out,1)
def put(k,x,kb=64):
    x=np.clip(x,-1,1).astype(np.float32); st=x.ndim>1; p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','2' if st else '1','-i','-','-c:a','libmp3lame','-b:a',f'{kb}k','-write_xing','0','-f','mp3','-'],input=x.tobytes(),capture_output=True); assert p.returncode==0,p.stderr; O[k]=base64.b64encode(p.stdout).decode(); print(k,round(len(x)/SR,2),'s',len(p.stdout)//1024,'KB rms',round(float(np.sqrt((x**2).mean())),3),'peak',round(float(np.abs(x).max()),2)); open(f'/tmp/hall_{k}.mp3','wb').write(p.stdout)
def lvl(x,rms,pk=.92): r=np.sqrt((x**2).mean())+1e-9; x=x*rms/r; m=np.abs(x).max(); return np.tanh(x/pk*1.05)*pk if m>pk else x
def pan(x,p): a=(p+1)*np.pi/4; return np.stack([x*np.cos(a),x*np.sin(a)],1)
def lay(out,x,at,p,g): i=int(at*SR); y=pan(x,p)*g; n=min(len(y),len(out)-i); out[i:i+n]+=y[:n]
def norm(x):
    m=np.abs(x).max() if len(x) else 0
    return x*0 if m<1e-4 else x/(np.sqrt((x[np.abs(x)>m*.05]**2).mean())+1e-9)*.1
# ---- the stands while nothing happens: hundreds who mutter, moan, giggle. round and round without a seam
def crowd(sec,cross=1.5):
    n=int((sec+cross)*SR); out=np.zeros((n+SR*6,2)); src=['moan','moan2','growl','sob','breath','laugh','chuckle','laugh2','yell0','yell2','gasp','muffle']
    w=[.20,.14,.14,.07,.06,.09,.09,.05,.05,.05,.03,.03]; w=np.array(w)/sum(w)
    for i in range(300):
        x=V[src[rng.choice(len(src),p=w)]]; L=int(rng.uniform(.5,1.6)*SR); 
        if len(x)>L+10: a=rng.integers(0,len(x)-L); x=x[a:a+L]
        x=pitch(x,rng.uniform(.72,1.35)); far=rng.uniform(0,1); x=fade(norm(x),.12,.25); x=flt(x,180,900+2600*(1-far)); lay(out,x,rng.uniform(0,sec+cross-.2),rng.uniform(-1,1),(.25+.75*(1-far)**1.5)*rng.uniform(.4,1))
    # real people underneath, far away
    r=load(E+'5-221567-A-22.wav',SR); r=r[int(2.0*SR):int(4.3*SR)]; r2=load(E+'5-221568-A-22.wav',SR); r2=r2[int(2.2*SR):int(4.6*SR)]
    t=0
    while t<sec+cross+1:
        s=[r,r2][rng.integers(2)]; x=fade(pitch(s,rng.uniform(.80,.98)),.7,.7); lay(out,flt(norm(x),150,2600),t,rng.uniform(-.8,.8),.9); t+=.55
    out=hall(flt(out[:n+SR*2],110),1.8,.55,3)[SR//2:]; c=int(cross*SR); m=int(sec*SR); a=out[:m+c].copy(); th=np.linspace(0,np.pi/2,c)[:,None]; a[:c]=a[:c]*np.sin(th)+a[m:m+c]*np.cos(th); return a[:m]
put('crowd',lvl(crowd(11),.115),80)
# ---- they jump up: a good blow, the end
def cheer(sec,k,seed):
    r=np.random.default_rng(seed); n=int(sec*SR); out=np.zeros((n+SR*3,2)); S=[load(E+f,SR) for f in ('5-221567-A-22.wav','5-221568-A-22.wav','2-25292-A-22.wav')]
    for i in range(k):
        x=S[r.integers(3)]; x=x[:int(3.6*SR)]; x=fade(pitch(norm(x),r.uniform(.82,1.12)),.06,1.2); lay(out,flt(x,140,6500),r.uniform(0,.35),r.uniform(-1,1),r.uniform(.5,1))
    for i in range(k*4):
        x=V[['yell0','yell1','yell2','laugh','scream3','moan2'][r.integers(6)]]; x=fade(pitch(norm(x),r.uniform(.70,1.25)),.05,.4); lay(out,flt(x,200,2600),r.uniform(0,sec*.45),r.uniform(-1,1),r.uniform(.12,.42))
    t=np.arange(len(out))/SR; e=np.minimum(1,t/.18)*np.exp(-np.maximum(0,t-sec*.42)/(sec*.30)); return fade(hall(out*e[:,None],2.0,.5,seed)[:n],.01,sec*.35)
put('cheer',lvl(cheer(3.4,8,5),.20),80); put('roar_',lvl(cheer(6.5,14,8),.22),80)
# ---- they draw in their breath, they groan
def ooh(sec,src,up,seed,n_=46):
    r=np.random.default_rng(seed); n=int(sec*SR); out=np.zeros((n+SR*2,2))
    for i in range(n_):
        x=V[src[r.integers(len(src))]]; L=int(sec*.8*SR); x=x[:L] if len(x)>L else x; x=pitch(norm(x),r.uniform(.72,1.25)); m=len(x); q=np.cumsum(1+up*np.linspace(0,1,m)); q=q[q<m-1]; x=np.interp(q,np.arange(m),x); x=fade(x,.07,.3); lay(out,flt(x,160,2400),r.uniform(0,.16),r.uniform(-1,1),r.uniform(.3,1))
    return fade(hall(out,1.5,.5,seed)[:n],.01,.4)
put('ooh',lvl(ooh(1.5,['moan','yell2','moan2','yell0'],-.16,21),.17),64); put('gasp_',lvl(ooh(1.0,['gasp','inhale','gasp'],.10,22,36),.13),64)
# ---- blows. a recorded blow, the smack of leather on top, weight underneath
def blow(f,sl,r1,r2,low,cut,g):
    x=load(K+f,SR); x=pitch(x,r1); y=pitch(V[sl],r2); n=int(cut*SR); o=np.zeros(n+400); a=norm(x)[:n]; o[:len(a)]+=a; b=flt(norm(y),900)[:n]; o[:len(b)]+=b*g; t=load(K+'impact_soft_heavy_00%d.ogg'%(hash(f)%5 if False else int(f[-5])),SR); t=flt(pitch(norm(t),low),None,220)[:n]; o[:len(t)]+=t*1.1; o=o/np.abs(o).max(); return fade(np.tanh(o*1.5)/np.tanh(1.5)*.95,.0004,cut*.55)[:n]
for i,(f,sl) in enumerate([('impact_punch_heavy_000.ogg','slap0'),('impact_punch_heavy_002.ogg','slap1'),('impact_punch_heavy_003.ogg','slap2')]): put(f'big{i}',blow(f,sl,.86,.95,.62,.42,.62),64)
for i,(f,sl) in enumerate([('impact_punch_medium_000.ogg','slap1'),('impact_punch_medium_001.ogg','slap2'),('impact_punch_medium_003.ogg','slap0'),('impact_punch_medium_004.ogg','slap1')]): put(f'jab{i}',blow(f,sl,1.0,1.25,.8,.26,.55),56)
for i,f in enumerate(['impact_soft_medium_000.ogg','impact_soft_medium_002.ogg','impact_soft_medium_004.ogg']): x=load(K+f,SR); s=flt(norm(pitch(V['slap%d'%i],1.45)),1200); n=int(.2*SR); o=np.zeros(n); a=norm(x)[:n]; o[:len(a)]+=a; o[:min(n,len(s))]+=s[:n]*.35; put(f'block{i}',fade(o/np.abs(o).max()*.8,.0004,.1),48)
# ---- somebody falls on the boards
x=load(K+'impact_soft_heavy_001.ogg',SR); y=load(K+'impact_wood_heavy_002.ogg',SR); z=load(K+'impact_plank_medium_001.ogg',SR); n=int(.9*SR); o=np.zeros(n)
for s,r,g,a in [(x,.55,1.2,0),(y,.42,.8,.012),(z,.5,.35,.05),(load(K+'impact_wood_medium_003.ogg',SR),.6,.3,.17)]: q=pitch(norm(s),r)*g; i=int(a*SR); q=q[:n-i]; o[i:i+len(q)]+=q
o=flt(o,35,3800); put('fall',fade(o/np.abs(o).max()*.95,.0005,.4),64)
# ---- breath let out while striking
b=load(E+'5-235593-A-23.wav',SR); e=np.sqrt(np.convolve(b*b,np.ones(1600)/1600,'same')); 
for i,(a,c) in enumerate([(.93,.20),(2.60,.20),(4.02,.22)]): x=b[int(a*SR):int((a+c)*SR)]; x=flt(x,500,7000); x=np.tanh(norm(x)*4)/4; put(f'huff{i}',fade(x/np.abs(x).max()*.8,.008,.12),48)
# ---- cloth and air when an arm goes past
c=V['cloth']; w=pitch(c[int(.2*SR):int(1.2*SR)],2.6); n=int(.26*SR); w=w[:n] if len(w)>=n else np.pad(w,(0,n-len(w))); t=np.linspace(0,1,n); w=flt(norm(w),350,5200)*np.sin(np.pi*t**.8)**2.2; put('swish',w/np.abs(w).max()*.8,48)
# ---- the bell at the side of the ring
def bell(ts):
    x=load(K+'impact_bell_heavy_002.ogg',SR); n=int((ts[-1]+1.9)*SR); o=np.zeros(n)
    for a in ts: i=int(a*SR); q=pitch(norm(x),1.28); q=q[:n-i]; o[i:i+len(q)]+=q
    return fade(hall(flt(o,250)/np.abs(o).max(),1.4,.28,31)[:n],.0004,1.0)
put('bell1',lvl(bell([0]),.14),64); put('bell3',lvl(bell([0,.42,.84]),.15),64)
# ---- a switch as big as a hand: a row of lamps comes on
x=load(K+'impact_metal_heavy_000.ogg',SR); y=load(K+'impact_plate_heavy_003.ogg',SR); n=int(1.5*SR); o=np.zeros(n)
for s,r,g,a in [(x,.52,1.0,0),(y,.60,.6,.004),(load(K+'impact_generic_light_002.ogg',SR),.8,.5,0)]: q=pitch(norm(s),r)*g; i=int(a*SR); q=q[:n-i]; o[i:i+len(q)]+=q
o=hall(flt(o/np.abs(o).max(),50,5000),1.9,.42,41,1.4)[:n]; put('lamp',lvl(fade(o,.0004,.8),.13),64)
json.dump(O,open(D+'hall.json','w'),separators=(',',':')); import os; print(len(O),os.path.getsize(D+'hall.json')//1024,'KB')
