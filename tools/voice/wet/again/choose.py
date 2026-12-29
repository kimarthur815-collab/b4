# choose.py measure : cuts the line out where it was said together with its neighbour, and measures (PART=0/4 … to share the work). choose.py listen : lets a machine write down the best of them. choose.py : the best take of every line, all of them one woman in one mood -> WORK/pick.json
from base import *
W=None; WH=os.environ.get('WHISPER','/home/claude/tts/wh'); T=WORK+'/takes'; os.makedirs(T,exist_ok=True); os.makedirs(WORK+'/cut',exist_ok=True)
def hear(x):
    global W; import torch
    if W is None:
        from transformers import WhisperForConditionalGeneration as M,WhisperProcessor as P; torch.set_num_threads(int(os.environ.get('T','2'))); W=(P.from_pretrained(WH),M.from_pretrained(WH,dtype=torch.float32).eval())
    x=np.concatenate([np.zeros(int(.25*R)),x,np.zeros(int(.35*R))]); y=np.interp(np.arange(0,len(x),R/16000),np.arange(len(x)),np.convolve(x,np.hanning(5)/2,'same'))*1.5; q=W[0](y,sampling_rate=16000,return_tensors='pt').input_features
    with torch.no_grad(): return W[0].batch_decode(W[1].generate(q,language='ko',task='transcribe',max_new_tokens=60,num_beams=1),skip_special_tokens=True)[0].strip()
def dist(a,b):
    d=list(range(len(b)+1))
    for i,x in enumerate(a):
        q=d[:]; d[0]=i+1
        for j,y in enumerate(b): d[j+1]=min(q[j+1]+1,d[j]+1,q[j]+(x!=y))
    return d[-1]
def voiced(x): # timbre of the voiced places only: hissing consonants do not count. and how much breath is in it
    x=trim(x); F,E=pitch(x); S=spec(x); n=min(len(F),len(S)); v=(F[:n]>0)&(E[:n]>.2*np.percentile(E[:n],97))
    if v.sum()<8: return None
    P=S[:n][v]; P=P/P.sum(1,keepdims=True); h=[]
    for t in np.where(v)[0][::3]:
        s=x[t*H:t*H+960]; z=np.abs(np.fft.rfft((s-s.mean())*np.hanning(len(s)),4096)); g=lambda q:z[max(0,int(q*F[t]*4096/R)-3):int(q*F[t]*4096/R)+4].max(); h.append(20*np.log10(g(1)/g(2)))
    return (np.log(P@M.T+1e-9)@DCT.T/26).mean(0)[1:].tolist(),float(np.median(h))
def cut(x,k,t): # where the line may end (or begin), when it was said together with its neighbour: the silences nearest to where it should be
    w=p(K[k]); n=p(t); t=not n.startswith(w); at=1-len(w)/len(n) if t else len(w)/len(n); L=sorted(gaps(x,.09),key=lambda g:abs((g[0]+g[1])/2*R/len(x)-at))[:3]
    return [x[int((b-.07)*R):] if t else x[:int((a+.11)*R)] for a,b in L]
def measure(): # everything that can be measured without understanding the words
    import glob; me,of=map(int,os.environ.get('PART','0/1').split('/'))
    for f in sorted(glob.glob(WORK+'/say/??_*.wav')):
        n=os.path.basename(f)[:-4]
        if n.endswith('.part') or sum(map(ord,n))%of!=me or os.path.exists(f'{T}/{n}.done'): continue
        k=int(n[:2]); x=load(f); w=p(K[k]); X=[] if len(x)/R>12 else cut(x,k,dict(ways(k))[int(n[4])]) if '_c' in n else [x]
        for i,y in enumerate(X):
            if len(trim(y))<.25*R: continue
            y=close(trim(y)); v=voiced(y); o=feat(y,len(w)) if v else None
            if v is None or not 3.5<o['rate']<12: continue
            save(f'{WORK}/cut/{n}{"abc"[i]}.wav',y); json.dump(dict(sec=o['sec'],med=round(o['med']),sd=round(o['sd'],2),fall=round(o['fall'],1),air=round(v[1],1),gap=round(max([b-a for a,b in gaps(y)] or [0]),2),rate=round(float(o['rate']),1),like=json.load(open(f[:-4]+'.like')),tim=v[0]),open(f'{T}/{n}{"abc"[i]}.json','w'))
        open(f'{T}/{n}.done','w').write('')
