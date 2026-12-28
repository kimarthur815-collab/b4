# the best take of every line: what a machine understands of it, how fast, how high (it has to stay the same woman), nothing left over at the end
import json,re,sys,glob,os,numpy as np,soundfile as sf; sys.path.insert(0,'/home/claude/tts/st'); sys.path.insert(0,'/home/claude/tts/soft'); import hear as H; from feat import feat
L=json.load(open('/home/claude/tts/st/her.json')); p=lambda s:re.sub('[^가-힣]','',s); C=json.load(open('pick.json')) if os.path.exists('pick.json') else {}
def dist(a,b):
    d=list(range(len(b)+1))
    for i,x in enumerate(a):
        q=d[:]; d[0]=i+1
        for j,y in enumerate(b): d[j+1]=min(q[j+1]+1,d[j]+1,q[j]+(x!=y))
    return d[-1]
def trim(x,r):
    h=int(.01*r); e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]); on=np.where(e>.035*e.max())[0]; return x[max(0,on[0]*h-int(.05*r)):min(len(x),(on[-1]+1)*h+int(.14*r))],r
for f in sorted(glob.glob('say/*.wav')):
    n=os.path.basename(f)[:-4]
    if n in C: continue
    k=int(n[:2]); x,r=sf.read(f,dtype='f4'); x=x if x.ndim==1 else x.mean(1); x,_=trim(x,r); w=p(L[k]); h=p(H.hear(x,r)); q=feat(x,r); d=len(x)/r; C[n]=dict(err=dist(h,w),n=len(w),sec=round(d,2),rate=round(len(w)/d,1),f0=q['f0'],hi=q['hi'],hnr=float(q['hnr']),h12=float(q['h12']),heard=h)
json.dump(C,open('pick.json','w'),ensure_ascii=False)
B={}
for n,c in C.items():
    k=int(n[:2]); s=c['err']/max(3,c['n'])*12+max(0,abs(c['rate']-4.1)-1.0)*1.2+max(0,abs(np.log2(max(60,c['f0'])/200))-.22)*9; c['s']=round(s,2)
    if k not in B or s<B[k][0]: B[k]=(s,n)
if __name__=='__main__':
    for k in range(len(L)):
        if p(L[k]): print(k,L[k],'|',B.get(k,('-','none'))[1],'|',' ; '.join(f"{n[-1]}:{c['s']} e{c['err']} {c['sec']}s f{c['f0']} {c['heard'] if c['err'] else ''}" for n,c in sorted(C.items()) if int(n[:2])==k))
