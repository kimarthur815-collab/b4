# reads glTF/glb into plain arrays: list of (vertices px py pz nx ny nz u v, triangles, material)
import json,struct,numpy as np,os,cv2,base64
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class G:
    def __init__(s,f):
        s.dir=os.path.dirname(f); b=open(f,'rb').read(); s.bins=[]
        if b[:4]==b'glTF':
            o=12; 
            while o<len(b):
                n,t=struct.unpack('<II',b[o:o+8]); d=b[o+8:o+8+n]; o+=8+n
                if t==0x4E4F534A: s.J=json.loads(d)
                else: s.bins.append(d)
        else:
            s.J=json.loads(b)
            for q in s.J['buffers']: s.bins.append(open(os.path.join(s.dir,q['uri']),'rb').read())
    def acc(s,i):
        a=s.J['accessors'][i]; v=s.J['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); n=NC[a['type']]; t=np.dtype(CT[a['componentType']]); st=v.get('byteStride') or n*t.itemsize; buf=s.bins[v.get('buffer',0)]
        if st==n*t.itemsize: r=np.frombuffer(buf,t,a['count']*n,o).reshape(-1,n)
        else: r=np.stack([np.frombuffer(buf,t,n,o+k*st) for k in range(a['count'])])
        if a.get('normalized'): r=r.astype('f4')/np.iinfo(t).max
        return r
    def img(s,ti):
        if ti is None: return None
        im=s.J['images'][s.J['textures'][ti]['source']]; 
        if 'uri' in im: d=np.fromfile(os.path.join(s.dir,im['uri'].replace('%20',' ')),'u1')
        else: v=s.J['bufferViews'][im['bufferView']]; d=np.frombuffer(s.bins[v.get('buffer',0)],'u1',v['byteLength'],v.get('byteOffset',0))
        return cv2.imdecode(d,cv2.IMREAD_UNCHANGED)
    def mats(s): return s.J.get('materials',[])
    def parts(s,pick=None):
        out=[]
        def walk(n,M,names):
            q=s.J['nodes'][n]; L=np.eye(4)
            if 'matrix' in q: L=np.array(q['matrix'],float).reshape(4,4).T
            else:
                x,y,z,w=q.get('rotation',[0,0,0,1]); R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); L[:3,:3]=R*np.array(q.get('scale',[1,1,1])); L[:3,3]=q.get('translation',[0,0,0])
            M=M@L; nm=names+[q.get('name','')]
            if 'mesh' in q and (pick is None or pick(nm)):
                for p in s.J['meshes'][q['mesh']]['primitives']:
                    A=p['attributes']; P=s.acc(A['POSITION']).astype('f8')@M[:3,:3].T+M[:3,3]; N=s.acc(A['NORMAL']).astype('f8')@np.linalg.inv(M[:3,:3]) if 'NORMAL' in A else np.zeros_like(P); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; U=s.acc(A['TEXCOORD_0']).astype('f8') if 'TEXCOORD_0' in A else np.zeros((len(P),2)); I=s.acc(p['indices']).astype('i8').reshape(-1,3) if 'indices' in p else np.arange(len(P)).reshape(-1,3)
                    if np.linalg.det(M[:3,:3])<0: I=I[:,::-1]
                    out.append((np.c_[P,N,U].astype('f4'),I,p.get('material',0),'/'.join(nm[-2:])))
            for c in q.get('children',[]): walk(c,M,nm)
        for r in s.J['scenes'][s.J.get('scene',0)]['nodes']: walk(r,np.eye(4),[])
        return out
