# which take of every line is the best: what a machine understands of it, how high, how fast, how clear -> pick.json
import json,re,sys,glob,os,numpy as np,soundfile as sf; sys.path.insert(0,'/home/claude/tts/st'); sys.path.insert(0,'/home/claude/cut'); import hear as H; from f0 import f0; from story import S
p=lambda s:re.sub('[^가-힣]','',s); Q=json.load(open('takes.json')) if os.path.exists('takes.json') else {}
def dist(a,b):
    d=list(range(len(b)+1))
    for i,x in enumerate(a):
        q=d[:]; d[0]=i+1
        for j,y in enumerate(b): d[j+1]=min(q[j+1]+1,d[j]+1,q[j]+(x!=y))
    return d[-1]
TXT={f'{w}{i}':t for w,L in S.items() for i,(t,*_) in enumerate(L)}; TXT['longwin']='돌아봤는데… 이번엔, 있네.'
for f in sorted(glob.glob('say/*.wav')):
    n=os.path.basename(f)[:-4]
    if n in Q: continue
    k=n.rsplit('_',1)[0]; t=TXT.get(k.replace('longd','long'));
    if not t: continue
    x,r=sf.read(f,dtype='f4'); x=x if x.ndim==1 else x.mean(1); h=int(.01*r); e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]); on=np.where(e>.035*e.max())[0]; y=x[max(0,on[0]*h-int(.05*r)):(on[-1]+1)*h+int(.14*r)]; g=p(H.hear(y,r)); a=f0(y,r); q=e[on[0]:on[-1]]; b=(q<.05*q.max()); L=[]; c=0
    for v in list(b)+[False]:
        if v: c+=1
        else:
            if c>30: L.append(round(c*.01,2))
            c=0
    Q[n]=dict(err=dist(g,p(t)),n=len(p(t)),sec=round(len(y)/r,2),f0=a[0],voiced=a[1],clear=a[2],pauses=L,heard=g)
json.dump(Q,open('takes.json','w'),ensure_ascii=False); by={}
for n,c in Q.items():
    k,s=n.rsplit('_',1); w=re.sub(r'\d|win','',k); m=np.median([v['f0'] for q,v in Q.items() if re.sub(r'\d|win','',q.rsplit('_',1)[0])==w]); c['s']=round(c['err']/c['n']*10+abs(np.log2(max(50,c['f0'])/m))*3+max(0,c['sec']/c['n']-.36)*14+max(0,.12-c['sec']/c['n'])*40+(max(c['pauses'] or [0])>2.2)*3,2); by.setdefault(k,[]).append((c['s'],n))
B={k:min(v)[1] for k,v in by.items()}; json.dump(B,open('pick.json','w'),ensure_ascii=False)
for k in sorted(by): print(k,'->',B[k],'|',' ; '.join(f"{n.rsplit('_',1)[1]}: {s} e{Q[n]['err']} {Q[n]['sec']}s f{Q[n]['f0']:.0f} p{Q[n]['pauses']} {Q[n]['heard'] if Q[n]['err'] else ''}" for s,n in sorted(by[k])))
