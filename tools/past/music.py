# the same sad tune for all of them, each time a little different: a music box alone, then the cellos come in under it where it hurts most, and at the end the spring runs down before the last note.
# the box is worked out from what a steel tine does when a pin lets go of it; the strings are recordings of the Versilian Studios Chamber Orchestra 2 CE (CC0)
import sys,json; sys.path.insert(0,'/home/claude/vl'); from lib import *
PITCH=json.load(open('/home/claude/cut/pitch.json'))
# ---------- the box
def body(n=int(.35*SR),seed=5): # the wooden case it stands in
    g=np.random.default_rng(seed); t=np.arange(n)/SR; h=np.zeros(n)
    for f,q,a in ((196,.050,.8),(318,.045,1),(472,.040,.9),(655,.034,.8),(905,.028,.7),(1240,.022,.55),(1710,.018,.42),(2380,.013,.32),(3350,.009,.22)): h+=a*np.sin(6.28318*f*t+g.random()*6.28)*np.exp(-t/q)
    return h/np.sqrt((h**2).sum())
CASE=body()
class Box:
    def __init__(s,seed=1): s.g=np.random.default_rng(seed); s.d={}; s.late={}
    def tine(s,p,v): # p: which note, v: how far the pin bends it before it lets go
        g=s.g; c=s.d.setdefault(p,(g.normal(0,3.2),g.uniform(.0006,.0019),g.uniform(6.05,6.5),g.random(4)*6.28)); f=440*2**((p-69+c[0]/100)/12); T=min(5.2,2.7*(880/f)**.62); n=int(min(T*1.15,5.5)*SR); t=np.arange(n)/SR
        x=np.sin(6.28318*f*t+c[3][0])*np.exp(-6.9*t/T)+.34*np.sin(6.28318*f*(1+c[1])*t+c[3][1])*np.exp(-6.9*t/(T*.8)) # it swings in two directions, and they do not quite agree
        x+=(.20+.16*v)*np.sin(6.28318*f*c[2]*t+c[3][2])*np.exp(-6.9*t/.30)*(f*c[2]<15000)+.09*v*np.sin(6.28318*f*17.2*t+c[3][3])*np.exp(-6.9*t/.05)*(f*17.2<17000)+.030*np.sin(6.28318*2.003*f*t)*np.exp(-6.9*t/(T*.45))
        k=int(.0007*SR); x[:k]*=np.linspace(0,1,k); m=int(.004*SR); q=g.standard_normal(m)*np.exp(-np.arange(m)/(.0009*SR)); q=np.diff(q,prepend=0); x[:m]+=q*.11*(.4+v); return (x*v*min(1.25,(900/f)**.28)).astype(np.float32)
    def play(s,M,notes): # notes: (when, which, how hard). the pin damps the tine a moment before it plucks it again
        by={}
        for t,p,v in sorted(notes): j=s.late.setdefault(p,s.g.normal(0,.007)); by.setdefault(p,[]).append((max(0,t+j+s.g.normal(0,.0025)),v))
        for p,L in by.items():
            pan=np.clip((p-82)/34,-.5,.5)
            for i,(t,v) in enumerate(L):
                x=s.tine(p,v)
                if i+1<len(L):
                    n=int((L[i+1][0]-t-.045)*SR)
                    if 0<n<len(x): k=int(.018*SR); x=x[:n+k].copy(); x[-k:]*=np.linspace(1,0,k)
                put(M,np.repeat(x[:,None],2,1),t,1,pan)
def cased(M): return np.stack([.62*M[:,c]+.75*ss.fftconvolve(M[:,c],CASE)[:len(M)] for c in (0,1)],1).astype(np.float32)
def works(n,speed,seed=2): # the little wheels in it: a whirr and a tick, as fast as the drum turns
    g=np.random.default_rng(seed); t=np.arange(n)/SR; sp=np.interp(t,[a for a,_ in speed],[b for _,b in speed]); w=ss.sosfilt(ss.butter(2,[900,3800],'bandpass',fs=SR,output='sos'),g.standard_normal(n)); w*=.0011*sp*(1+.35*np.sin(6.28318*np.cumsum(3.1*sp)/SR)); ph=np.cumsum(11.5*sp)/SR; o=w.astype(np.float32); last=-1
    for k in np.where(np.diff(np.floor(ph))>0)[0]:
        m=int(.010*SR)
        if k+m<n: a=.0065*g.uniform(.5,1.1); q=np.arange(m)/SR; o[k:k+m]+=(a*np.exp(-q/.0011)*np.sin(6.28318*g.uniform(2300,3000)*q)).astype(np.float32)
    return np.repeat(cased(np.repeat(o[:,None],2,1))[:,:1],2,1)
def wind(n=int(1.3*SR),seed=4): # somebody turns the key: three times, and lets go
    g=np.random.default_rng(seed); o=np.zeros(n,np.float32)
    for a in (.02,.40,.78):
        for k in range(6): i=int((a+k*.043+g.normal(0,.003))*SR); m=int(.02*SR); q=np.arange(m)/SR; f=g.uniform(1500,2300); o[i:i+m]+=(.055*g.uniform(.6,1)*np.exp(-q/.0022)*(np.sin(6.28318*f*q)+.5*np.sin(6.28318*f*2.7*q))).astype(np.float32)[:max(0,min(m,n-i))]
    return cased(np.repeat(o[:,None],2,1))
