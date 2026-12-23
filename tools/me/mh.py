# reads the MakeHuman body, its morphs and the clothes that belong to it (all CC0)
import gzip,json,struct,numpy as np,sys
H='/home/claude/work/hand/'; A=H+'ara/package/assets/'
nz=lambda a: a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
def body():
    V=[];T=[];G={};g=''
    for l in open(H+'base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v': V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt': T.append([float(x) for x in p[1:3]])
        elif p[0]=='g': g=p[1]
        elif p[0]=='f':
            q=[x.split('/') for x in p[1:]]; 
            if len(q)==3: q.append(q[2])
            a,b=G.setdefault(g,([],[])); a.append([int(x[0])-1 for x in q]); b.append([int(x[1])-1 if len(x)>1 and x[1] else 0 for x in q])
    V=np.array(V); T=np.array(T); G={k:(np.array(a),np.array(b)) for k,(a,b) in G.items()}
    return V,T,G
def morph(V,n,k):
    V=V.copy()
    for l in open(H+n+'.target') if '/' not in n else open(n):
        if l[0]=='#': continue
        p=l.split()
        if len(p)==4: V[int(p[0])]+=k*np.array([float(x) for x in p[1:]])
    return V
def pack(n):
    b=gzip.decompress(open(A+'proxies/'+n+'.pack','rb').read()); L=struct.unpack('<I',b[4:8])[0]; j=json.loads(b[8:8+L]); o0=8+L; o0+=(-o0)%4; r={}
    ty={'Uint32Array':'<u4','Float32Array':'<f4','Uint16Array':'<u2','Uint8Array':'u1','Int16Array':'<i2','Int32Array':'<i4','Int8Array':'i1'}
    for a in j['arrays']: r[a['name']]=np.frombuffer(b,ty[a['type']],a['length'],o0+a['offset'])
    return j['meta'],r
def dress(V,n):
    """a piece of clothing on this body: every point hangs on three points of it"""
    m,r=pack(n); R=r['refs'].reshape(-1,3); W=r['weights'].reshape(-1,3); O=r['offsets'].reshape(-1,3); s=np.array([abs(V[a,k]-V[b,k])/d for k,(a,b,d) in enumerate(m['scale'])]); return np.einsum('nk,nkj->nj',W,V[R])+O*s,m,r
