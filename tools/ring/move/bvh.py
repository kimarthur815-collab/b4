import numpy as np
def load(path):
    T=open(path).read().split(); i=0; N=[]; P=[]; O=[]; C=[]; st=[]; n=len(T)
    while T[i]!='MOTION':
        t=T[i]
        if t in('ROOT','JOINT'): N.append(T[i+1]); P.append(st[-1] if st else -1); O.append([0,0,0]); C.append([]); cur=len(N)-1; i+=2
        elif t=='End': N.append(N[cur]+'_end'); P.append(cur); O.append([0,0,0]); C.append([]); cur=len(N)-1; i+=2
        elif t=='{': st.append(cur); i+=1
        elif t=='}': st.pop(); cur=st[-1] if st else 0; i+=1
        elif t=='OFFSET': O[cur]=[float(x) for x in T[i+1:i+4]]; i+=4
        elif t=='CHANNELS': k=int(T[i+1]); C[cur]=T[i+2:i+2+k]; i+=2+k
        else: i+=1
    F=int(T[i+2]); dt=float(T[i+5]); D=np.array(T[i+6:],dtype=np.float64).reshape(F,-1); return N,P,np.array(O),C,D,dt
def rot(ax,a): c,s=np.cos(a),np.sin(a); z=np.zeros_like(a); o=np.ones_like(a); return np.stack({'X':[o,z,z,z,c,-s,z,s,c],'Y':[c,z,s,z,o,z,-s,z,c],'Z':[c,-s,z,s,c,z,z,z,o]}[ax],-1).reshape(a.shape+(3,3))
def fk(N,P,O,C,D):
    n=len(N); F=len(D); R=np.zeros((F,n,3,3)); X=np.zeros((F,n,3)); k=0
    for i in range(n):
        L=np.repeat(np.eye(3)[None],F,0); t=np.repeat(O[i][None],F,0)
        for c in C[i]:
            v=D[:,k]; k+=1
            if c.endswith('position'): t=t.copy(); t[:,'XYZ'.index(c[0])]=v if P[i]<0 else v+O[i]['XYZ'.index(c[0])]
            else: L=L@rot(c[0],np.radians(v))
        p=P[i]
        if p<0: R[:,i]=L; X[:,i]=t
        else: R[:,i]=R[:,p]@L; X[:,i]=X[:,p]+np.einsum('fij,fj->fi',R[:,p],t)
    return R,X