# ---------- the strings
_c={}
def rec(p):
    if p not in _c: x=onset(load(p),-26); _c[p]=x/np.sqrt((x[int(.6*SR):int(3*SR)]**2).mean())
    return _c[p]
def near(kind,p,v): # the recording that has to be bent least
    L=[(abs(q-p),f,q) for f,q in PITCH.items() if kind in f and f'_v{v}' in f]; return min(L)[1:]
def line(M,kind,notes,g=1,pan=0,top=3,glide=.35,seed=9): # notes: (when, how long, which, how loud at its start, how loud at its end), one bow after the other
    r=np.random.default_rng(seed); prev=None
    for t,d,p,a,b in notes:
        n=int((d+.30)*SR); s=np.arange(n)/SR; st=np.zeros(n)
        if prev is not None and abs(prev[1]-p)<8 and t-prev[0]<.06: st=(prev[1]-p)*glide*np.exp(-s/.045) # the finger slides
        st=st+r.normal(0,.03)+.05*np.sin(6.28*.21*s+r.random()*6); y=np.zeros((n,2),np.float32); dyn=np.interp(s,[0,d*.55,d+.3],[a,max(a,b)*1.04,b]); k=np.clip((dyn-.25)/.6,0,1)
        for v,w in ((1,np.sqrt(1-k*.96)),(top,np.sqrt(k))):
            f,q=near(kind,p,v); x=rec(f); o=int(r.uniform(.10,.5)*SR) if prev is not None else 0; x=x[o:]; z=bend(x,st+(p-q)); z=fit(z,n); y+=z*w[:,None].astype(np.float32)
        e=np.minimum(1,s/(.10 if prev is not None else .26))*np.clip((d+.24-s)/.22,0,1); y*=(e*dyn**1.25)[:,None].astype(np.float32); put(M,y,max(0,t-.05),g*.085,pan); prev=(t+d,p)
