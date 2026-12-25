# reads the model files (packed with meshopt) into plain arrays: mesh, bones, weights, pictures
import json,struct,io,numpy as np,meshoptimizer as mo,cv2
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(path):
    b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[20+n+8:]; views={}
    def view(i):
        if i in views: return views[i]
        v=J['bufferViews'][i]; e=v.get('extensions',{}).get('EXT_meshopt_compression')
        if e:
            src=np.frombuffer(B,np.uint8,e['byteLength'],e.get('byteOffset',0)); c,s=e['count'],e['byteStride']
            if e['mode']=='ATTRIBUTES':
                r=np.ascontiguousarray(mo.decode_vertex_buffer(c,s,src)).view(np.uint8).reshape(c,s).copy(); f=e.get('filter','NONE')
                if f=='OCTAHEDRAL': r=oct_(r,s)
                elif f=='QUATERNION': r=quat_(r)
                elif f=='EXPONENTIAL': r=exp_(r)
                r=(r.tobytes(),s)
            else: r=(np.ascontiguousarray(mo.decode_index_buffer(c,s,src) if e['mode']=='TRIANGLES' else mo.decode_index_sequence(c,s,src)).tobytes(),s)
        else: r=(B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']],v.get('byteStride'))
        views[i]=r; return r
    def acc(i):
        a=J['accessors'][i]; d,s=view(a['bufferView']); t=CT[a['componentType']]; k=NC[a['type']]; z=np.dtype(t).itemsize*k; s=s or z; o=a.get('byteOffset',0); c=a['count']
        # strides of a packed index view are the size of one number
        if s<z: s=z
        raw=np.frombuffer(d,np.uint8)[o:]; idx=(np.arange(c)[:,None]*s+np.arange(z)[None]); r=raw[idx].copy().view(t).reshape(c,k)
        if a.get('normalized'): r=np.maximum(r.astype(np.float32)/np.iinfo(t).max,-1)
        return r
    return J,acc,view
def oct_(r,s):
    a=r.view(np.int8 if s==4 else np.int16).reshape(len(r),4).astype(np.float32); one=a[:,2]; x=a[:,0]/one; y=a[:,1]/one; z=1-np.abs(x)-np.abs(y); t=np.maximum(-z,0); x=x-np.where(x>=0,t,-t); y=y-np.where(y>=0,t,-t); l=np.sqrt(x*x+y*y+z*z); m=127 if s==4 else 32767
    o=np.stack([x/l*m,y/l*m,z/l*m],1); o=np.round(o); o=np.c_[o,a[:,3]].astype(np.int8 if s==4 else np.int16); return o.view(np.uint8).reshape(len(r),s)
def quat_(r):
    a=r.view(np.int16).reshape(-1,4); s=1/np.sqrt(2)/(a[:,3]|3); x,y,z=[a[:,k]*s for k in range(3)]; w=np.sqrt(np.maximum(0,1-x*x-y*y-z*z)); q=a[:,3]&3; o=np.zeros((len(a),4)); i=np.arange(len(a)); o[i,(q+1)&3]=x; o[i,(q+2)&3]=y; o[i,(q+3)&3]=z; o[i,q]=w; return np.round(o*32767).astype(np.int16).view(np.uint8).reshape(len(a),8)
def exp_(r):
    a=r.view(np.int32); e=a>>24; m=(a<<8)>>8; return (np.ldexp(m.astype(np.float32),e)).astype(np.float32).view(np.uint8).reshape(r.shape)
def trs(n):
    if 'matrix' in n: return np.array(n['matrix'],float).reshape(4,4).T
    t=n.get('translation',[0,0,0]); x,y,z,w=n.get('rotation',[0,0,0,1]); s=n.get('scale',[1,1,1]); R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); M=np.eye(4); M[:3,:3]=R*np.array(s); M[:3,3]=t; return M
def read(path):
    J,acc,view=load(path); P=J['meshes'][0]['primitives'][0]; A=P['attributes']; out=dict(V=acc(A['POSITION']).astype(np.float64),N=acc(A['NORMAL'])[:,:3].astype(np.float64),U=acc(A['TEXCOORD_0']).astype(np.float64),I=acc(P['indices']).reshape(-1,3).astype(np.int64))
    nodes=J['nodes']; par={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}; W={}
    def world(i):
        if i not in W: W[i]=(world(par[i]) if i in par else np.eye(4))@trs(nodes[i])
        return W[i]
    mat=J['materials'][P.get('material',0)]; tex=mat.get('pbrMetallicRoughness',{}).get('baseColorTexture',{}).get('extensions',{}).get('KHR_texture_transform')
    if tex: out['U']=out['U']*np.array(tex.get('scale',[1,1]))+np.array(tex.get('offset',[0,0]))
    mn=[i for i,n in enumerate(nodes) if 'mesh' in n][0]
    if 'skins' in J:
        s=J['skins'][0]; jn=s['joints']; out['names']=[nodes[j].get('name','j%d'%j).replace('mixamorig:','') for j in jn]; out['parent']=[jn.index(par[j]) if par.get(j) in jn else -1 for j in jn]; out['world']=np.array([world(j) for j in jn]); out['ibm']=acc(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float); out['J']=acc(A['JOINTS_0']).astype(np.int64); w=acc(A['WEIGHTS_0']).astype(np.float64); out['W']=w/np.maximum(w.sum(1,keepdims=True),1e-9)
        # the mesh as the bones hold it at rest
        M=out['world']@out['ibm']; v=np.c_[out['V'],np.ones(len(out['V']))]; o=np.zeros((len(v),3)); nn=np.zeros((len(v),3))
        for k in range(4): m=M[out['J'][:,k]]; w=out['W'][:,k,None]; o+=w*np.einsum('nij,nj->ni',m[:,:3],v); nn+=w*np.einsum('nij,nj->ni',m[:,:3,:3],out['N'])
        out['V'],out['N']=o,nn
    else: M=world(mn); out['V']=(np.c_[out['V'],np.ones(len(out['V']))]@M.T)[:,:3]; out['N']=out['N']@M[:3,:3].T
    out['N']/=np.maximum(np.linalg.norm(out['N'],axis=1,keepdims=True),1e-9); im={}
    def pic(k): i=J['images'][J['textures'][k].get('source',J['textures'][k].get('extensions',{}).get('EXT_texture_webp',{}).get('source'))]; return cv2.imdecode(np.frombuffer(view(i['bufferView'])[0],np.uint8),cv2.IMREAD_COLOR)
    pb=mat['pbrMetallicRoughness']; im['col']=pic(pb['baseColorTexture']['index'])
    if 'metallicRoughnessTexture' in pb: im['orm']=pic(pb['metallicRoughnessTexture']['index'])
    if 'normalTexture' in mat: im['nor']=pic(mat['normalTexture']['index'])
    out['im']=im; return out
if __name__=='__main__':
    import sys; m=read(sys.argv[1]); print({k:(v.shape if hasattr(v,'shape') else None) for k,v in m.items()},{k:v.shape for k,v in m['im'].items()}); print(m['V'].min(0).round(3),m['V'].max(0).round(3)); print(m['U'].min(0),m['U'].max(0))
    if 'names' in m:
        for n,p,w in zip(m['names'],m['parent'],m['world']): print(n,p,w[:3,3].round(3)) if not n[-1].isdigit() else None
