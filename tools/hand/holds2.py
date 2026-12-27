# builds m/d/holds.json with more than one way to hold: the first one whole, the others as what is different from it. their directions are worked out again in the game
from holds import *
import zlib,gzip
def diff(p,p0,last=None):
    d=np.round((p-p0)/S16/2).astype(np.int32); e=d.copy(); e[1:]-=d[:-1]; z=((e<<1)^(e>>31)).astype(np.uint16); return np.concatenate([(z&255).T.reshape(-1),(z>>8).T.reshape(-1)]).astype('u1')
def poses():
    H={'torch':torch_hold()}
    for n in ('fist','pinch','open'):
        j=json.load(open(f'pose_{n}.json')); h={'P':j['P']}
        if n=='fist': a=np.array([-.970,.243,0.]); h['at']={'o':[-.002,.072,.031],'a':[round(float(v),5) for v in norm(a)],'l':.05}
        if n=='pinch': h['at']={'o':[round(float(v)/1000,5) for v in j['o']],'n':[round(float(v),5) for v in j['n']],'d':[round(float(v),5) for v in j['d']]}
        if n=='open': h['at']={'o':[round(float(v)/1000,5) for v in j['o']],'n':[round(float(v),5) for v in j['n']],'d':[round(float(v),5) for v in j['d']]}
        H[n]=h
    return H
def build2(holds,out):
    old=json.load(open('/home/claude/b4/m/d/holds.json')); Q=topology(); sl=sleeve(); sv,sf,suv,sn=sl[:4]; nh=len(Q['un']); assert old['n']==[nh,len(sv)],(old['n'],nh,len(sv)); J_=dict(old); J_['pose']={'torch':old['pose']['torch']}; base=np.frombuffer(base64.b64decode(old['pose']['torch']['v']),np.uint8); p0=base[:nh*6].view('<i2').reshape(-1,3).astype(float)*S16; t=time.time()
    for name,h in holds.items():
        P={k:tuple(v) for k,v in h['P'].items()}; a,n=posed(P,Q)
        if name=='torch': print('same as before within mm',np.abs(a[Q['un'][:,0]]-p0).max()*1000); continue
        A=ao([(a,n,Q['b']),(sv,sn,sf)]); d=diff(a[Q['un'][:,0]],p0); o=np.clip(np.round(A[0][Q['un'][:,0]]*255/6),0,42).astype('u1'); oe=o.copy(); oe[1:]=(o[1:].astype(int)-o[:-1])%256; J_['pose'][name]={'d':b64(d.tobytes()),'o':b64(oe.tobytes()),'at':h['at']}; print(name,'gz',len(gzip.compress(b64(d.tobytes()).encode())),len(gzip.compress(b64(oe.tobytes()).encode())),round(time.time()-t,1))
    s=json.dumps(J_,separators=(',',':')); open(out,'w').write(s); print(out,len(s),'gz',len(gzip.compress(s.encode())),'before',len(gzip.compress(json.dumps(old,separators=(',',':')).encode())))
if __name__=='__main__': build2(poses(),'/home/claude/work/hand/holds2.json')
