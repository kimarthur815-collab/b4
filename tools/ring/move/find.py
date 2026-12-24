import numpy as np,glob,sys; from bvh import *
S=.0254*1/.45/1.0 # cmu units -> metres
for f in sorted(glob.glob('/home/claude/box/mocap/*.bvh')):
    N,P,O,C,D,dt=load(f); D=D[1::2]; R,X=fk(N,P,O,C,D); a={n:i for i,n in enumerate(N)}; X=X*S; h=X[:,a['Hips']]; ch=X[:,a['Neck']] if 'Neck' in a else X[:,a['Spine1']]
    # which way the chest looks
    r=X[:,a['RightArm']]-X[:,a['LeftArm']]; fw=np.cross(r,[0,1,0]); fw*=-1; fw[:,1]=0; fw/=np.linalg.norm(fw,axis=1)[:,None]+1e-9; hd=X[:,a['Head']]
    print(f.split('/')[-1],len(D),'hips y',h[:,1].mean().round(2),'head',hd[:,1].max().round(2)); 
    for s in ('Left','Right'):
        w=X[:,a[s+'Hand']]-X[:,a[s+'Arm']]; e=np.linalg.norm(w,axis=1); L=np.percentile(e,99.5); v=np.gradient(X[:,a[s+'Hand']]-h,axis=0)*60; sp=np.linalg.norm(v,axis=1); pk=[]; i=0
        while i<len(sp):
            if sp[i]>4.0:
                j=i
                while j<len(sp)-1 and sp[j]>2.0: j+=1
                k=i+np.argmax(sp[i:j+1]); pk.append((k,sp[k])); i=j+6
            else: i+=1
        out=[]
        for k,q in pk:
            d=v[k]/sp[k]; g=min(len(e)-1,k+4); fwd=(d*fw[k]).sum(); up=d[1]; side=(d*(np.cross([0,1,0],fw[k]))).sum(); ext=e[max(0,k-2):k+14].max()/L; out.append(f"{k}:{'S' if fwd>.75 and abs(up)<.5 else 'U' if up>.6 else 'H' if abs(side)>.55 else '-'}{q:.0f}/{ext:.2f}/{(X[g,a[s+'Hand'],1]-h[g,1]):.2f}")
        print('  ',s,len(out),' '.join(out[:60]))
