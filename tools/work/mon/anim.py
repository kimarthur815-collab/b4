# movements: read a clip, bend the figure
import json,struct,numpy as np
CT={5126:np.float32,5123:np.uint16,5125:np.uint32}; NC={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}
def clip(path):
    b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[20+n+8:]
    def acc(i): a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; k=NC[a['type']]; return np.frombuffer(B,CT[a['componentType']],a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],k)
    names=[x['name'].replace('mixamorig:','') for x in J['nodes']]; par=[-1]*len(names)
    for i,x in enumerate(J['nodes']):
        for c in x.get('children',[]): par[c]=i
    rest_t=np.array([x.get('translation',[0,0,0]) for x in J['nodes']],float); rest_r=np.array([x.get('rotation',[0,0,0,1]) for x in J['nodes']],float); A=J['animations'][0]; T=acc(A['samplers'][0]['input'])[:,0]; R=np.repeat(rest_r[None],len(T),0); P=np.repeat(rest_t[None],len(T),0)
    for c in A['channels']:
        s=A['samplers'][c['sampler']]; v=acc(s['output']); t=acc(s['input'])[:,0]
        if len(v)!=len(T): v=np.stack([np.interp(T,t,v[:,k]) for k in range(v.shape[1])],1)
        if c['target']['path']=='rotation': R[:,c['target']['node']]=v
        elif c['target']['path']=='translation': P[:,c['target']['node']]=v
    return dict(names=names,par=par,rest_t=rest_t,rest_r=rest_r,t=T,R=R,P=P)
def mat(q,t):
    x,y,z,w=np.moveaxis(q,-1,0); M=np.zeros(q.shape[:-1]+(4,4)); M[...,0,0]=1-2*(y*y+z*z); M[...,0,1]=2*(x*y-z*w); M[...,0,2]=2*(x*z+y*w); M[...,1,0]=2*(x*y+z*w); M[...,1,1]=1-2*(x*x+z*z); M[...,1,2]=2*(y*z-x*w); M[...,2,0]=2*(x*z-y*w); M[...,2,1]=2*(y*z+x*w); M[...,2,2]=1-2*(x*x+y*y); M[...,:3,3]=t; M[...,3,3]=1; return M
def fk(q,t,par):
    L=mat(q,t); W=np.zeros_like(L); done=set(); 
    order=[]; 
    def go(i):
        if i in done: return
        if par[i]>=0: go(par[i])
        done.add(i); order.append(i)
    for i in range(len(par)): go(i)
    for i in order: W[...,i,:,:]=L[...,i,:,:] if par[i]<0 else W[...,par[i],:,:]@L[...,i,:,:]
    return W
def skin(V,N,J,W,M):
    v=np.c_[V,np.ones(len(V))]; o=np.zeros((len(v),3)); n=np.zeros((len(v),3))
    for k in range(4): m=M[J[:,k]]; w=W[:,k,None]; o+=w*np.einsum('nij,nj->ni',m[:,:3],v); n+=w*np.einsum('nij,nj->ni',m[:,:3,:3],N)
    return o,n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
