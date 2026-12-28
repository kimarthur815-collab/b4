# what a machine understands of each, how high, how much breath, how fast
import sys,glob,re,numpy as np,soundfile as sf; sys.path.insert(0,'/home/claude/tts/st'); sys.path.insert(0,'/home/claude/tts/soft'); import hear as H; from feat import feat
pure=lambda s:re.sub('[^가-힣]','',s); W=pure('저기요 아까부터 저 보고 계셨죠? 싫지 않아요. 오늘 하루 종일 아무도 안 봐 줬거든요. 사람을 기다려요 금방 온다고 했거든요')
def dist(a,b):
    d=list(range(len(b)+1))
    for i,x in enumerate(a):
        p=d[:]; d[0]=i+1
        for j,y in enumerate(b): d[j+1]=min(p[j+1]+1,d[j]+1,p[j]+(x!=y))
    return d[-1]
for f in sorted(sys.argv[1:] or glob.glob('out/*.wav')):
    x,r=sf.read(f,dtype='f4'); x=x if x.ndim==1 else x.mean(1); h=H.hear(x,r); q=feat(x,r); print(f.split('/')[-1],round(len(x)/r,1),'err',dist(pure(h),W),{k:(float(v) if hasattr(v,'item') else v) for k,v in q.items() if k in('f0','lo','hi','hnr','air','h12')},h,flush=True)
