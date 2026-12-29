import numpy as np; d=np.load('fix.npz'); V,T=d['V'],d['T']; R=[]
for z in np.arange(.862,.957,.004):
    P=V[T]; s=P[:,:,2]-z; m=(s.min(1)<0)&(s.max(1)>=0); P=P[m]; s=s[m]; E=[]
    for a,b in((0,1),(1,2),(2,0)): q=s[:,a]*s[:,b]<0; t=(s[:,a]/(s[:,a]-s[:,b]+1e-12))[:,None]; E.append((P[:,a]*(1-t)+P[:,b]*t)[q])
    E=np.concatenate(E); E=E[(E[:,1]<-.012)&(E[:,0]>-.03)]; g=np.arctan2(-E[:,1],E[:,0]+.012); r=np.hypot(E[:,1],E[:,0]+.012); b=np.arange(.45,1.75,.02); k=[r[(g>=x)&(g<x+.02)].max() if ((g>=x)&(g<x+.02)).any() else np.nan for x in b]; k=np.array(k)
    # the deepest place against a straight line between its neighbours 0.16 rad away
    dent=np.array([ (k[i-6]+k[i+6])/2-k[i] if 6<=i<len(k)-6 else -1 for i in range(len(k))]); dent[~np.isfinite(dent)]=-1; dent[b<.62]=-1; i=int(np.argmax(dent)); G=b[i]+.01; R.append((round(z,3),round(G,3),round(k[i]*np.cos(G)-.012,4),round(-k[i]*np.sin(G),4),round(dent[i],4)))
for r in R: print(*r)
