import numpy as np; from strip import get; import sys
best=[]
for n in ['13_17','13_18','14_01','14_02','14_03','15_13','17_10','80_10']:
    A,R,X=get(n)[:3]; F=len(X); h=X[:,A['Hips']]; T=[A[k] for k in ('LeftHand','RightHand','LeftForeArm','RightForeArm','Head','LeftArm','RightArm')]; Y=X[:,T]-h[:,None]; v=np.linalg.norm(np.gradient(Y,axis=0)*60,axis=2); hv=np.linalg.norm(np.gradient(h[:,[0,2]],axis=0)*60,axis=1); hy=(X[:,A['LeftHand'],1]+X[:,A['RightHand'],1])/2-X[:,A['Neck'],1]; low=np.minimum(X[:,A['LeftHand'],1],X[:,A['RightHand'],1])-X[:,A['Neck'],1]
    vv=np.gradient(Y,axis=0)
    for L in (75,100,130,160):
        for s in range(4,F-L-4,3):
            e=s+L; sl=slice(s,e); m=v[sl,:2].max()
            if m>2.2 or low[sl].min()<-.17 or hv[sl].mean()>.55: continue
            c=np.linalg.norm(Y[s]-Y[e],axis=1).mean()+4*np.linalg.norm(vv[s]-vv[e],axis=1).mean(); mv=v[sl].mean(); best.append((c*3+hv[sl].mean()*.25-min(L,130)*.0010-min(mv,.35)*.3+np.linalg.norm(h[s]-h[e])*.3,n,s,L,round(c,3),round(hv[sl].mean(),2),round(mv,2),round(hy[sl].mean(),2)))
best.sort(); out=[]
for b in best:
    if all(o[1]!=b[1] or abs(o[2]-b[2])>60 for o in out): out.append(b)
    if len(out)>14: break
for o in out: print(o)