def listen(best=4,most=16): # the most promising ones, until the four best of every line have been understood
    me,of=map(int,os.environ.get('PART','0/1').split('/')); Q,G,M_=rank()
    for k in G:
        for _ in range(most if k%of==me else 0):
            L=sorted((score(Q[n],k,*M_),n) for _,n in G[k])[:best]; L=[n for _,n in L if 'err' not in Q[n]]
            if not L: break
            o=json.load(open(f'{T}/{L[0]}.json')); o['heard']=hear(load(f'{WORK}/cut/{L[0]}.wav')); o['err']=dist(p(o['heard']),p(K[k])); json.dump(o,open(f'{T}/{L[0]}.json','w'),ensure_ascii=False); Q[L[0]]=o
def score(o,k,mu,sd,med):
    q=LINES[k]; w=p(K[k]); lo,hi=q['sec']; e=q['end']; least=1.3 if len(w)<5 else 2.1; o['away']=round(float(np.sqrt((((np.array(o['tim'])-mu)/sd)**2).mean())),2); st=12*np.log2(o['med']/med)
    P=dict(words=o.get('err',0)/max(3,len(w))*12,timbre=max(0,o['away']-1.2)*3,height=max(0,abs(st)-1.5)*1.2,flat=max(0,least-o['sd'])*2,wild=max(0,o['sd']-4)*1.2,length=max(0,lo-o['sec'],o['sec']-hi)*3,hole=max(0,o['gap']-.55)*5,end=max(0,1.5-o['fall'])*.4+max(0,o['fall']-6)*.4 if e>0 else max(0,o['fall']-1.5)*.4 if e<0 else max(0,o['fall']-4)*.4,press=max(0,11-o['air'])*.3,ask=abs(o['heard'].count('?')-K[k].count('?'))*1.2 if 'heard' in o else 0)
    o['why']={a:round(float(b),1) for a,b in P.items() if b>.05}; o['s']=round(float(sum(P.values())),2); return o['s']
def rank():
    import glob; Q={os.path.basename(f)[:-5]:json.load(open(f)) for f in glob.glob(T+'/*.json')}; Q={n:o for n,o in Q.items() if o}; ok=list(Q.values()); A=np.array([o['tim'] for o in ok]); mu=np.median(A,0); sd=1.48*np.median(np.abs(A-mu),0); med=float(np.median([o['med'] for o in ok])); G={}
    for n,o in Q.items(): G.setdefault(int(n[:2]),[]).append((score(o,int(n[:2]),mu,sd,med),n))
    return Q,{k:sorted(v) for k,v in G.items()},(mu,sd,med)
if __name__=='__main__':
    if sys.argv[1:]: dict(measure=measure,listen=listen)[sys.argv[1]](); sys.exit()
    Q,G,(mu,sd,med)=rank(); G={k:[(s,n) for s,n in L if 'heard' in Q[n]] for k,L in G.items()}; G={k:L for k,L in G.items() if L}; print(len(Q),'takes, she is at',round(med),'Hz')
    for k,L in sorted(G.items()):
        print(f'\n{k} {K[k]}')
        for s,n in L[:int(os.environ.get('TOP','3'))]: print('  ',s,n,{a:b for a,b in Q[n].items() if a not in('tim','s')})
    json.dump({k:L[0][1] for k,L in G.items()},open(WORK+'/pick.json','w'))