# ---------- the tune: (beat, note, how hard), in A minor
A=[[(0,88,.9),(1.5,86,.6),(2,84,.8),(3,83,.55),(3.5,84,.6)],[(0,83,.85),(1.5,81,.5),(2,79,.7)],[(0,81,.7),(1,84,.7),(2,88,.95),(3.5,86,.55)],[(0,86,.8),(1,84,.6),(2,79,.7)],[(0,81,.65),(1,86,.75),(2,89,1),(3.5,88,.55)],[(0,88,.8),(1.5,83,.5),(2,80,.65),(3,83,.55)]]
B=[[(0,84,.8),(1,86,.6),(2,88,.85)],[(0,83,.8),(2,79,.6),(3,81,.5)],[(0,81,.7),(1,83,.6),(2,84,.7),(3,88,.75)],[(0,86,.85),(2,84,.6)],[(0,89,.95),(1,88,.6),(2,86,.7),(3,81,.55)],[(0,83,.8),(1,84,.5),(2,83,.6),(3,80,.6)]]
C=[[(0,88,.85),(1,86,.55),(1.5,84,.6),(2,79,.75)],[(0,86,.8),(1,84,.55),(1.5,83,.6),(2,79,.7)],[(0,84,.7),(1,88,.75),(2,93,.9),(3.5,91,.55)],[(0,89,.8),(1,88,.6),(2,84,.7)],A[4],A[5]]
LOW={'Am':[69,76,81,76],'Em/G':[67,71,76,71],'F':[65,72,76,72],'C/E':[64,72,79,72],'Dm':[62,69,77,69],'E7':[64,71,74,71],'C':[72,76,79,76],'G/B':[71,74,79,74],'E7b':[64,68,74,71],'Am/C':[60,69,76,69]}
CH_A=['Am','Em/G','F','C/E','Dm','E7']; CH_C=['C','G/B','Am','F','Dm','E7']; CH_B=['F','C/E','Dm','Am/C','E7b'] # and where the cellos sing
SING=[(0,1.5,57,.45,.60),(1.5,.5,60,.55,.6),(2,2,65,.62,.80),(4,2,64,.72,.66),(6,1,62,.60,.6),(7,1,60,.56,.55),(8,1,62,.60,.68),(9,1,65,.70,.80),(10,2,69,.92,.98),(12,2,64,.86,.66),(14,1,62,.60,.55),(15,1,60,.52,.5),(16,2,59,.55,.6),(18,2,56,.56,.42),(20,6,57,.50,.06)]
BASS=[(0,4,41,.5,.55),(4,4,40,.55,.5),(8,4,38,.55,.65),(12,4,36,.62,.5),(16,4,40,.55,.45),(20,6,45,.42,.05)]
HIGH=[(0,4,72,.30,.40),(4,4,72,.40,.42),(8,4,74,.42,.62),(12,4,72,.60,.42),(16,4,71,.40,.32),(20,5,69,.28,.04)]
DUET=[(0,2,72,.35,.45),(2,2,69,.45,.6),(4,2,67,.6,.55),(6,2,72,.5,.5),(8,2,74,.5,.65),(10,2,77,.75,.85),(12,2,76,.8,.6),(14,2,72,.5,.5),(16,4,71,.5,.4),(20,6,72,.38,.04)]
def cue(end,turn,o=None): # end: how long it may be, turn: when the cellos come in (seconds)
    o=o or {}; key=o.get('key',0); T=dict(A=A,B=B,C=C)[o.get('tune','A')]; ch=CH_C if o.get('tune')=='C' else CH_A; start=o.get('start',1.25); want=o.get('q',64); n=min((4,5,6,7,8),key=lambda k:abs(np.log(60*4*k/(turn-start)/want))); beat=(turn-start)/(4*n); N=int((end+1.5)*SR); M=np.zeros((N,2),np.float32); S=np.zeros((N,2),np.float32); X=[]
    g=np.random.default_rng(o.get('seed',7)); order=list(range(6)); seq=[order[i] for i in range(6)] if n==6 else [0,1,2,3][:4] if n==4 else [0,1,2,3,5] if n==5 else [0,1,2,3,4,5,4][:7] if n==7 else [0,1,2,3,0,1,4,5]
    at=lambda b:start+b*beat; sk,b2=o.get('skip',0),60/o['q2'] if o.get('q2') else beat; to=lambda b:turn+(b-sk)*b2 # the second half may begin later in the tune, and be a little quicker
    for i,b in enumerate(seq):
        for q,p,v in T[b]: X.append((at(i*4+q),p+key,.62*v))
        L=LOW[ch[b]]; pat=((0,0),(2,2)) if i<2 else ((0,0),(1,1),(2,2),(3,3)) if i<n-1 else ((0,0),(1,1),(1.5,2),(2,3),(3,1))
        for q,k in pat: X.append((at(i*4+q),L[k]+key+(12 if L[k]+key<62 else 0),.34*g.uniform(.85,1.05)))
    for i,c in enumerate(CH_B): # under the cellos it only goes round
        if i*4<sk: continue
        L=LOW[c]; up=[L[0]+12,L[1]+12,L[2]+12,L[1]+12]
        for k in range(8): X.append((to(i*4+k*.5),up[k%4]+key,.30*(1.15 if k%4==0 else .9)*g.uniform(.85,1.1)*(1-.10*i)))
        if i in (0,2): X.append((to(i*4+2),(88 if i==0 else 93)+key,.42))
    # the spring runs down: the beginning of the tune once more, slower and slower, and its last note does not come
    t=to(20)+b2*.5; d=b2; ends=[(88,.5),(86,.36),(84,.44),(83,.34),(81,.40),(80,.30)] if not o.get('home') else [(88,.5),(86,.36),(84,.44),(83,.34),(80,.36),(81,.42)]; lastt=t
    for k,(p,v) in enumerate(ends):
        if t>end-1.2: break
        X.append((t,p+key,v)); 
        if k in (0,2): X.append((t+.01,(69 if k==0 else 64)+key+(12 if 64+key<60 else 0),.26))
        lastt=t; d*=1.17+.05*k; t+=d
    bx=Box(o.get('seed',7)); bx.play(M,X); M=cased(M); sp=[(0,1),(to(20),1),(lastt,.35),(lastt+.5,0),(end+2,0)]; M+=works(N,sp); w=wind(); put(M,w,0,.8*(start>=1.2)) 
    tb=lambda L,oct=0:[(to(b),du*b2,p+key+oct,a,e) for b,du,p,a,e in L if b>=sk]
    if o.get('strings',1):
        up=0 if key<4 else -0; line(S,'Cello',tb(SING,o.get('cello',0)),1.0,-.12,3,.40,3); line(S,'Cello',tb(BASS),.62,.18,3,0,4); line(S,'Viola',tb(HIGH,-12 if key>3 else 0),.40,.35,2,0,5)
        if o.get('duet'): line(S,'Violin',tb(DUET),.55,-.38,2,.3,6)
    S=lp(S,o.get('soft',6500)); return M,S,dict(beat=60/beat,bars=n,turn=turn,spring=round(to(20),2),last=round(lastt,2))
def mix(M,S,wetM=.20,wetS=.40,box=.115,bows=1.0): # the box stands close, the strings further back in the same room
    a,b=hall(M*box,1.7,wetM,3),hall(S*bows,2.6,wetS,4); n=max(len(a),len(b)); return fit(a,n)+fit(b,n)
if __name__=='__main__':
    M,S,i=cue(46,21,dict(key=0,q=66)); Y=mix(M,S); db=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1); print(i)
    for t in range(0,47,3): a,b=t*SR,(t+3)*SR; print(t,'box',db(M[a:b]*.115),'strings',db(S[a:b]),'all',db(Y[a:b]),round(float(np.abs(Y[a:b]).max()),2))
    sf.write('/home/claude/cut/mus/test.wav',Y/np.abs(Y).max()*.9,SR)
